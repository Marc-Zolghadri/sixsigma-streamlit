"""Plans d'expériences : plans fractionnaires 2^(k−p), tables de Taguchi, plans pour surfaces de réponse.

Fonctions pures (sans interface), dans les conventions de lib/doe.py :
facteurs codés −1 / +1, centre en 0, ordre standard de Yates (le 1er facteur alterne le plus vite).
"""
from __future__ import annotations

import itertools

import numpy as np
import pandas as pd
from scipy import stats

from lib import doe

LETTERS = doe.LETTERS          # « ABCDEFGHJK » : la lettre I est réservée à l'identité

# ───────────────────────────── Plans fractionnaires ─────────────────────────────

# Générateurs proposés par défaut : ils donnent la résolution maximale possible pour (k, p)
DEFAULT_GENS = {
    (3, 1): ["AB"], (4, 1): ["ABC"], (5, 1): ["ABCD"], (5, 2): ["AB", "AC"],
    (6, 1): ["ABCDE"], (6, 2): ["ABC", "BCD"], (6, 3): ["AB", "AC", "BC"],
    (7, 1): ["ABCDEF"], (7, 2): ["ABCD", "ABDE"], (7, 3): ["ABC", "BCD", "ACD"], (7, 4): ["AB", "AC", "BC", "ABC"],
    (8, 2): ["ABCD", "ABEF"], (8, 3): ["ABC", "ABD", "BCDE"], (8, 4): ["BCD", "ACD", "ABC", "ABD"],
    (9, 3): ["ABCD", "ACEF", "CDEF"], (9, 4): ["BCDE", "ACDE", "ABDE", "ABCE"], (9, 5): ["ABC", "BCD", "ACD", "ABD", "ABCD"],
    (10, 4): ["ABCF", "BCDE", "ACDF", "ABCE"], (10, 5): ["ABCD", "ABCE", "ABDE", "ACDE", "BCDE"],
    (10, 6): ["ABC", "BCD", "ACD", "ABD", "ABCD", "AB"],
}
ROMAN = {1: "I", 2: "II", 3: "III", 4: "IV", 5: "V", 6: "VI", 7: "VII", 8: "VIII", 9: "IX", 10: "X"}


def popcount(m: int) -> int:
    return bin(m).count("1")


def mask_name(m: int, k: int, names: list[str] | None = None, sep: str = "") -> str:
    names = names or list(LETTERS[:k])
    s = sep.join(names[j] for j in range(k) if m >> j & 1)
    return s or "I"


def mask_term(m: int, k: int) -> tuple[int, ...]:
    return tuple(j for j in range(k) if m >> j & 1)


def parse_word(word: str, n_base: int) -> int:
    """« ABC » → masque binaire sur les facteurs de base. Lève ValueError si le mot est invalide."""
    w = "".join(ch for ch in str(word).upper() if ch.isalpha())
    m = 0
    for ch in w:
        j = LETTERS.find(ch)
        if j < 0 or j >= n_base:
            raise ValueError(f"« {ch} » n'est pas un facteur de base (facteurs de base : "
                             f"{', '.join(LETTERS[:n_base])}).")
        if m >> j & 1:
            raise ValueError(f"La lettre {ch} apparaît deux fois dans « {w} ».")
        m |= 1 << j
    if popcount(m) < 2:
        raise ValueError(f"Le générateur « {w or '∅'} » doit contenir au moins deux facteurs de base.")
    return m


def fractional_structure(k: int, p: int, words: list[str]) -> dict:
    """Relation de définition, résolution et sous-groupe des mots (masques binaires)."""
    nb = k - p
    masks = [parse_word(w, nb) for w in words]
    gen_words = [m | 1 << (nb + i) for i, m in enumerate(masks)]
    sub = [0]
    for g in gen_words:
        sub += [s ^ g for s in sub]
    defining = sorted((s for s in sub if s), key=lambda s: (popcount(s), s))
    return dict(k=k, p=p, nb=nb, masks=masks, gen_words=gen_words, sub=sub, defining=defining,
                resolution=min(popcount(s) for s in defining))


