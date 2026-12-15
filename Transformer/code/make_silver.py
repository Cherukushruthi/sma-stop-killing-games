"""Merge LLM outputs into silver_labels.csv and check it.
Usage: python3 make_silver.py silver_to_label.csv silver_llm.csv [silver_llm_rerun.csv ...]"""
import sys, pandas as pd
S, T = {"negative","neutral","positive"}, {"support","against","none"}
src = pd.read_csv(sys.argv[1], dtype=str, keep_default_na=False)[["post_id","thread_id","comment_phase","text"]]
lab = pd.concat([pd.read_csv(f, dtype=str) for f in sys.argv[2:]]).drop_duplicates("post_id", keep="last")
d = src.merge(lab, on="post_id", how="left")
probs = []
if len(d) != 3000: probs.append(f"rows {len(d)} != 3000")
miss = d[d.sentiment_llm.isna() | d.stance_llm.isna()]
if len(miss): probs.append(f"{len(miss)} rows unlabelled (rerun them)")
bad = d.dropna(subset=["sentiment_llm"])[~d.sentiment_llm.isin(S) | ~d.stance_llm.isin(T)]
if len(bad): probs.append(f"{len(bad)} rows with labels outside the allowed six")
if d.post_id.duplicated().any(): probs.append("duplicate post_id")
print("PROBLEMS:" if probs else "OK: 3000 rows, only allowed labels")
for p in probs: print(" -", p)
print("\nSENTIMENT per phase (counts)"); print(pd.crosstab(d.comment_phase, d.sentiment_llm))
print("\nSTANCE per phase (counts)"); print(pd.crosstab(d.comment_phase, d.stance_llm))
print("\nOverall share"); print(d.sentiment_llm.value_counts(normalize=True).round(3).to_dict()); print(d.stance_llm.value_counts(normalize=True).round(3).to_dict())
if not probs:
    d.to_csv("silver_labels.csv", index=False, encoding="utf-8"); print("\nwrote silver_labels.csv (contains comment text: delete by Dec 18)")
