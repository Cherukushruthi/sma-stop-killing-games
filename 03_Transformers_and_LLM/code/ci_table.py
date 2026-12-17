"""95% bootstrap CIs for Kalaivani's rows, using the group's bootstrap_ci.py (seed 42, 2000 resamples).
Run in the folder with: bootstrap_ci.py, gold_final.csv, llm_test.csv, test_predictions.csv
    python3 ci_table.py
Writes ci_table.csv (no comment text)."""
import pandas as pd
from bootstrap_ci import boot_ci
SENT = ["negative", "neutral", "positive"]; STAN = ["support", "against", "none"]
gold = pd.read_csv("gold_final.csv"); gold = gold[gold.split == "test"][["post_id", "sentiment", "stance"]]
llm = pd.read_csv("llm_test.csv"); tp = pd.read_csv("test_predictions.csv")
d = gold.merge(llm, on="post_id").merge(tp.drop(columns=["sentiment", "stance"], errors="ignore"), on="post_id")
assert len(d) == 200, f"expected 200 test comments, got {len(d)}"
d["sentiment_floor"] = "negative"; d["stance_floor"] = "support"      # most common silver labels
rows = [("Majority class (floor)",                 "sentiment_floor",   "stance_floor"),
        ("RoBERTa ready-made",                    "sentiment_ready",   None),
        ("RoBERTa fine-tuned on silver (selected)", "sentiment_ft",     "stance_ft"),
        ("  stance variant: plain",               None,                "stance_ft_plain"),
        ("  stance variant: class-weighted",      None,                "stance_ft_weighted"),
        ("LLM (frozen prompt)",                   "sentiment_llm",     "stance_llm")]
fmt = lambda t: f"{t[0]:.3f} [{t[1]:.3f}-{t[2]:.3f}]"
out = []
for name, sc, tc in rows:
    r = {"Model": name}
    for task, col, gcol, labels in [("Sentiment", sc, "sentiment", SENT), ("Stance", tc, "stance", STAN)]:
        if col is None: r[f"{task} macro-F1"] = r[f"{task} kappa"] = ""; continue
        r[f"{task} macro-F1"] = fmt(boot_ci(d[gcol], d[col], "f1", labels))
        r[f"{task} kappa"] = fmt(boot_ci(d[gcol], d[col], "kappa"))
    out.append(r)
t = pd.DataFrame(out); t.to_csv("ci_table.csv", index=False)
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 20); print(t.to_string(index=False))