def fractional_factorial(k: int, p: int, words: list[str], reps: int = 1, center: int = 0,
                         randomize: bool = True, seed: int = 1) -> tuple[pd.DataFrame, dict]:
    """Plan 2^(k−p) : plan complet des k−p facteurs de base + colonnes générées. Même format que doe.full_factorial."""
    info = fractional_structure(k, p, words)
    base = np.array(list(itertools.product([-1, 1], repeat=info["nb"])))[:, ::-1]
    gen = [np.prod(base[:, list(mask_term(m, info["nb"]))], axis=1) for m in info["masks"]]
    X = np.column_stack([base] + gen) if gen else base
    rows, std = [], 0
    for r in range(reps):
        for row in X:
            std += 1
            rows.append([std, 0, 1, *row])
    for _ in range(center):
        std += 1
        rows.append([std, 1, 1, *([0] * k)])
    d = pd.DataFrame(rows, columns=["Ordre std", "Point central", "Bloc"] + [f"x{i + 1}" for i in range(k)])
    order = np.random.default_rng(seed).permutation(len(d)) if randomize else np.arange(len(d))
    d.insert(1, "Ordre essai", 0)
    d.loc[order, "Ordre essai"] = np.arange(1, len(d) + 1)
    return d, info


def alias_chains(info: dict, max_lead: int = 2, max_show: int = 3) -> list[dict]:
    """Chaînes d'alias dont le terme de tête est d'ordre ≤ max_lead (effets principaux, interactions d'ordre 2)."""
    k, sub = info["k"], info["sub"]
    seen, out = set(), []
    for m in sorted(range(1, 1 << k), key=lambda x: (popcount(x), x)):
        if m in seen:
            continue
        members = sorted({m ^ s for s in sub} - {0}, key=lambda x: (popcount(x), x))
        seen.update(members)
        if popcount(members[0]) > max_lead:
            continue
        hidden = [x for x in members if popcount(x) > max_show]
        if len(hidden) <= 2:      # peu de termes d'ordre élevé : on les affiche tous
            hidden = []
        out.append(dict(lead=members[0], members=members,
                        shown=[x for x in members if x not in hidden], hidden=len(hidden)))
    return out


def chain_label(ch: dict, k: int, sep: str = "", plus: str = " + ") -> str:
    s = plus.join(mask_name(x, k, sep=sep) for x in ch["shown"])
    return s + (plus + "…" if ch["hidden"] else "")


# ───────────────────────────── Tables de Taguchi ─────────────────────────────

def _taguchi2(n: int) -> np.ndarray:
    """L4 (n = 2), L8 (n = 3), L16 (n = 4) dans l'ordre standard des colonnes de Taguchi (niveaux 1 / 2)."""
    N = 2 ** n
    out = np.zeros((N, N - 1), int)
    for r in range(N):
        bits = [(r >> (n - 1 - t)) & 1 for t in range(n)]
        for j in range(1, N):
            x = 0
            for t in range(n):
                if j >> t & 1:
                    x ^= bits[t]
            out[r, j - 1] = 1 + x
    return out


TAGUCHI = {
    "L4 (2³)": dict(levels=2, array=_taguchi2(2), default=[1, 2, 3]),
    "L8 (2⁷)": dict(levels=2, array=_taguchi2(3), default=[1, 2, 4, 7, 3, 5, 6]),
    "L16 (2¹⁵)": dict(levels=2, array=_taguchi2(4), default=[1, 2, 4, 8, 15, 3, 5, 6, 7, 9, 10, 11, 12, 13, 14]),
    "L9 (3⁴)": dict(levels=3, array=np.array([[1, 1, 1, 1], [1, 2, 2, 2], [1, 3, 3, 3], [2, 1, 2, 3], [2, 2, 3, 1],
                                                [2, 3, 1, 2], [3, 1, 3, 2], [3, 2, 1, 3], [3, 3, 2, 1]]),
                    default=[1, 2, 3, 4]),
}


