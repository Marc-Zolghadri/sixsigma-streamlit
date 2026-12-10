"""Ajustement de lois de probabilité continues par maximum de vraisemblance.

Chaque ajustement renvoie un objet `Ajustement` : paramètres, log-vraisemblance, critères
(AICc, BIC), fonctions densité / répartition / quantile, et erreurs types obtenues par la
hessienne numérique de la log-vraisemblance.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable

import numpy as np
from scipy import optimize, special, stats

LOG2PI = np.log(2 * np.pi)


# ------------------------------------------------------------------ structure commune
@dataclass
class Ajustement:
    nom: str
    noms_param: list[str]
    valeurs: np.ndarray
    loglik: float
    n: int
    logpdf: Callable[[np.ndarray], np.ndarray]
    cdf: Callable[[np.ndarray], np.ndarray]
    ppf: Callable[[np.ndarray], np.ndarray]
    nll_libre: Callable[[np.ndarray], float] | None = None   # -LL en fonction des paramètres affichés
    note: str = ""
    masse_zero: float = 0.0                                   # Dirac en 0 (loi à zéros en excès)
    erreurs: np.ndarray = field(default=None)

    @property
    def k(self) -> int:
        return len(self.valeurs)

    @property
    def aicc(self) -> float:
        k, n = self.k, self.n
        aic = -2 * self.loglik + 2 * k
        return aic + (2 * k * (k + 1) / (n - k - 1) if n - k - 1 > 0 else np.inf)

    @property
    def bic(self) -> float:
        return -2 * self.loglik + self.k * np.log(self.n)

    def pdf(self, x):
        return np.exp(self.logpdf(np.asarray(x, float)))


def _hessienne(f, p, rel=1e-4):
    p = np.asarray(p, float)
    k = len(p)
    h = rel * np.maximum(np.abs(p), 1e-2)
    H = np.zeros((k, k))
    f0 = f(p)
    for i in range(k):
        for j in range(i, k):
            if i == j:
                e = np.zeros(k); e[i] = h[i]
                H[i, i] = (f(p + e) - 2 * f0 + f(p - e)) / h[i] ** 2
            else:
                ei = np.zeros(k); ei[i] = h[i]
                ej = np.zeros(k); ej[j] = h[j]
                H[i, j] = H[j, i] = (f(p + ei + ej) - f(p + ei - ej) - f(p - ei + ej) + f(p - ei - ej)) / (4 * h[i] * h[j])
    return H


def erreurs_types(a: Ajustement) -> np.ndarray:
    """Erreurs types asymptotiques (inverse de la hessienne de -LL). NaN si non calculable."""
    if a.nll_libre is None:
        return np.full(a.k, np.nan)
    try:
        H = _hessienne(a.nll_libre, a.valeurs)
        if not np.all(np.isfinite(H)):
            return np.full(a.k, np.nan)
        cov = np.linalg.inv(H)
        d = np.diag(cov)
        return np.where(d > 0, np.sqrt(np.abs(d)), np.nan)
    except Exception:  # noqa: BLE001
        return np.full(a.k, np.nan)


def _ppf_numerique(cdf, lo, hi):
    """Quantiles par bissection vectorisée (lois sans quantile explicite)."""
    def ppf(p):
        p = np.atleast_1d(np.asarray(p, float))
        a = np.full(p.shape, lo, float)
        b = np.full(p.shape, hi, float)
        for _ in range(80):
            m = (a + b) / 2
            gauche = cdf(m) < p
            a = np.where(gauche, m, a)
            b = np.where(gauche, b, m)
        return (a + b) / 2
    return ppf


def _scipy(nom, loi, x, noms, valeurs_affichees, vers_scipy, note="", **fixes):
    """Ajustement générique sur une loi scipy ; `vers_scipy` convertit les paramètres affichés en (args)."""
    def nll(p):
        try:
            args = vers_scipy(p)
            v = loi.logpdf(x, *args)
            return -np.sum(v) if np.all(np.isfinite(v)) else 1e300
        except Exception:  # noqa: BLE001
            return 1e300
    p = np.asarray(valeurs_affichees, float)
    args = vers_scipy(p)
    ll = float(np.sum(loi.logpdf(x, *args)))
    return Ajustement(nom, noms, p, ll, len(x),
                      logpdf=lambda t, a=args: loi.logpdf(t, *a),
                      cdf=lambda t, a=args: loi.cdf(t, *a),
                      ppf=lambda q, a=args: loi.ppf(q, *a),
                      nll_libre=nll, note=note)


# ------------------------------------------------------------------ lois simples
def fit_normale(x):
    mu, s = x.mean(), x.std(ddof=0)
    return _scipy("Normale", stats.norm, x, ["μ (moyenne)", "σ (écart-type)"], [mu, s], lambda p: (p[0], p[1]))


def fit_cauchy(x):
    loc, sc = stats.cauchy.fit(x)
    return _scipy("Cauchy", stats.cauchy, x, ["θ (position)", "σ (échelle)"], [loc, sc], lambda p: (p[0], p[1]))


def fit_student(x):
    df, loc, sc = stats.t.fit(x)
    return _scipy("Student t", stats.t, x, ["μ (position)", "σ (échelle)", "ν (degrés de liberté)"],
                  [loc, sc, df], lambda p: (p[2], p[0], p[1]))


def fit_exponentielle(x):
    if np.any(x < 0):
        raise ValueError("valeurs négatives")
    return _scipy("Exponentielle", stats.expon, x, ["σ (échelle = moyenne)"], [x.mean()], lambda p: (0, p[0]))


def fit_gamma(x):
    if np.any(x <= 0):
        raise ValueError("valeurs nulles ou négatives")
    a, _, sc = stats.gamma.fit(x, floc=0)
    return _scipy("Gamma", stats.gamma, x, ["α (forme)", "σ (échelle)"], [a, sc], lambda p: (p[0], 0, p[1]))


def fit_lognormale(x):
    if np.any(x <= 0):
        raise ValueError("valeurs nulles ou négatives")
    lx = np.log(x)
    mu, s = lx.mean(), lx.std(ddof=0)
    return _scipy("Log-normale", stats.lognorm, x, ["μ (moyenne de ln x)", "σ (écart-type de ln x)"], [mu, s],
                  lambda p: (p[1], 0, np.exp(p[0])))


def fit_weibull(x):
    if np.any(x <= 0):
        raise ValueError("valeurs nulles ou négatives")
    c, _, sc = stats.weibull_min.fit(x, floc=0)
    return _scipy("Weibull", stats.weibull_min, x, ["α (échelle)", "β (forme)"], [sc, c], lambda p: (p[1], 0, p[0]))


def fit_exgauss(x):
    K, loc, sc = stats.exponnorm.fit(x)
    return _scipy("Ex-gaussienne", stats.exponnorm, x, ["μ (moyenne de la normale)", "σ (écart-type de la normale)",
                                                        "λ (moyenne de l'exponentielle)"],
                  [loc, sc, K * sc], lambda p: (p[2] / p[1], p[0], p[1]))


# ------------------------------------------------------------------ SHASH (sinh-arcsinh)
def _shash_logpdf(x, g, d, th, s):
    y = (x - th) / s
    w = d * np.arcsinh(y) - g
    return (np.log(d) + np.log(np.cosh(w)) - np.log(s) - 0.5 * np.log1p(y * y)
            - 0.5 * LOG2PI - 0.5 * np.sinh(w) ** 2)


def _shash_cdf(x, g, d, th, s):
    return stats.norm.cdf(np.sinh(d * np.arcsinh((x - th) / s) - g))


def _shash_ppf(q, g, d, th, s):
    z = stats.norm.ppf(q)
    return th + s * np.sinh((np.arcsinh(z) + g) / d)


def _fit_shash_params(x):
    med, sd = np.median(x), x.std()
    best = None

    ls_min, ld_min, ld_max = np.log(0.02 * sd + 1e-12), np.log(0.2), np.log(10)

    def nll(p):
        g, ld, th, ls = p
        if ls < ls_min or not ld_min <= ld <= ld_max:
            return 1e300
        v = _shash_logpdf(x, g, np.exp(ld), th, np.exp(ls))
        return -np.sum(v) if np.all(np.isfinite(v)) else 1e300

    for g0 in (0.0, -0.5, 0.5):
        for d0 in (1.0, 0.7, 1.5):
            r = optimize.minimize(nll, [g0, np.log(d0), med, np.log(max(sd, 1e-9))], method="Nelder-Mead",
                                  options=dict(maxiter=4000, xatol=1e-8, fatol=1e-9))
            if best is None or r.fun < best.fun:
                best = r
    g, ld, th, ls = best.x
    return np.array([g, np.exp(ld), th, np.exp(ls)])


def fit_shash(x):
    p = _fit_shash_params(x)

    def nll(q):
        if q[1] <= 0 or q[3] <= 0:
            return 1e300
        v = _shash_logpdf(x, *q)
        return -np.sum(v) if np.all(np.isfinite(v)) else 1e300
    ll = -nll(p)
    return Ajustement("SHASH", ["γ (asymétrie)", "δ (forme des queues)", "θ (position)", "σ (échelle)"], p, ll, len(x),
                      logpdf=lambda t, q=p: _shash_logpdf(np.asarray(t, float), *q),
                      cdf=lambda t, q=p: _shash_cdf(np.asarray(t, float), *q),
                      ppf=lambda u, q=p: _shash_ppf(np.asarray(u, float), *q), nll_libre=nll)


def fit_shash_zero(x):
    """SHASH avec un Dirac en 0 : P(X = 0) = π, sinon loi SHASH."""
    zero = x == 0
    n0, n = int(zero.sum()), len(x)
    if n0 == 0:
        raise ValueError("aucune valeur égale à 0")
    if n - n0 < 8:
        raise ValueError("trop peu de valeurs non nulles")
    xz = x[~zero]
    p = _fit_shash_params(xz)
    pi = n0 / n
    vals = np.r_[pi, p]

    def nll(q):
        pi_, g, d, th, s = q
        if not 0 < pi_ < 1 or d <= 0 or s <= 0:
            return 1e300
        v = _shash_logpdf(xz, g, d, th, s)
        if not np.all(np.isfinite(v)):
            return 1e300
        return -(n0 * np.log(pi_) + (n - n0) * np.log(1 - pi_) + np.sum(v))
    ll = -nll(vals)

    def logpdf(t, q=vals):
        t = np.asarray(t, float)
        return np.log(1 - q[0]) + _shash_logpdf(t, *q[1:])

    def cdf(t, q=vals):
        t = np.asarray(t, float)
        return (1 - q[0]) * _shash_cdf(t, *q[1:]) + q[0] * (t >= 0)

    lo, hi = min(x.min(), 0) - 10 * x.std() - 1, max(x.max(), 0) + 10 * x.std() + 1
    a = Ajustement("SHASH avec zéros (Dirac en 0)", ["π (proportion de zéros)", "γ (asymétrie)", "δ (forme des queues)",
                                                     "θ (position)", "σ (échelle)"], vals, ll, n,
                   logpdf=logpdf, cdf=cdf, ppf=_ppf_numerique(cdf, lo, hi), nll_libre=nll,
                   note=f"{n0} valeurs nulles sur {n}", masse_zero=pi)
    return a


# ------------------------------------------------------------------ Johnson (SU, SB, SL)
def fit_johnson(x):
    """Système de Johnson : on ajuste SU, SB et SL (log-normale à seuil) et on garde la meilleure vraisemblance."""
    cands = []
    try:
        a, b, loc, sc = stats.johnsonsu.fit(x)
        cands.append(("SU", stats.johnsonsu, (a, b, loc, sc)))
    except Exception:  # noqa: BLE001
        pass
    try:
        a, b, loc, sc = stats.johnsonsb.fit(x, loc=x.min() - 0.05 * np.ptp(x), scale=1.1 * np.ptp(x) + 1e-9)
        if np.all(np.isfinite(stats.johnsonsb.logpdf(x, a, b, loc, sc))):
            cands.append(("SB", stats.johnsonsb, (a, b, loc, sc)))
    except Exception:  # noqa: BLE001
        pass
    try:
        s, loc, sc = stats.lognorm.fit(x, loc=x.min() - 0.1 * np.ptp(x) - 1e-9)
        if np.all(np.isfinite(stats.lognorm.logpdf(x, s, loc, sc))) and loc < x.min() - 1e-6 * (np.ptp(x) + 1):
            cands.append(("SL", stats.lognorm, (s, loc, sc)))
    except Exception:  # noqa: BLE001
        pass
    if not cands:
        raise ValueError("aucune famille de Johnson n'a convergé")
    typ, loi, args = max(cands, key=lambda c: np.sum(c[1].logpdf(x, *c[2])))
    if typ == "SL":
        s, loc, sc = args
        noms = ["γ", "δ", "θ (seuil)"]
        vals = [-np.log(sc) / s, 1 / s, loc]
        conv = lambda p: (1 / p[1], p[2], np.exp(-p[0] / p[1]))  # noqa: E731
        return _scipy("Johnson", loi, x, noms, vals, conv, note="type SL (log-normale à seuil)")
    a, b, loc, sc = args
    return _scipy("Johnson", loi, x, ["γ", "δ", "θ (position)", "σ (échelle)"], [a, b, loc, sc],
                  lambda p: (p[0], p[1], p[2], p[3]), note=f"type {typ} ({'non borné' if typ == 'SU' else 'borné'})")


# ------------------------------------------------------------------ mélanges de normales (EM)
def _em_melange(x, k, essais=8, seed=0):
    rng = np.random.default_rng(seed)
    n = len(x)
    best = None
    qs = np.quantile(x, (np.arange(k) + 0.5) / k)
    for e in range(essais):
        mu = qs.copy() if e == 0 else rng.choice(x, k, replace=False)
        sd = np.full(k, x.std() / k + 1e-9)
        sd_min = 0.05 * x.std() + 1e-12
        w = np.full(k, 1 / k)
        ll_old = -np.inf
        for _ in range(1000):
            lp = np.log(w) + stats.norm.logpdf(x[:, None], mu, sd)
            lse = special.logsumexp(lp, axis=1)
            r = np.exp(lp - lse[:, None])
            nk = r.sum(0) + 1e-12
            w = nk / n
            mu = (r * x[:, None]).sum(0) / nk
            sd = np.sqrt((r * (x[:, None] - mu) ** 2).sum(0) / nk)
            sd = np.maximum(sd, sd_min)
            if np.any(nk < 3):          # composante vide : on la relance sur un point au hasard
                j = int(np.argmin(nk))
                mu[j], sd[j], w[j] = rng.choice(x), x.std() / k, 1 / k
                w = w / w.sum()
            ll = lse.sum()
            if ll - ll_old < 1e-10 * (abs(ll) + 1):
                break
            ll_old = ll
        if best is None or ll > best[0]:
            best = (ll, w.copy(), mu.copy(), sd.copy())
    ll, w, mu, sd = best
    o = np.argsort(mu)
    return ll, w[o], mu[o], sd[o]


def fit_melange(x, k):
    if len(x) < 6 * k:
        raise ValueError(f"trop peu de données pour {k} composantes")
    ll, w, mu, sd = _em_melange(x, k)
    vals = np.r_[mu, sd, w[:-1]]
    noms = [f"μ{i + 1}" for i in range(k)] + [f"σ{i + 1}" for i in range(k)] + [f"π{i + 1} (proportion)" for i in range(k - 1)]

    def decoupe(q):
        m, s, p = q[:k], q[k:2 * k], q[2 * k:]
        return m, s, np.r_[p, 1 - p.sum()]

    def nll(q):
        m, s, p = decoupe(q)
        if np.any(s <= 0) or np.any(p <= 0) or np.any(p >= 1):
            return 1e300
        return -special.logsumexp(np.log(p) + stats.norm.logpdf(x[:, None], m, s), axis=1).sum()

    def logpdf(t, q=vals):
        m, s, p = decoupe(q)
        t = np.atleast_1d(np.asarray(t, float))
        return special.logsumexp(np.log(p) + stats.norm.logpdf(t[:, None], m, s), axis=1)

    def cdf(t, q=vals):
        m, s, p = decoupe(q)
        t = np.atleast_1d(np.asarray(t, float))
        return (p * stats.norm.cdf(t[:, None], m, s)).sum(1)

    lo, hi = (mu - 10 * sd).min(), (mu + 10 * sd).max()
    return Ajustement(f"Mélange de {k} normales", noms, vals, float(ll), len(x), logpdf=logpdf, cdf=cdf,
                      ppf=_ppf_numerique(cdf, lo, hi), nll_libre=nll)


# ------------------------------------------------------------------ catalogue
LOIS: dict[str, Callable] = {
    "Normale": fit_normale,
    "Cauchy": fit_cauchy,
    "Student t": fit_student,
    "SHASH": fit_shash,
    "SHASH avec zéros (Dirac en 0)": fit_shash_zero,
    "Exponentielle": fit_exponentielle,
    "Ex-gaussienne": fit_exgauss,
    "Gamma": fit_gamma,
    "Log-normale": fit_lognormale,
    "Weibull": fit_weibull,
    "Mélange de 2 normales": lambda x: fit_melange(x, 2),
    "Mélange de 3 normales": lambda x: fit_melange(x, 3),
    "Johnson": fit_johnson,
}


def ajuster_tout(x, lois=None):
    """Ajuste toutes les lois demandées. Renvoie (ajustements triés par AICc, {loi: raison de l'échec})."""
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    ok, ko = [], {}
    for nom in (lois or LOIS):
        try:
            a = LOIS[nom](x)
            if not np.isfinite(a.loglik):
                raise ValueError("vraisemblance non finie")
            if degenere(a, x):
                raise ValueError("ajustement dégénéré : pic de densité sur des valeurs répétées")
            a.erreurs = erreurs_types(a)
            ok.append(a)
        except Exception as e:  # noqa: BLE001
            ko[nom] = str(e) or e.__class__.__name__
    ok.sort(key=lambda a: a.aicc)
    return ok, ko


def degenere(a: Ajustement, x) -> bool:
    """Vrai si la densité forme un pic irréaliste sur des valeurs (souvent des ex aequo ou des zéros)."""
    xc = x[x != 0] if a.masse_zero > 0 else x
    q1, q3 = np.percentile(xc, [25, 75])
    echelle = (q3 - q1) or xc.std() or 1.0
    with np.errstate(all="ignore"):
        d = a.pdf(xc)
    return bool(np.nanmax(d) * echelle > 50)


def ks_stat(a: Ajustement, x) -> float:
    """Statistique de Kolmogorov-Smirnov (écart maximal entre répartitions empirique et ajustée)."""
    xs = np.sort(np.asarray(x, float))
    n = len(xs)
    F = np.clip(a.cdf(xs), 0, 1)
    i = np.arange(1, n + 1)
    return float(max(np.max(i / n - F), np.max(F - (i - 1) / n)))


def ad_stat(a: Ajustement, x) -> float:
    """Statistique d'Anderson-Darling (plus sensible aux queues). Non définie si la loi a un Dirac."""
    xs = np.sort(np.asarray(x, float))
    n = len(xs)
    F = np.clip(a.cdf(xs), 1e-12, 1 - 1e-12)
    i = np.arange(1, n + 1)
    return float(-n - np.mean((2 * i - 1) * (np.log(F) + np.log(1 - F[::-1]))))
