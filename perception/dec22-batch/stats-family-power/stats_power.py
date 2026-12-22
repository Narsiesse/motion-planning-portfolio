#!/usr/bin/env python3
"""McNemar discordant-pair sample-size table. Normal approximation.

Power for paired binary outcomes is driven by discordant pairs (pairs
where the two arms disagree), not total n. Given pi = share of
discordant pairs favouring one arm, required discordant pairs:
  n_d = [z(1-alpha/2)*0.5 + z(power)*sqrt(pi(1-pi))]^2 / (pi-0.5)^2
Total pairs needed = n_d / discordant_rate. Margins alone cannot give
power: discordant count is unknown from margins.
"""
import math
from statistics import NormalDist

ND = NormalDist()


def _cdf(k, n, p):
    return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i)
               for i in range(k + 1))


def exact_power(n, pi, alpha):
    """Exact two-sided binomial (McNemar) power at n discordant pairs."""
    c = -1
    for k in range(n // 2 + 1):
        if 2 * _cdf(k, n, 0.5) <= alpha:
            c = k
    if c < 0:
        return 0.0
    return _cdf(c, n, pi) + (1 - _cdf(n - c - 1, n, pi))


def discordant_needed(pi, alpha=0.05, power=0.8):
    """Normal-approx start, bumped until exact power >= target. Two-sided."""
    za = ND.inv_cdf(1 - alpha / 2)
    zp = ND.inv_cdf(power)
    n = math.ceil((za * 0.5 + zp * math.sqrt(pi * (1 - pi))) ** 2
                  / (pi - 0.5) ** 2)
    while exact_power(n, pi, alpha) < power:
        n += 1
    return n


def holm(pvalues, alpha=0.05):
    """Holm step-down: returns list of reject booleans in input order."""
    m = len(pvalues)
    order = sorted(range(m), key=lambda i: pvalues[i])
    reject = [False] * m
    for rank, idx in enumerate(order):
        if pvalues[idx] <= alpha / (m - rank):
            reject[idx] = True
        else:
            break
    return reject


if __name__ == "__main__":
    print("pi  n_discordant(alpha=.05)  n_discordant(alpha=.0125 Holm first step, m=4)")
    for pi in (0.6, 0.65, 0.7, 0.75, 0.8, 0.9):
        print("%.2f  %d  %d" % (pi, discordant_needed(pi, 0.05),
                                discordant_needed(pi, 0.0125)))
    # self-checks
    assert discordant_needed(0.7, 0.05) == 49
    assert discordant_needed(0.7, 0.0125) == 70
    assert holm([0.001, 0.02, 0.04, 0.5]) == [True, False, False, False]
    assert holm([0.001, 0.01, 0.02, 0.04]) == [True, True, True, True]
    for alpha in (0.05, 0.0125):
        for pi in (0.6, 0.65, 0.7, 0.75, 0.8, 0.9):
            assert exact_power(discordant_needed(pi, alpha), pi, alpha) >= 0.8
    print("SELF-CHECK PASS")
