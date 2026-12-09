"""Calculs d'intervalles de confiance et de tests (fonctions pures, sans interface).

Convention pour les alternatives : "two" (≠), "greater" (>), "less" (<).
Convention pour les intervalles : side = "two" (bilatéral), "lower" (borne inférieure seule),
"upper" (borne supérieure seule).
"""
from dataclasses import dataclass
import math

import numpy as np
from scipy import stats


@dataclass
class TestResult:
    stat: float
    p: float
    df: float | None = None
    dist: object = None          # loi de la statistique sous H0 (scipy figée)
    stat_name: str = "t"
    extra: dict | None = None


def _q(conf: float, side: str) -> float:
    """Ordre du quantile à utiliser."""
    return (1 + conf) / 2 if side == "two" else conf


def _bounds(est, half_lo, half_hi, side):
    lo = est - half_lo if side in ("two", "lower") else -math.inf
    hi = est + half_hi if side in ("two", "upper") else math.inf
    return lo, hi


def p_from(dist, stat, alt):
    if alt == "two":
        # loi symétrique centrée (t, z) ; pour F/χ² on traite à part
        return float(min(1.0, 2 * dist.sf(abs(stat))))
    if alt == "greater":
        return float(dist.sf(stat))
    return float(dist.cdf(stat))


# ───────────────────────────── Une moyenne ─────────────────────────────

def ci_mean(n, xbar, s, conf=0.95, side="two", sigma_known=None):
    if sigma_known:
        se = sigma_known / math.sqrt(n)
        q = stats.norm.ppf(_q(conf, side))
        df = None
    else:
        se = s / math.sqrt(n)
        df = n - 1
        q = stats.t.ppf(_q(conf, side), df)
    lo, hi = _bounds(xbar, q * se, q * se, side)
    return dict(lo=lo, hi=hi, se=se, q=q, df=df, margin=q * se)


def ci_sd(n, s, conf=0.95, side="two"):
    df = n - 1
    a = 1 - conf
    if side == "two":
        lo = math.sqrt(df * s**2 / stats.chi2.ppf(1 - a / 2, df))
        hi = math.sqrt(df * s**2 / stats.chi2.ppf(a / 2, df))
    elif side == "lower":
        lo, hi = math.sqrt(df * s**2 / stats.chi2.ppf(1 - a, df)), math.inf
    else:
        lo, hi = 0.0, math.sqrt(df * s**2 / stats.chi2.ppf(a, df))
    return dict(lo=lo, hi=hi)


def test_mean(n, xbar, s, mu0, alt="two", sigma_known=None) -> TestResult:
    if sigma_known:
        se = sigma_known / math.sqrt(n)
        z = (xbar - mu0) / se
        d = stats.norm()
        return TestResult(z, p_from(d, z, alt), None, d, "z")
    se = s / math.sqrt(n)
    t = (xbar - mu0) / se
    d = stats.t(n - 1)
    return TestResult(t, p_from(d, t, alt), n - 1, d, "t")


def test_variance(n, s, sigma0, alt="two") -> TestResult:
    df = n - 1
    chi = df * s**2 / sigma0**2
    d = stats.chi2(df)
    if alt == "two":
        p = 2 * min(d.cdf(chi), d.sf(chi))
    elif alt == "greater":
        p = d.sf(chi)
    else:
        p = d.cdf(chi)
    return TestResult(chi, float(min(p, 1.0)), df, d, "χ²")


# ───────────────────────────── Une proportion ─────────────────────────────

