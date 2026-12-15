"""Label comments with an LLM. Sends ONLY post_id + text. Temperature NOT sent (newer Claude models reject it).
Usage:
  python run_llm.py --input gold_final.csv --split dev  --prompt prompt_v1.txt --model MODEL --out llm_dev_v1.csv
  python run_llm.py --input gold_final.csv --split test --prompt prompt_v3.txt --model MODEL --out llm_test.csv
  python run_llm.py ... --ids rerun_ids.txt --out llm_test_rerun.csv      (consistency check)
  python run_llm.py ... --mock                                            (offline test, no API)
Needs: pip install anthropic pandas ; export ANTHROPIC_API_KEY=...
"""
import argparse, json, os, random, re, sys, time, datetime
import pandas as pd

SENT = {"negative", "neutral", "positive"}; STAN = {"support", "against", "none"}

# Sends ONLY post_id + text
# Reject any labels outside the allowed six
def parse(raw, expected_ids):
    m = re.search(r"\[.*\]", raw, re.S)
    if not m: raise ValueError("no JSON array")
    data = json.loads(m.group(0))
    out = {}
    for d in data:
        pid, s, t = str(d["post_id"]), str(d["sentiment"]).strip().lower(), str(d["stance"]).strip().lower()
        if pid not in expected_ids: raise ValueError(f"unknown id {pid}")
        if s not in SENT or t not in STAN: raise ValueError(f"bad label {pid}: {s}/{t}")
        out[pid] = (s, t)
    missing = set(expected_ids) - set(out)
    if missing: raise ValueError(f"missing {len(missing)} ids")
    return out

def call_api(client, model, system, batch, max_tokens):
    payload = json.dumps([{"post_id": r.post_id, "text": r.text} for r in batch.itertuples()], ensure_ascii=False)
    r = client.messages.create(model=model, max_tokens=max_tokens, system=system,
                               messages=[{"role": "user", "content": "Label these comments:\n" + payload}])
    return "".join(b.text for b in r.content if getattr(b, "type", "") == "text"), r.usage.input_tokens, r.usage.output_tokens

def main():
    a = argparse.ArgumentParser()
    a.add_argument("--input", required=True); a.add_argument("--split"); a.add_argument("--ids")
    a.add_argument("--prompt", required=True); a.add_argument("--model", default="claude-sonnet-5-5")
    a.add_argument("--out", required=True); a.add_argument("--batch", type=int, default=20)
    a.add_argument("--retries", type=int, default=3); a.add_argument("--mock", action="store_true")
    a.add_argument("--price_in", type=float, default=0.0, help="EUR per 1M input tokens")
    a.add_argument("--price_out", type=float, default=0.0, help="EUR per 1M output tokens")
    a = a.parse_args()
    df = pd.read_csv(a.input, dtype=str, keep_default_na=False)
    if a.split: df = df[df.split == a.split]
    if a.ids: df = df[df.post_id.isin(open(a.ids).read().split())]
    df = df[["post_id", "text"]].reset_index(drop=True)          # nothing else ever leaves this machine
    system = open(a.prompt, encoding="utf-8").read()
    client = None
    if not a.mock:
        import anthropic; client = anthropic.Anthropic()
    results, failed, tin, tout = {}, [], 0, 0
    for i in range(0, len(df), a.batch):
        b = df.iloc[i:i + a.batch]; ids = set(b.post_id)
        for attempt in range(a.retries):
            try:
                if a.mock:
                    raw = json.dumps([{"post_id": p, "sentiment": random.choice(sorted(SENT)), "stance": random.choice(sorted(STAN))} for p in b.post_id])
                else:
                    raw, ti, to = call_api(client, a.model, system, b, 4000); tin += ti; tout += to
                results.update(parse(raw, ids)); break
            except Exception as e:
                print(f"batch {i//a.batch} attempt {attempt+1} failed: {e}", file=sys.stderr); time.sleep(2 * (attempt + 1))
        else: failed += list(b.post_id)
        print(f"{min(i + a.batch, len(df))}/{len(df)}", end="\r")
    out = pd.DataFrame([(p, *results[p]) for p in df.post_id if p in results], columns=["post_id", "sentiment_llm", "stance_llm"])
    out.to_csv(a.out, index=False, encoding="utf-8")
    cost = tin / 1e6 * a.price_in + tout / 1e6 * a.price_out
    log = dict(date=datetime.datetime.now().isoformat(timespec="seconds"), model=a.model, temperature="provider default (not settable on this model)", batch_size=a.batch,
               prompt=a.prompt, input=a.input, split=a.split, rows=len(df), labelled=len(out), failed_ids=failed,
               input_tokens=tin, output_tokens=tout, cost_eur=round(cost, 4))
    open("llm_run_log.jsonl", "a").write(json.dumps(log) + "\n")
    print("\n", json.dumps(log, indent=1))
main()
