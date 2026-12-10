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

def _base(base, n):
    """Masque des points qui servent au calcul des limites (phase 1, points exclus)."""
    if base is None:
        return np.ones(n, bool)
    b = np.asarray(base, bool)
    if b.sum() < 2:
        raise ValueError("Il faut au moins 2 points pour calculer les limites.")
    return b


def chart_imr(x, base=None):
    x = np.asarray(x, float)
    b = _base(base, len(x))
    mr = np.abs(np.diff(x))
    mr_ok = b[1:] & b[:-1]          # étendue mobile entre deux points retenus
    if mr_ok.sum() < 1:
        raise ValueError("Pas assez de points consécutifs retenus pour les étendues mobiles.")
    mrbar = mr[mr_ok].mean()
    sig = mrbar / D2[2]
    cl = x[b].mean()
    i_chart = dict(y=x, cl=cl, ucl=np.full(len(x), cl + 3 * sig), lcl=np.full(len(x), cl - 3 * sig), sigma=np.full(len(x), sig))
    mr_chart = dict(y=np.r_[np.nan, mr], cl=mrbar, ucl=np.full(len(x), 3.267 * mrbar), lcl=np.zeros(len(x)), sigma=None)
    return i_chart, mr_chart


def chart_xbar(groups, kind="R", base=None):
    """Cartes X̄-R ou X̄-S. Les tailles de sous-groupes peuvent varier : limites propres à chaque sous-groupe.

    X̄-R à tailles variables : σ̂ = moyenne des R_i / d₂(n_i) ; LC(R)_i = d₂(n_i) σ̂ ; LCS(R)_i = D₄(n_i) d₂(n_i) σ̂.
    Avec des tailles constantes, on retrouve exactement σ̂ = R̄ / d₂ et LCS(R) = D₄ R̄.
    """
    groups = [np.asarray(g, float) for g in groups]
    groups = [g[~np.isnan(g)] for g in groups]
    n = np.array([len(g) for g in groups])
    if n.min() < 2:
        raise ValueError("Chaque sous-groupe doit contenir au moins 2 valeurs.")
    b = _base(base, len(groups))
    xbar = np.array([g.mean() for g in groups])
    xbb = np.sum(xbar[b] * n[b]) / n[b].sum()
    if kind == "R":
        if n.max() > 25:
            raise ValueError("Taille de sous-groupe entre 2 et 25 requise (au-delà, utilisez X̄-S).")
        r = np.array([g.max() - g.min() for g in groups])
        d2 = np.array([D2[int(k)] for k in n])
        d3 = np.array([D3_[int(k)] for k in n])
        sig = float(np.mean(r[b] / d2[b]))
        se = sig / np.sqrt(n)
        top = dict(y=xbar, cl=xbb, ucl=xbb + 3 * se, lcl=xbb - 3 * se, sigma=se)
        clr = d2 * sig
        bot = dict(y=r, cl=clr if len(set(n)) > 1 else float(clr[0]), ucl=clr + 3 * d3 * sig,
                   lcl=np.maximum(0, clr - 3 * d3 * sig), sigma=None)
        return top, bot, sig
    s = np.array([g.std(ddof=1) for g in groups])
    c4s = np.array([c4(int(k)) for k in n])
    nb, sb = n[b], s[b]
    sig = (np.mean(sb / c4s[b]) if len(set(nb)) == 1
           else math.sqrt(np.sum((nb - 1) * sb**2) / np.sum(nb - 1)) / c4(int(np.sum(nb - 1)) + 1))
    se = sig / np.sqrt(n)
    top = dict(y=xbar, cl=xbb, ucl=xbb + 3 * se, lcl=xbb - 3 * se, sigma=se)
    sbar_i = c4s * sig
    w = 3 * sig * np.sqrt(1 - c4s**2)
    bot = dict(y=s, cl=sbar_i if len(set(n)) > 1 else float(sbar_i[0]), ucl=sbar_i + w,
               lcl=np.maximum(0, sbar_i - w), sigma=None)
    return top, bot, sig


