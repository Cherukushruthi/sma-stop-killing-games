"""
03b_confusion.py - Confusion matrices and per-class precision, recall and F1
for the classical baselines (M2), on the 200 gold test comments.

Reads (local files, never uploaded; written by 03_baselines.py, IDs and labels only):
    vader_preds.csv, tfidf_preds.csv, stance_preds.csv
Writes (numbers only, no IDs, no text):
    results/confusion_matrices.csv   task, model, gold, predicted, count
    results/per_class_f1.csv         task, model, class, precision, recall, f1, support

Run:  python3 03b_confusion.py <input folder> <output folder>
"""
import sys
from pathlib import Path

import pandas as pd
from sklearn.metrics import confusion_matrix, precision_recall_fscore_support

IN = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("results")
OUT.mkdir(parents=True, exist_ok=True)

SENT = ["negative", "neutral", "positive"]
STANCE = ["support", "none", "against"]
RUNS = [
    ("sentiment", "VADER", "vader_preds.csv", "sentiment", "vader", SENT),
    ("sentiment", "TF-IDF + LR", "tfidf_preds.csv", "sentiment", "tfidf", SENT),
    ("stance", "TF-IDF + LR", "stance_preds.csv", "stance", "tfidf_stance", STANCE),
]

cm_rows, f1_rows = [], []
for task, model, file, gold_col, pred_col, labels in RUNS:
    d = pd.read_csv(IN / file)
    d = d[d.split == "test"]
    cm = confusion_matrix(d[gold_col], d[pred_col], labels=labels)
    for i, g in enumerate(labels):
        for j, p in enumerate(labels):
            cm_rows.append(dict(task=task, model=model, gold=g, predicted=p, count=int(cm[i, j])))
    pr, rc, f1, sup = precision_recall_fscore_support(d[gold_col], d[pred_col], labels=labels, zero_division=0)
    for k, c in enumerate(labels):
        f1_rows.append({"task": task, "model": model, "class": c, "precision": round(pr[k], 3),
                        "recall": round(rc[k], 3), "f1": round(f1[k], 3), "support": int(sup[k])})
    print(f"\n{task} | {model} | n = {len(d)} | macro-F1 = {f1.mean():.3f}")
    print("rows = gold, columns = predicted")
    print(pd.DataFrame(cm, index=labels, columns=labels).to_string())

pd.DataFrame(cm_rows).to_csv(OUT / "confusion_matrices.csv", index=False)
pd.DataFrame(f1_rows).to_csv(OUT / "per_class_f1.csv", index=False)
print("\nper-class scores:")
print(pd.DataFrame(f1_rows).to_string(index=False))
print("\nsaved", OUT / "confusion_matrices.csv", "and", OUT / "per_class_f1.csv")