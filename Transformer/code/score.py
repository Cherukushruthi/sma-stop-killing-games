"""Score LLM labels vs gold. Usage: python score.py gold_final.csv llm_test.csv test [--errors errors.csv]"""
import sys, pandas as pd
from sklearn.metrics import f1_score, cohen_kappa_score, classification_report, confusion_matrix
def score(gold, pred, labels, name):
    print(f"\n=== {name} ==="); print("macro-F1", round(f1_score(gold, pred, average="macro", labels=labels), 3))
    print("kappa", round(cohen_kappa_score(gold, pred), 3)); print(classification_report(gold, pred, labels=labels, digits=3, zero_division=0))
    print(pd.DataFrame(confusion_matrix(gold, pred, labels=labels), index=[f"gold_{l}" for l in labels], columns=[f"pred_{l}" for l in labels]))
gold = pd.read_csv(sys.argv[1], dtype=str, keep_default_na=False); llm = pd.read_csv(sys.argv[2], dtype=str)
d = gold[gold.split == sys.argv[3]].merge(llm, on="post_id"); print("rows scored:", len(d), "of", (gold.split == sys.argv[3]).sum())
score(d.sentiment, d.sentiment_llm, ["negative", "neutral", "positive"], "SENTIMENT")
score(d.stance, d.stance_llm, ["support", "against", "none"], "STANCE")
if "--errors" in sys.argv:   # LOCAL ONLY: contains comment text, delete by Dec 18
    e = d[(d.sentiment != d.sentiment_llm) | (d.stance != d.stance_llm)]
    e[["post_id", "comment_phase", "is_reply", "text", "sentiment", "sentiment_llm", "stance", "stance_llm"]].to_csv(sys.argv[sys.argv.index("--errors") + 1], index=False)
    print("\nmistakes written:", len(e))