def chart_p(defectives, sizes, kind="p", base=None, nbar=False):
    """Carte p (limites variables, ou constantes avec n̄ si nbar=True) ou np."""
    d, n = np.asarray(defectives, float), np.asarray(sizes, float)
    b = _base(base, len(d))
    pbar = d[b].sum() / n[b].sum()
    if kind == "np":
        if len(set(n)) != 1:
            raise ValueError("La carte np nécessite des échantillons de même taille (utilisez la carte p).")
        se = math.sqrt(n[0] * pbar * (1 - pbar))
        cl = n[0] * pbar
        return dict(y=d, cl=cl, ucl=np.full(len(d), cl + 3 * se), lcl=np.full(len(d), max(0, cl - 3 * se)), sigma=None)
    nn = np.full(len(n), n[b].mean()) if nbar else n
    se = np.sqrt(pbar * (1 - pbar) / nn)
    return dict(y=d / n, cl=pbar, ucl=pbar + 3 * se, lcl=np.maximum(0, pbar - 3 * se), sigma=se)


def chart_u(defects, units, kind="u", base=None, nbar=False):
    c, n = np.asarray(defects, float), np.asarray(units, float)
    b = _base(base, len(c))
    if kind == "c":
        cbar = c[b].mean()
        return dict(y=c, cl=cbar, ucl=np.full(len(c), cbar + 3 * math.sqrt(cbar)),
                    lcl=np.full(len(c), max(0, cbar - 3 * math.sqrt(cbar))), sigma=None)
    ubar = c[b].sum() / n[b].sum()
    nn = np.full(len(n), n[b].mean()) if nbar else n
    se = np.sqrt(ubar / nn)
    return dict(y=c / n, cl=ubar, ucl=ubar + 3 * se, lcl=np.maximum(0, ubar - 3 * se), sigma=se)


def rules(ch: dict, which=(1, 2, 3, 4), run: int = 9, trend: int = 6) -> dict[int, list[int]]:
    """Règles de détection (indices 0-based des points signalés).

    1 : point hors des limites à 3σ
    2 : `run` points consécutifs du même côté de la ligne centrale (9 selon Nelson ; 8 dans le cours MSPR)
    3 : `trend` points consécutifs strictement croissants ou décroissants (6 selon Nelson ; 8 dans le cours MSPR)
    4 : 2 points sur 3 au-delà de 2σ, du même côté (si σ de la statistique disponible)
    5 : 4 points sur 5 au-delà de 1σ, du même côté (si σ de la statistique disponible)
    """
    y = np.asarray(ch["y"], float)
    clv = np.asarray(ch["cl"], float) * np.ones(len(y))
    ucl, lcl = np.asarray(ch["ucl"], float), np.asarray(ch["lcl"], float)
    out = {k: [] for k in which}
    ok = ~np.isnan(y)
    if 1 in which:
        out[1] = [i for i in range(len(y)) if ok[i] and (y[i] > ucl[i] + 1e-12 or y[i] < lcl[i] - 1e-12)]
    if 2 in which:
        side = np.sign(y - clv)
        k = run - 1
        for i in range(k, len(y)):
            w = side[i - k:i + 1]
            if ok[i - k:i + 1].all() and (np.all(w > 0) or np.all(w < 0)):
                out[2].append(i)
    if 3 in which:
        d = np.sign(np.diff(y))
        k = trend - 1
        for i in range(k, len(y)):
            w = d[i - k:i]
            if ok[i - k:i + 1].all() and (np.all(w > 0) or np.all(w < 0)):
                out[3].append(i)
    if ch.get("sigma") is not None:
        sig = np.asarray(ch["sigma"], float) * np.ones(len(y))
        for r, (m, k, z) in {4: (2, 3, 2), 5: (4, 5, 1)}.items():
            if r not in which:
                continue
            hi, lo = y > clv + z * sig, y < clv - z * sig
            for i in range(k - 1, len(y)):
                if hi[i - k + 1:i + 1].sum() >= m and hi[i] or lo[i - k + 1:i + 1].sum() >= m and lo[i]:
                    out[r].append(i)
    return out