def ci_prop(x, n, conf=0.95, side="two", method="wilson"):
    p = x / n
    q = stats.norm.ppf(_q(conf, side))
    a = 1 - conf
    if method == "wald":
        se = math.sqrt(p * (1 - p) / n)
        lo, hi = _bounds(p, q * se, q * se, side)
    elif method == "wilson":
        den = 1 + q**2 / n
        c = (p + q**2 / (2 * n)) / den
        h = q * math.sqrt(p * (1 - p) / n + q**2 / (4 * n**2)) / den
        lo, hi = _bounds(c, h, h, side)
    else:  # exact Clopper-Pearson
        aa = a / 2 if side == "two" else a
        lo = 0.0 if x == 0 else stats.beta.ppf(aa, x, n - x + 1)
        hi = 1.0 if x == n else stats.beta.ppf(1 - aa, x + 1, n - x)
        if side == "lower":
            hi = math.inf
        if side == "upper":
            lo = -math.inf
    lo = max(lo, 0.0) if lo != -math.inf else 0.0
    hi = min(hi, 1.0) if hi != math.inf else 1.0
    return dict(lo=lo, hi=hi, p=p)


def test_prop(x, n, p0, alt="two", method="exact") -> TestResult:
    if method == "exact":
        r = stats.binomtest(int(x), int(n), p0, alternative={"two": "two-sided"}.get(alt, alt))
        return TestResult(x, float(r.pvalue), None, stats.binom(int(n), p0), "X")
    se = math.sqrt(p0 * (1 - p0) / n)
    z = (x / n - p0) / se
    d = stats.norm()
    return TestResult(z, p_from(d, z, alt), None, d, "z")


# ───────────────────────────── Deux moyennes ─────────────────────────────

def two_means(n1, m1, s1, n2, m2, s2, equal_var=False):
    diff = m1 - m2
    if equal_var:
        df = n1 + n2 - 2
        sp2 = ((n1 - 1) * s1**2 + (n2 - 1) * s2**2) / df
        se = math.sqrt(sp2 * (1 / n1 + 1 / n2))
    else:
        v1, v2 = s1**2 / n1, s2**2 / n2
        se = math.sqrt(v1 + v2)
        df = (v1 + v2) ** 2 / (v1**2 / (n1 - 1) + v2**2 / (n2 - 1))
    return diff, se, df


def ci_two_means(n1, m1, s1, n2, m2, s2, conf=0.95, side="two", equal_var=False):
    diff, se, df = two_means(n1, m1, s1, n2, m2, s2, equal_var)
    q = stats.t.ppf(_q(conf, side), df)
    lo, hi = _bounds(diff, q * se, q * se, side)
    return dict(lo=lo, hi=hi, diff=diff, se=se, df=df, q=q)


def test_two_means(n1, m1, s1, n2, m2, s2, delta0=0.0, alt="two", equal_var=False) -> TestResult:
    diff, se, df = two_means(n1, m1, s1, n2, m2, s2, equal_var)
    t = (diff - delta0) / se
    d = stats.t(df)
    return TestResult(t, p_from(d, t, alt), df, d, "t")


# ───────────────────────────── Deux proportions ─────────────────────────────

def ci_two_props(x1, n1, x2, n2, conf=0.95, side="two", method="newcombe"):
    p1, p2 = x1 / n1, x2 / n2
    diff = p1 - p2
    q = stats.norm.ppf(_q(conf, side))
    if method == "wald":
        se = math.sqrt(p1 * (1 - p1) / n1 + p2 * (1 - p2) / n2)
        lo, hi = _bounds(diff, q * se, q * se, side)
    else:  # Newcombe (score de Wilson hybride)
        w1 = ci_prop(x1, n1, conf, "two" if side == "two" else "two", "wilson")
        w2 = ci_prop(x2, n2, conf, "two", "wilson")
        if side != "two":
            # niveau unilatéral : on recalcule les bornes de Wilson au niveau 2·conf − 1
            c2 = 2 * conf - 1
            w1 = ci_prop(x1, n1, c2, "two", "wilson")
            w2 = ci_prop(x2, n2, c2, "two", "wilson")
        dl = math.sqrt((p1 - w1["lo"]) ** 2 + (w2["hi"] - p2) ** 2)
        du = math.sqrt((w1["hi"] - p1) ** 2 + (p2 - w2["lo"]) ** 2)
        lo, hi = _bounds(diff, dl, du, side)
    return dict(lo=max(lo, -1.0), hi=min(hi, 1.0), diff=diff, p1=p1, p2=p2)


