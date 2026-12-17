"""BIB #3 - post-hoc OOD scores: the math (pure numpy, no torch).

Implements the two scores Sec. R14 of the recipes file records as
never computed for this programme:

  energy score      E(x) = -logsumexp_c( logit_c(x) )          (T = 1)
                    Higher energy = more abnormal. For this
                    detector the logits are the detection's own
                    head-group class logits at its anchor (the
                    published energy score assumes one classifier;
                    the per-group adaptation is stated in the
                    build note, not hidden).

  Mahalanobis       D(x) = min_c  sqrt( (f - mu_c)' S^-1 (f - mu_c) )
                    over class Gaussians fitted on GT-matched
                    validation features, tied covariance with
                    shrinkage. f = the shared-conv feature vector
                    (64-d) at the detection's anchor location -
                    the penultimate representation every head
                    reads. Higher = more abnormal.

  AUROC             rank-based, ties at 0.5 - the separation
                    measure the grade is stated in.

Built with AI assistance (Beulah), directed, run, and reviewed by
Narsiesse - assistance labelled openly, per his standing rule.
"""
import numpy as np


def logsumexp(v, axis=-1):
    m = np.max(v, axis=axis, keepdims=True)
    out = m + np.log(np.sum(np.exp(v - m), axis=axis, keepdims=True))
    return np.squeeze(out, axis=axis)


def energy_score(logits):
    """logits (..., C) -> energy (...,), higher = more abnormal."""
    logits = np.asarray(logits, dtype=np.float64)
    return -logsumexp(logits, axis=-1)


def fit_gaussians(features, labels, shrinkage=0.05):
    """features (N, D), labels (N,) -> dict label -> (mean, precision).

    Tied covariance across classes (the standard Mahalanobis-detector
    form), shrunk toward a scaled identity so a thin class cannot
    produce a singular system; the shrinkage is printed by callers.
    """
    features = np.asarray(features, dtype=np.float64)
    labels = np.asarray(labels)
    d = features.shape[1]
    centred = np.empty_like(features)
    means = {}
    for lab in np.unique(labels):
        m = labels == lab
        means[lab] = features[m].mean(axis=0)
        centred[m] = features[m] - means[lab]
    cov = (centred.T @ centred) / max(len(features) - len(means), 1)
    cov += shrinkage * np.trace(cov) / d * np.eye(d)
    precision = np.linalg.inv(cov)
    return {lab: (means[lab], precision) for lab in means}


def mahalanobis(features, gaussians, labels=None):
    """features (N, D) -> (N,) min distance over the fitted classes,
    or the distance to each row's own label when labels are given."""
    features = np.asarray(features, dtype=np.float64)
    out = np.empty(len(features), dtype=np.float64)
    if labels is None:
        best = np.full(len(features), np.inf)
        for mean, precision in gaussians.values():
            diff = features - mean
            dist = np.einsum("ij,jk,ik->i", diff, precision, diff)
            best = np.minimum(best, dist)
        return np.sqrt(np.maximum(best, 0.0))
    for lab in np.unique(labels):
        m = labels == lab
        mean, precision = gaussians[lab]
        diff = features[m] - mean
        out[m] = np.sqrt(np.maximum(
            np.einsum("ij,jk,ik->i", diff, precision, diff), 0.0))
    return out


def auroc(scores, positive):
    """AUROC of scores for the boolean positive mask (rank method)."""
    scores = np.asarray(scores, dtype=np.float64)
    positive = np.asarray(positive, dtype=bool)
    n_pos = int(positive.sum())
    n_neg = int((~positive).sum())
    if n_pos == 0 or n_neg == 0:
        return float("nan")
    order = np.argsort(scores, kind="stable")
    ranks = np.empty(len(scores), dtype=np.float64)
    ranks[order] = np.arange(1, len(scores) + 1)
    # average ranks for ties
    s_sorted = scores[order]
    i = 0
    while i < len(s_sorted):
        j = i
        while j + 1 < len(s_sorted) and s_sorted[j + 1] == s_sorted[i]:
            j += 1
        if j > i:
            ranks[order[i:j + 1]] = ranks[order[i:j + 1]].mean()
        i = j + 1
    return float((ranks[positive].sum()
                  - n_pos * (n_pos + 1) / 2.0) / (n_pos * n_neg))
