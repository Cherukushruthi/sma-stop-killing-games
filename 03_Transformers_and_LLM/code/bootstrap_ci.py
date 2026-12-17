import numpy as np
from sklearn.metrics import f1_score, cohen_kappa_score

def boot_ci(gold, pred, metric, labels=None, n=2000, seed=42):
    """95% percentile bootstrap over the same comments (resample rows with replacement)."""
    gold, pred = np.asarray(gold), np.asarray(pred)
    rng = np.random.default_rng(seed)
    f = (lambda g, p: f1_score(g, p, average="macro", labels=labels, zero_division=0)) if metric == "f1" \
        else (lambda g, p: cohen_kappa_score(g, p))
    stats = [f(gold[i], pred[i]) for i in (rng.integers(0, len(gold), len(gold)) for _ in range(n))]
    return round(float(f(gold, pred)), 3), round(float(np.percentile(stats, 2.5)), 3), round(float(np.percentile(stats, 97.5)), 3)
