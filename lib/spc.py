"""Constantes et calculs des cartes de contrôle (SPC)."""
import math

import numpy as np

D2 = {2: 1.128, 3: 1.693, 4: 2.059, 5: 2.326, 6: 2.534, 7: 2.704, 8: 2.847, 9: 2.970, 10: 3.078, 11: 3.173,
      12: 3.258, 13: 3.336, 14: 3.407, 15: 3.472, 16: 3.532, 17: 3.588, 18: 3.640, 19: 3.689, 20: 3.735,
      21: 3.778, 22: 3.819, 23: 3.858, 24: 3.895, 25: 3.931}
D3_ = {2: 0.853, 3: 0.888, 4: 0.880, 5: 0.864, 6: 0.848, 7: 0.833, 8: 0.820, 9: 0.808, 10: 0.797, 11: 0.787,
       12: 0.778, 13: 0.770, 14: 0.763, 15: 0.756, 16: 0.750, 17: 0.744, 18: 0.739, 19: 0.734, 20: 0.729,
       21: 0.724, 22: 0.720, 23: 0.716, 24: 0.712, 25: 0.708}


def c4(n: int) -> float:
    return math.sqrt(2 / (n - 1)) * math.exp(math.lgamma(n / 2) - math.lgamma((n - 1) / 2))


def sigma_within(x, groups=None):
    """Écart-type intra (court terme). Renvoie (σ, description de la méthode)."""
    x = np.asarray(x, float)
    if groups is None:
        mr = np.abs(np.diff(x))
        return mr.mean() / D2[2], "MR̄ / d₂ (étendues mobiles)"
    groups = [np.asarray(g, float) for g in groups if len(g) >= 2]
    sizes = {len(g) for g in groups}
    if len(sizes) == 1 and (k := sizes.pop()) <= 9:
        rbar = np.mean([g.max() - g.min() for g in groups])
        return rbar / D2[k], f"R̄ / d₂ (sous-groupes de {k})"
    df = sum(len(g) - 1 for g in groups)
    sp = math.sqrt(sum(((g - g.mean()) ** 2).sum() for g in groups) / df)
    return sp / c4(df + 1), "écart-type groupé / c₄"


# ───────────────────────────── Cartes ─────────────────────────────

def chart_imr(x):
    x = np.asarray(x, float)
    mr = np.abs(np.diff(x))
    mrbar = mr.mean()
    sig = mrbar / D2[2]
    cl = x.mean()
    i_chart = dict(y=x, cl=cl, ucl=np.full(len(x), cl + 3 * sig), lcl=np.full(len(x), cl - 3 * sig), sigma=np.full(len(x), sig))
    mr_chart = dict(y=np.r_[np.nan, mr], cl=mrbar, ucl=np.full(len(x), 3.267 * mrbar), lcl=np.zeros(len(x)), sigma=None)
    return i_chart, mr_chart


def chart_xbar(groups, kind="R"):
    groups = [np.asarray(g, float) for g in groups]
    n = np.array([len(g) for g in groups])
    xbar = np.array([g.mean() for g in groups])
    xbb = np.sum(xbar * n) / n.sum()
    if kind == "R":
        if len(set(n)) != 1:
            raise ValueError("La carte X̄-R nécessite des sous-groupes de même taille (utilisez X̄-S).")
        k = int(n[0])
        if k not in D2:
            raise ValueError("Taille de sous-groupe entre 2 et 25 requise.")
        r = np.array([g.max() - g.min() for g in groups])
        rbar = r.mean()
        sig = rbar / D2[k]
        d3 = D3_[k]
        D3, D4 = max(0.0, 1 - 3 * d3 / D2[k]), 1 + 3 * d3 / D2[k]
        se = sig / np.sqrt(n)
        top = dict(y=xbar, cl=xbb, ucl=xbb + 3 * se, lcl=xbb - 3 * se, sigma=se)
        bot = dict(y=r, cl=rbar, ucl=np.full(len(r), D4 * rbar), lcl=np.full(len(r), D3 * rbar), sigma=None)
        return top, bot, sig
    s = np.array([g.std(ddof=1) for g in groups])
    c4s = np.array([c4(int(k)) for k in n])
    sig = np.mean(s / c4s) if len(set(n)) == 1 else math.sqrt(np.sum((n - 1) * s**2) / np.sum(n - 1)) / c4(int(np.sum(n - 1)) + 1)
    se = sig / np.sqrt(n)
    top = dict(y=xbar, cl=xbb, ucl=xbb + 3 * se, lcl=xbb - 3 * se, sigma=se)
    sbar_i = c4s * sig
    w = 3 * sig * np.sqrt(1 - c4s**2)
    bot = dict(y=s, cl=float(np.mean(sbar_i)), ucl=sbar_i + w, lcl=np.maximum(0, sbar_i - w), sigma=None)
    return top, bot, sig