def test_two_props(x1, n1, x2, n2, alt="two", method="z") -> TestResult:
    p1, p2 = x1 / n1, x2 / n2
    if method == "fisher":
        table = [[x1, n1 - x1], [x2, n2 - x2]]
        _, p = stats.fisher_exact(table, alternative={"two": "two-sided"}.get(alt, alt))
        return TestResult(p1 - p2, float(p), None, None, "p̂₁ − p̂₂")
    pp = (x1 + x2) / (n1 + n2)
    se = math.sqrt(pp * (1 - pp) * (1 / n1 + 1 / n2))
    z = (p1 - p2) / se if se > 0 else 0.0
    d = stats.norm()
    return TestResult(z, p_from(d, z, alt), None, d, "z", extra=dict(pooled=pp))


# ───────────────────────────── Deux variances ─────────────────────────────

def ci_var_ratio(n1, s1, n2, s2, conf=0.95, side="two"):
    """IC du rapport σ₁²/σ₂²."""
    r = s1**2 / s2**2
    d1, d2 = n1 - 1, n2 - 1
    a = 1 - conf
    if side == "two":
        lo = r / stats.f.ppf(1 - a / 2, d1, d2)
        hi = r / stats.f.ppf(a / 2, d1, d2)
    elif side == "lower":
        lo, hi = r / stats.f.ppf(1 - a, d1, d2), math.inf
    else:
        lo, hi = 0.0, r / stats.f.ppf(a, d1, d2)
    return dict(lo=lo, hi=hi, ratio=r)


def test_two_vars(n1, s1, n2, s2, alt="two", ratio0=1.0) -> TestResult:
    F = (s1**2 / s2**2) / ratio0
    d = stats.f(n1 - 1, n2 - 1)
    if alt == "two":
        p = 2 * min(d.cdf(F), d.sf(F))
    elif alt == "greater":
        p = d.sf(F)
    else:
        p = d.cdf(F)
    return TestResult(F, float(min(p, 1.0)), (n1 - 1, n2 - 1), d, "F")


# ───────────────────────────── Tailles d'échantillon ─────────────────────────────

def n_for_mean(E, sigma, conf=0.95):
    z = stats.norm.ppf((1 + conf) / 2)
    return math.ceil((z * sigma / E) ** 2)


def n_for_prop(E, p=0.5, conf=0.95):
    z = stats.norm.ppf((1 + conf) / 2)
    return math.ceil(z**2 * p * (1 - p) / E**2)


def n_for_test_mean(delta, sigma, alpha=0.05, power=0.80, alt="two", samples=1):
    """n (par groupe) pour détecter un écart delta — approximation normale, raffinée avec la loi t."""
    za = stats.norm.ppf(1 - alpha / 2) if alt == "two" else stats.norm.ppf(1 - alpha)
    zb = stats.norm.ppf(power)
    k = 2 if samples == 2 else 1
    n = max(2, math.ceil(k * ((za + zb) * sigma / delta) ** 2))
    # raffinement : puissance exacte avec la loi t non centrale
    for _ in range(200):
        df = (n - 1) if samples == 1 else 2 * (n - 1)
        nc = delta / (sigma * math.sqrt(k / n))
        if alt == "two":
            tc = stats.t.ppf(1 - alpha / 2, df)
            pw = stats.nct.sf(tc, df, nc) + stats.nct.cdf(-tc, df, nc)
        else:
            tc = stats.t.ppf(1 - alpha, df)
            pw = stats.nct.sf(tc, df, nc)
        if pw >= power:
            return n, pw
        n += 1
    return n, pw


def summarize(x):
    x = np.asarray(x, dtype=float)
    return len(x), float(np.mean(x)), float(np.std(x, ddof=1)) if len(x) > 1 else float("nan")
