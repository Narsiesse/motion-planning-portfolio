"""BIB Calibration (#32) core math: temperature scaling + ECE.

Pure functions, no data access. The notebook (bib-calibration.ipynb)
imports these; they are desk-tested on synthetic miscalibrated scores
in the build note.

Definitions (registered in the notebook before any run):
  - A detection's score p is treated as a probability of correctness
    (correct = greedily matched to a visible in-range GT cuboid of its
    own class group under the Arm 8 distance protocol, <= 2.0 m).
  - Temperature scaling: p' = sigmoid(logit(p) / T), one scalar T > 0,
    fitted by minimising the binary NLL of correctness on the FIT half.
  - ECE: 10 equal-width confidence bins over [0, 1]; per bin,
    |mean confidence - fraction correct| weighted by bin share.
    Detections below the extraction floor (0.10, the runner's storage
    floor) do not exist in the record and are not invented here.

Built with AI assistance (Beulah), directed, run, and reviewed by
Narsiesse - assistance labelled openly, per his standing rule.
"""
import numpy as np
from scipy.optimize import minimize_scalar

EPS = 1e-6
T_BOUNDS = (0.05, 20.0)


def logit(p):
    p = np.clip(np.asarray(p, dtype=np.float64), EPS, 1.0 - EPS)
    return np.log(p / (1.0 - p))


def sigmoid(z):
    return 1.0 / (1.0 + np.exp(-z))


def apply_temperature(p, T):
    return sigmoid(logit(p) / float(T))


def nll(p, y, T):
    q = np.clip(apply_temperature(p, T), EPS, 1.0 - EPS)
    y = np.asarray(y, dtype=np.float64)
    return float(-np.mean(y * np.log(q) + (1.0 - y) * np.log(1.0 - q)))


def fit_temperature(p, y):
    """Fit the single temperature on (scores, correctness). Returns
    (T, nll_at_T). T is bounded to T_BOUNDS; a T on a bound is a
    registered kill signal (K-CAL-2), not a usable temperature."""
    p = np.asarray(p, dtype=np.float64)
    y = np.asarray(y, dtype=np.float64)
    res = minimize_scalar(lambda t: nll(p, y, t), bounds=T_BOUNDS,
                          method="bounded",
                          options={"xatol": 1e-4})
    return float(res.x), float(res.fun)


def ece(p, y, n_bins=10):
    """Expected calibration error, equal-width bins. Returns
    (ece, bins) where bins is a list of per-bin dicts."""
    p = np.asarray(p, dtype=np.float64)
    y = np.asarray(y, dtype=np.float64)
    n = len(p)
    bins = []
    total = 0.0
    edges = np.linspace(0.0, 1.0, n_bins + 1)
    for b in range(n_bins):
        lo, hi = edges[b], edges[b + 1]
        m = (p > lo) & (p <= hi) if b else (p >= lo) & (p <= hi)
        k = int(m.sum())
        if k == 0:
            bins.append({"lo": float(lo), "hi": float(hi), "n": 0,
                         "conf": None, "acc": None})
            continue
        conf = float(p[m].mean())
        acc = float(y[m].mean())
        total += (k / n) * abs(conf - acc)
        bins.append({"lo": float(lo), "hi": float(hi), "n": k,
                     "conf": round(conf, 4), "acc": round(acc, 4)})
    return float(total), bins


def raw_equivalent(calibrated_threshold, T):
    """The raw score that temperature T maps onto the calibrated
    threshold: thresholding calibrated scores at c is identical to
    thresholding raw scores at sigmoid(T * logit(c))."""
    return float(sigmoid(float(T) * logit(np.array([calibrated_threshold]))[0]))