def chart_p(defectives, sizes, kind="p"):
    d, n = np.asarray(defectives, float), np.asarray(sizes, float)
    pbar = d.sum() / n.sum()
    if kind == "np":
        if len(set(n)) != 1:
            raise ValueError("La carte np nécessite des échantillons de même taille (utilisez la carte p).")
        se = math.sqrt(n[0] * pbar * (1 - pbar))
        cl = n[0] * pbar
        return dict(y=d, cl=cl, ucl=np.full(len(d), cl + 3 * se), lcl=np.full(len(d), max(0, cl - 3 * se)), sigma=None)
    se = np.sqrt(pbar * (1 - pbar) / n)
    return dict(y=d / n, cl=pbar, ucl=pbar + 3 * se, lcl=np.maximum(0, pbar - 3 * se), sigma=se)


def chart_u(defects, units, kind="u"):
    c, n = np.asarray(defects, float), np.asarray(units, float)
    ubar = c.sum() / n.sum()
    if kind == "c":
        cbar = c.mean()
        return dict(y=c, cl=cbar, ucl=np.full(len(c), cbar + 3 * math.sqrt(cbar)),
                    lcl=np.full(len(c), max(0, cbar - 3 * math.sqrt(cbar))), sigma=None)
    se = np.sqrt(ubar / n)
    return dict(y=c / n, cl=ubar, ucl=ubar + 3 * se, lcl=np.maximum(0, ubar - 3 * se), sigma=se)


def rules(ch: dict, which=(1, 2, 3, 4)) -> dict[int, list[int]]:
    """Règles de détection (indices 0-based des points signalés).

    1 : point hors des limites à 3σ
    2 : 9 points consécutifs du même côté de la ligne centrale
    3 : 6 points consécutifs strictement croissants ou décroissants
    4 : 2 points sur 3 au-delà de 2σ, du même côté (si σ de la statistique disponible)
    """
    y = np.asarray(ch["y"], float)
    cl = ch["cl"]
    ucl, lcl = np.asarray(ch["ucl"], float), np.asarray(ch["lcl"], float)
    out = {k: [] for k in which}
    ok = ~np.isnan(y)
    if 1 in which:
        out[1] = [i for i in range(len(y)) if ok[i] and (y[i] > ucl[i] + 1e-12 or y[i] < lcl[i] - 1e-12)]
    if 2 in which:
        side = np.sign(y - cl)
        for i in range(8, len(y)):
            w = side[i - 8:i + 1]
            if ok[i - 8:i + 1].all() and (np.all(w > 0) or np.all(w < 0)):
                out[2].append(i)
    if 3 in which:
        d = np.sign(np.diff(y))
        for i in range(5, len(y)):
            w = d[i - 5:i]
            if ok[i - 5:i + 1].all() and (np.all(w > 0) or np.all(w < 0)):
                out[3].append(i)
    if 4 in which and ch.get("sigma") is not None:
        sig = np.asarray(ch["sigma"], float) * np.ones(len(y))
        hi, lo = y > cl + 2 * sig, y < cl - 2 * sig
        for i in range(2, len(y)):
            if hi[i - 2:i + 1].sum() >= 2 and hi[i] or lo[i - 2:i + 1].sum() >= 2 and lo[i]:
                out[4].append(i)
    return out