def taguchi_interaction_column(a: int, b: int) -> int:
    """Tables à 2 niveaux : l'interaction des colonnes a et b se lit dans la colonne a ⊕ b (OU exclusif)."""
    return a ^ b


def level_anova(table: pd.DataFrame, factor_cols: list[str], y: str, pooled: list[str] | None = None) -> dict:
    """ANOVA d'un plan orthogonal à facteurs discrets (une ligne par facteur, ddl = niveaux − 1).

    Les facteurs de `pooled` sont regroupés dans l'erreur (« pooling » de Taguchi)."""
    pooled = set(pooled or [])
    yv = table[y].to_numpy(float)
    n, m = len(yv), yv.mean()
    sst = float(((yv - m) ** 2).sum())
    rows, ss_used, df_used = [], 0.0, 0
    for c in factor_cols:
        g = table.groupby(c)[y]
        ss = float((g.count() * (g.mean() - m) ** 2).sum())
        df = g.ngroups - 1
        rows.append(dict(Source=c, ddl=df, SC=ss, pooled=c in pooled))
        if c not in pooled:
            ss_used += ss
            df_used += df
    df_e = n - 1 - df_used
    ss_e = sst - ss_used
    if abs(ss_e) < 1e-9 * max(sst, 1e-300):     # erreurs d'arrondi d'un plan saturé
        ss_e = 0.0
    an = pd.DataFrame([r for r in rows if not r["pooled"]]).drop(columns="pooled") if rows else pd.DataFrame()
    if len(an):
        an["CM"] = an["SC"] / an["ddl"]
        an["Contribution %"] = 100 * an["SC"] / sst if sst > 0 else np.nan
        if df_e > 0 and ss_e > 1e-12 * max(sst, 1):
            an["F"] = an["CM"] / (ss_e / df_e)
            an["p-value"] = stats.f.sf(an["F"], an["ddl"], df_e)
    extra = [dict(Source="Erreur" + (" (dont facteurs regroupés)" if pooled else ""), ddl=df_e, SC=ss_e,
                  CM=ss_e / df_e if df_e > 0 else np.nan,
                  **{"Contribution %": 100 * ss_e / sst if sst > 0 and df_e > 0 else np.nan}),
             dict(Source="Total", ddl=n - 1, SC=sst)]
    return dict(anova=pd.concat([an, pd.DataFrame(extra)], ignore_index=True), df_e=df_e, ss_e=ss_e, sst=sst, mean=m)


# ───────────────────────────── Surfaces de réponse ─────────────────────────────

def _finish(rows: list, types: list, k: int, center: int, randomize: bool, seed: int) -> pd.DataFrame:
    for _ in range(center):
        rows.append([0.0] * k)
        types.append("Centre")
    d = pd.DataFrame(rows, columns=[f"x{i + 1}" for i in range(k)])
    d.insert(0, "Ordre std", np.arange(1, len(d) + 1))
    d.insert(1, "Ordre essai", 0)
    d.insert(2, "Type", types)
    d.insert(3, "Point central", (d["Type"] == "Centre").astype(int))
    d.insert(4, "Bloc", 1)
    order = np.random.default_rng(seed).permutation(len(d)) if randomize else np.arange(len(d))
    d.loc[order, "Ordre essai"] = np.arange(1, len(d) + 1)
    return d


def ccd_alpha(k: int, kind: str) -> float:
    """α du plan composite centré : « rotatable » (isovariance par rotation) ou « face » (faces centrées)."""
    return (2 ** k) ** 0.25 if kind == "rotatable" else 1.0


def central_composite(k: int, alpha: float, center: int = 4, randomize: bool = True, seed: int = 1) -> pd.DataFrame:
    base = np.array(list(itertools.product([-1, 1], repeat=k)))[:, ::-1].astype(float)
    rows, types = [list(r) for r in base], ["Factoriel"] * len(base)
    for j in range(k):
        for s in (-1, 1):
            r = [0.0] * k
            r[j] = s * alpha
            rows.append(r)
            types.append("Axial")
    return _finish(rows, types, k, center, randomize, seed)


