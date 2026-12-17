"""
03_baselines.py  -  Majority-class, VADER and TF-IDF + Logistic Regression baselines
(sentiment and stance), scored once on the 200 gold test comments, with 95% bootstrap intervals.

Reads local files (never uploaded to GitHub):
    posts_all.csv, gold_final.csv, silver_labels.csv
Writes:
    vader_preds.csv, tfidf_preds.csv, stance_preds.csv   (IDs and labels only)
    baseline_results_all.csv                              (numbers only)
    posts_network.csv                                     (IDs, timestamps and codes only, no text)
    PRIVATE_errors.csv                                    (error examples with text: stays on the laptop)

Run:  python3 03_baselines.py [folder]
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import cohen_kappa_score, f1_score
from sklearn.model_selection import GroupKFold, cross_val_predict
from sklearn.pipeline import make_pipeline
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
C_GRID = (0.3, 1, 3, 10)
N_BOOT = 2000
SEED = 1

# ---------------------------------------------------------------- load
posts = pd.read_csv(ROOT / "posts_all.csv")
silver = pd.read_csv(ROOT / "silver_labels.csv")
gold = pd.read_csv(ROOT / "gold_final.csv")
ct = posts[["post_id", "text_classical"]]
silver = silver.merge(ct, on="post_id", how="left")
gold = gold.merge(ct, on="post_id", how="left")
silver["x"] = silver.text_classical.fillna("")
gold["x"] = gold.text_classical.fillna("")
test = gold.split == "test"
n_test = int(test.sum())


# ---------------------------------------------------------------- helpers
def boot_idx(n):
    rng = np.random.default_rng(SEED)
    return [rng.integers(0, n, n) for _ in range(N_BOOT)]


def result(task, model, y, p, idx=None):
    y, p = np.asarray(y), np.asarray(p)
    out = dict(task=task, model=model, n_test=len(y),
               macro_f1=round(f1_score(y, p, average="macro"), 3),
               kappa=round(cohen_kappa_score(y, p), 3),
               accuracy=round(float((y == p).mean()), 3))
    if idx is not None:
        f = [f1_score(y[i], p[i], average="macro") for i in idx]
        k = [cohen_kappa_score(y[i], p[i]) for i in idx]
        out.update(f1_low=round(np.nanpercentile(f, 2.5), 3), f1_high=round(np.nanpercentile(f, 97.5), 3),
                   kappa_low=round(np.nanpercentile(k, 2.5), 3), kappa_high=round(np.nanpercentile(k, 97.5), 3))
    return out


def tfidf_lr(C):
    return make_pipeline(TfidfVectorizer(ngram_range=(1, 2), min_df=2, sublinear_tf=True),
                         LogisticRegression(C=C, class_weight="balanced", max_iter=2000))


def fit_tfidf(label_col, name):
    """Choose C by 5-fold cross-validation grouped by thread on the silver labels only."""
    best, best_f = None, -1
    for C in C_GRID:
        p = cross_val_predict(tfidf_lr(C), silver.x, silver[label_col], groups=silver.thread_id,
                              cv=GroupKFold(n_splits=5))
        f = f1_score(silver[label_col], p, average="macro")
        print(f"{name}: C={C} | CV macro-F1 against silver labels: {f:.3f}")
        best, best_f = (C, f) if f > best_f else (best, best_f)
    print(f"{name}: chosen C = {best}")
    return tfidf_lr(best).fit(silver.x, silver[label_col])


# ---------------------------------------------------------------- models
idx = boot_idx(n_test)
rows = []

# majority-class floors (class taken from the silver training labels, not from the test set)
for task, gcol, scol in (("sentiment", "sentiment", "sentiment_llm"), ("stance", "stance", "stance_llm")):
    maj = silver[scol].mode()[0]
    rows.append(result(task, f"Majority class ({maj})", gold.loc[test, gcol], [maj] * n_test))

# VADER on the raw text (it needs capitals, "!" and emojis); standard thresholds, nothing tuned
sia = SentimentIntensityAnalyzer()


def vader_label(t):
    s = sia.polarity_scores(str(t))["compound"]
    return "positive" if s >= 0.05 else "negative" if s <= -0.05 else "neutral"


gold["vader"] = gold.text.map(vader_label)
rows.append(result("sentiment", "VADER", gold.loc[test, "sentiment"], gold.loc[test, "vader"], idx))

# TF-IDF + Logistic Regression, trained on the LLM silver labels
m_sent = fit_tfidf("sentiment_llm", "sentiment")
gold["tfidf"] = m_sent.predict(gold.x)
rows.append(result("sentiment", "TF-IDF + LR (silver labels)", gold.loc[test, "sentiment"], gold.loc[test, "tfidf"], idx))

m_stance = fit_tfidf("stance_llm", "stance")
gold["tfidf_stance"] = m_stance.predict(gold.x)
rows.append(result("stance", "TF-IDF + LR (silver labels)", gold.loc[test, "stance"], gold.loc[test, "tfidf_stance"], idx))

# ---------------------------------------------------------------- outputs
cols = ["task", "model", "n_test", "macro_f1", "f1_low", "f1_high", "kappa", "kappa_low", "kappa_high", "accuracy"]
res = pd.DataFrame(rows).reindex(columns=cols)
res.to_csv(ROOT / "baseline_results_all.csv", index=False)
print(res.to_string(index=False))

gold[["post_id", "split", "sentiment", "vader"]].to_csv(ROOT / "vader_preds.csv", index=False)
gold[["post_id", "split", "sentiment", "tfidf"]].to_csv(ROOT / "tfidf_preds.csv", index=False)
gold[["post_id", "split", "stance", "tfidf_stance"]].to_csv(ROOT / "stance_preds.csv", index=False)

# strongest learned words per class (console only)
for name, m in (("sentiment", m_sent), ("stance", m_stance)):
    vec, lr = m.named_steps["tfidfvectorizer"], m.named_steps["logisticregression"]
    words = vec.get_feature_names_out()
    for i, c in enumerate(lr.classes_):
        print(f"{name} | {c}: " + ", ".join(words[np.argsort(lr.coef_[i])[-12:][::-1]]))

# error examples with text go to a PRIVATE_ file (blocked by .gitignore)
err = []
for task, gcol, pcol, mod in (("sentiment", "sentiment", "tfidf", m_sent), ("stance", "stance", "tfidf_stance", m_stance)):
    t = gold[test].copy()
    t["conf"] = mod.predict_proba(t.x).max(axis=1)
    w = t[t[gcol] != t[pcol]].sort_values("conf", ascending=False).head(10)
    err += [dict(task=task, post_id=r.post_id, gold=getattr(r, gcol), predicted=getattr(r, pcol),
                 confidence=round(r.conf, 2), text=r.text[:200]) for r in w.itertuples()]
pd.DataFrame(err).to_csv(ROOT / "PRIVATE_errors.csv", index=False)

# network file for the cascade trees: no text
net_cols = ["post_id", "video_id", "channel_code", "comment_phase", "thread_id", "parent_id",
            "reply_to_id", "reply_to_type", "author_id", "published_at"]
if set(net_cols) <= set(posts.columns):
    posts[net_cols].to_csv(ROOT / "posts_network.csv", index=False)
    print("saved posts_network.csv:", len(posts), "rows")
else:
    print("posts_network.csv skipped (columns missing in posts_all.csv)")
print("done")