def box_behnken(k: int, center: int = 3, randomize: bool = True, seed: int = 1) -> pd.DataFrame:
    rows, types = [], []
    for i, j in itertools.combinations(range(k), 2):
        for a, b in itertools.product([-1, 1], repeat=2):
            r = [0.0] * k
            r[i], r[j] = a, b
            rows.append(r)
            types.append("Arête")
    return _finish(rows, types, k, center, randomize, seed)


def rsm_terms(k: int, kind: str = "quad") -> list[tuple[int, ...]]:
    """Termes du modèle : (i,) linéaire, (i, j) interaction, (i, i) carré."""
    t = [(i,) for i in range(k)]
    if kind in ("inter", "quad"):
        t += list(itertools.combinations(range(k), 2))
    if kind == "quad":
        t += [(i, i) for i in range(k)]
    return t


def rsm_label(t: tuple[int, ...], names: list[str]) -> str:
    if len(t) == 2 and t[0] == t[1]:
        return f"{names[t[0]]}²"
    return doe.term_name(t, names)


def stationary_point(fit: doe.Fit, k: int) -> dict | None:
    """Point stationnaire x_s = −½ B⁻¹ b du modèle quadratique (unités codées) et valeurs propres de B."""
    b = np.zeros(k)
    B = np.zeros((k, k))
    has_sq = np.zeros(k, bool)
    for c, t in zip(fit.coef[1:], fit.terms):
        if len(t) == 1:
            b[t[0]] = c
        elif t[0] == t[1]:
            B[t[0], t[0]] = c
            has_sq[t[0]] = True
        else:
            B[t[0], t[1]] = B[t[1], t[0]] = c / 2
    if not has_sq.all():
        return None
    try:
        xs = -0.5 * np.linalg.solve(B, b)
    except np.linalg.LinAlgError:
        return None
    eig = np.linalg.eigvalsh(B)
    nature = "maximum" if (eig < 0).all() else "minimum" if (eig > 0).all() else "col (point selle)"
    return dict(x=xs, y=float(doe.predict(fit, xs[None, :])[0]), eig=eig, nature=nature)


def real_equation(fit: doe.Fit, factors: list[doe.Factor]) -> dict[tuple[int, ...], float]:
    """Coefficients en unités réelles d'un modèle polynomial de degré ≤ 2 (termes (i,), (i, j), (i, i)).

    x_codé = (u − c)/h, puis développement de chaque produit. Clés : (), (i,), (i, j) avec i ≤ j."""
    out: dict[tuple[int, ...], float] = {(): float(fit.coef[0])}

    def add(key, v):
        key = tuple(sorted(key))
        out[key] = out.get(key, 0.0) + v

    for c, t in zip(fit.coef[1:], fit.terms):
        # chaque facteur codé = (1/h)·u − c/h : produit de polynômes du 1er degré
        poly = {(): 1.0}
        for i in t:
            f = factors[i]
            a, b0 = 1 / f.half, -f.center / f.half
            new = {}
            for key, v in poly.items():
                new[key + (i,)] = new.get(key + (i,), 0.0) + v * a
                new[key] = new.get(key, 0.0) + v * b0
            poly = new
        for key, v in poly.items():
            add(key, c * v)
    return out


def equation_text(coefs: dict, names: list[str], yname: str = "Y", digits: int = 5) -> str:
    s = f"{yname} = {coefs.get((), 0):.{digits}g}"
    for key, v in sorted(coefs.items(), key=lambda kv: (len(kv[0]), kv[0])):
        if key == () or abs(v) < 1e-14:
            continue
        lab = f"{names[key[0]]}²" if len(key) == 2 and key[0] == key[1] else "·".join(names[i] for i in key)
        s += f" {'+' if v >= 0 else '−'} {abs(v):.{digits}g}·{lab}"
    return s
