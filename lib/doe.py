"""Plans d'expériences : construction et analyse des plans factoriels complets à 2 niveaux.

Fonctions pures (sans interface) + gestion du plan courant dans st.session_state.
Conventions : facteurs codés en -1 / +1, points centraux en 0.
"""
from __future__ import annotations

from dataclasses import dataclass, field
import itertools
import math

import numpy as np
import pandas as pd
from scipy import stats

LETTERS = "ABCDEFGHJK"


# ───────────────────────────── Facteurs ─────────────────────────────

QUANTI, QUALI = "Quantitatif", "Qualitatif"


def _lev(v) -> str:
    """Forme normalisée d'une modalité : « 1 », 1 et 1.0 désignent la même modalité."""
    try:
        return f"{float(v):g}"
    except (TypeError, ValueError):
        return str(v).strip()


@dataclass
class Factor:
    name: str
    low: str | float = -1
    high: str | float = 1
    unit: str = ""
    nature: str = "auto"        # QUANTI, QUALI ou "auto" (déduit des niveaux)

    @property
    def numeric(self) -> bool:
        if self.nature == QUALI:
            return False
        try:
            float(self.low), float(self.high)
            return True
        except (TypeError, ValueError):
            return False

    @property
    def kind(self) -> str:
        return QUANTI if self.numeric else QUALI

    @property
    def center(self) -> float:
        return (float(self.low) + float(self.high)) / 2

    @property
    def half(self) -> float:
        return (float(self.high) - float(self.low)) / 2

    def to_real(self, coded):
        coded = np.asarray(coded, float)
        if self.numeric:
            return self.center + self.half * coded
        return np.where(coded < 0, str(self.low), np.where(coded > 0, str(self.high), "centre"))

    def to_coded(self, real):
        s = pd.Series(real)
        if self.numeric:
            return ((pd.to_numeric(s, errors="coerce") - self.center) / self.half).to_numpy(float)
        lv = s.map(_lev)
        return np.where(lv == _lev(self.low), -1.0, np.where(lv == _lev(self.high), 1.0, 0.0))

    def label(self) -> str:
        return f"{self.name} ({self.unit})" if self.unit else self.name


# ───────────────────────────── Construction ─────────────────────────────

def full_factorial(k: int, reps: int = 1, center: int = 0, randomize: bool = True, seed: int = 1,
                   blocks_by_rep: bool = False, quali: list[int] | None = None) -> pd.DataFrame:
    """Plan 2^k en ordre standard (Yates : le 1er facteur alterne le plus vite).

    `quali` : indices des facteurs qualitatifs. Les points centraux sont alors placés au centre des facteurs
    quantitatifs, pour chaque combinaison des modalités des facteurs qualitatifs (comme Minitab) :
    `center` points par combinaison.
    """
    quali = sorted(set(quali or []))
    if center and len(quali) == k:
        raise ValueError("Points centraux impossibles : tous les facteurs sont qualitatifs.")
    base = np.array(list(itertools.product([-1, 1], repeat=k)))[:, ::-1]
    rows = []
    std = 0
    for r in range(reps):
        for row in base:
            std += 1
            rows.append([std, 0, r + 1 if blocks_by_rep else 1, *row])
    combos = list(itertools.product([-1, 1], repeat=len(quali))) if quali else [()]
    for combo in combos:
        for c in range(center):
            std += 1
            pt = [0] * k
            for j, v in zip(quali[::-1], combo):
                pt[j] = v
            rows.append([std, 1, 1, *pt])
    cols = ["Ordre std", "Point central", "Bloc"] + [f"x{i + 1}" for i in range(k)]
    d = pd.DataFrame(rows, columns=cols)
    order = np.random.default_rng(seed).permutation(len(d)) if randomize else np.arange(len(d))
    d.insert(1, "Ordre essai", 0)
    d.loc[order, "Ordre essai"] = np.arange(1, len(d) + 1)
    return d


def sign_table(k: int, names: list[str] | None = None) -> pd.DataFrame:
    """Matrice des effets (signes) : I, effets principaux et toutes les interactions."""
    base = np.array(list(itertools.product([-1, 1], repeat=k)))[:, ::-1]
    names = names or [LETTERS[i] for i in range(k)]
    out = {"I": np.ones(len(base), int)}
    for t in all_terms(k):
        out["×".join(names[i] for i in t)] = np.prod(base[:, list(t)], axis=1)
    return pd.DataFrame(out, index=np.arange(1, len(base) + 1))


def all_terms(k: int, max_order: int | None = None) -> list[tuple[int, ...]]:
    max_order = max_order or k
    return [c for r in range(1, max_order + 1) for c in itertools.combinations(range(k), r)]


def term_name(t: tuple[int, ...], names: list[str]) -> str:
    return "×".join(names[i] for i in t)


# ───────────────────────────── Analyse ─────────────────────────────

@dataclass
class Fit:
    terms: list[tuple[int, ...]]
    names: list[str]
    coef: np.ndarray            # constante + termes
    effects: np.ndarray         # 2 × coefficient (termes seulement)
    se: np.ndarray | None       # erreurs types des coefficients
    t: np.ndarray | None
    p: np.ndarray | None
    df_resid: int
    rss: float
    tss: float
    y: np.ndarray
    yhat: np.ndarray
    X: np.ndarray
    curvature: float | None = None        # coefficient du terme de courbure (points centraux)
    anova: pd.DataFrame = field(default_factory=pd.DataFrame)
    r2: float = float("nan")
    r2_adj: float = float("nan")
    r2_pred: float = float("nan")
    s: float = float("nan")
    lenth: dict | None = None
    lof: dict | None = None

    @property
    def term_labels(self) -> list[str]:
        return [term_name(t, self.names) for t in self.terms]


def model_matrix(Xc: np.ndarray, terms, curv: np.ndarray | None = None) -> np.ndarray:
    cols = [np.ones(len(Xc))] + [np.prod(Xc[:, list(t)], axis=1) for t in terms]
    if curv is not None:
        cols.append(curv)
    return np.column_stack(cols)


def _rss(M, y):
    beta, *_ = np.linalg.lstsq(M, y, rcond=None)
    r = y - M @ beta
    return float(r @ r), beta


def lenth(effects: np.ndarray, alpha: float = 0.05) -> dict:
    a = np.abs(effects)
    s0 = 1.5 * np.median(a)
    trimmed = a[a < 2.5 * s0]
    pse = 1.5 * np.median(trimmed) if len(trimmed) else s0
    d = len(effects) / 3
    me = stats.t.ppf(1 - alpha / 2, d) * pse
    gamma = (1 + (1 - alpha) ** (1 / len(effects))) / 2
    sme = stats.t.ppf(gamma, d) * pse
    tl = effects / pse if pse > 0 else np.full(len(effects), np.inf)
    p = 2 * stats.t.sf(np.abs(tl), d)
    return dict(pse=pse, me=me, sme=sme, t=tl, p=p, df=d)


def fit_factorial(Xc: np.ndarray, y: np.ndarray, terms, names, center_mask: np.ndarray | None = None,
                  with_curvature: bool = True, alpha: float = 0.05) -> Fit:
    """Ajuste le modèle y = b0 + Σ b_t·x_t (+ courbure) par moindres carrés."""
    Xc = np.asarray(Xc, float)
    y = np.asarray(y, float)
    n = len(y)
    curv = None
    if center_mask is not None and with_curvature and center_mask.any() and (~center_mask).any():
        curv = center_mask.astype(float)
    M = model_matrix(Xc, terms, curv)
    rank = np.linalg.matrix_rank(M)
    rss, beta = _rss(M, y)
    p_par = M.shape[1]
    df_resid = n - rank
    yhat = M @ beta
    tss = float(((y - y.mean()) ** 2).sum())
    coef = beta[: 1 + len(terms)]
    effects = 2 * coef[1:]
    fit = Fit(terms=list(terms), names=names, coef=coef, effects=effects, se=None, t=None, p=None,
              df_resid=df_resid, rss=rss, tss=tss, y=y, yhat=yhat, X=M,
              curvature=float(beta[-1]) if curv is not None else None)
    fit.r2 = 1 - rss / tss if tss > 0 else float("nan")
    if df_resid > 0:
        mse = rss / df_resid
        fit.s = math.sqrt(mse)
        cov = mse * np.linalg.pinv(M.T @ M)
        se_all = np.sqrt(np.diag(cov))
        fit.se = se_all[: 1 + len(terms)]
        fit.t = coef / fit.se
        fit.p = 2 * stats.t.sf(np.abs(fit.t), df_resid)
        fit.r2_adj = 1 - (rss / df_resid) / (tss / (n - 1)) if tss > 0 else float("nan")
        H = M @ np.linalg.pinv(M.T @ M) @ M.T
        h = np.clip(np.diag(H), 0, 1 - 1e-12)
        press = float((((y - yhat) / (1 - h)) ** 2).sum())
        fit.r2_pred = 1 - press / tss if tss > 0 else float("nan")
    else:
        fit.lenth = lenth(effects, alpha)

    # ANOVA (sommes de carrés de type III par différence de modèles)
    rows = []
    groups = {}
    for i, t in enumerate(terms):
        groups.setdefault(f"Ordre {len(t)}", []).append(i + 1)
    model_ss = 0.0
    for i, t in enumerate(terms):
        keep = [j for j in range(p_par) if j != i + 1]
        r0, _ = _rss(M[:, keep], y)
        ss = r0 - rss
        model_ss += ss
        rows.append(dict(Source=term_name(t, names), ddl=1, SC=ss))
    if curv is not None:
        r0, _ = _rss(M[:, :-1], y)
        rows.append(dict(Source="Courbure (points centraux)", ddl=1, SC=r0 - rss))
    reg_ss = tss - rss
    an = pd.DataFrame(rows)
    if len(an):
        an["CM"] = an["SC"] / an["ddl"]
    if df_resid > 0:
        mse = rss / df_resid
        if len(an):
            an["F"] = an["CM"] / mse
            an["p-value"] = stats.f.sf(an["F"], 1, df_resid)
        # Manque d'ajustement / erreur pure
        key = pd.Series([tuple(r) for r in np.round(Xc, 6)])
        grp = pd.Series(y).groupby(key)
        pe_ss = float(((pd.Series(y) - grp.transform("mean")) ** 2).sum())
        pe_df = int(n - grp.ngroups)
        lof_df = df_resid - pe_df
        extra = [dict(Source="Modèle", ddl=rank - 1, SC=reg_ss, CM=reg_ss / max(rank - 1, 1))]
        extra.append(dict(Source="Erreur résiduelle", ddl=df_resid, SC=rss, CM=mse))
        if pe_df > 0 and lof_df > 0:
            lof_ss = rss - pe_ss
            fl = (lof_ss / lof_df) / (pe_ss / pe_df) if pe_ss > 0 else float("inf")
            fit.lof = dict(F=fl, p=float(stats.f.sf(fl, lof_df, pe_df)), df=(lof_df, pe_df))
            extra.append(dict(Source="  Manque d'ajustement", ddl=lof_df, SC=lof_ss, CM=lof_ss / lof_df,
                              F=fl, **{"p-value": fit.lof["p"]}))
            extra.append(dict(Source="  Erreur pure", ddl=pe_df, SC=pe_ss, CM=pe_ss / pe_df))
        extra.append(dict(Source="Total", ddl=n - 1, SC=tss))
        fm = (reg_ss / max(rank - 1, 1)) / mse if mse > 0 else float("inf")
        extra[0]["F"] = fm
        extra[0]["p-value"] = float(stats.f.sf(fm, rank - 1, df_resid))
        an = pd.concat([pd.DataFrame(extra[:1]), an, pd.DataFrame(extra[1:])], ignore_index=True)
    else:
        an = pd.concat([pd.DataFrame([dict(Source="Modèle", ddl=rank - 1, SC=reg_ss)]), an,
                        pd.DataFrame([dict(Source="Total", ddl=n - 1, SC=tss)])], ignore_index=True)
    fit.anova = an
    return fit


def predict(fit: Fit, Xc: np.ndarray, center: bool = False) -> np.ndarray:
    Xc = np.atleast_2d(np.asarray(Xc, float))
    M = model_matrix(Xc, fit.terms)
    yp = M @ fit.coef
    if center and fit.curvature is not None:
        yp = yp + fit.curvature
    return yp


def predict_ci(fit: Fit, xc: np.ndarray, alpha: float = 0.05):
    """Prévision ponctuelle + IC de la moyenne et intervalle de prévision (si ddl > 0)."""
    m = model_matrix(np.atleast_2d(xc), fit.terms)[0]
    if fit.curvature is not None:
        m = np.r_[m, 0.0]
    y = float(m[: len(fit.coef)] @ fit.coef)
    if fit.df_resid <= 0:
        return y, None, None
    mse = fit.rss / fit.df_resid
    v = float(m @ np.linalg.pinv(fit.X.T @ fit.X) @ m)
    t = stats.t.ppf(1 - alpha / 2, fit.df_resid)
    return y, (y - t * math.sqrt(mse * v), y + t * math.sqrt(mse * v)), \
        (y - t * math.sqrt(mse * (1 + v)), y + t * math.sqrt(mse * (1 + v)))


def uncoded_equation(fit: Fit, factors: list[Factor]) -> dict[tuple[int, ...], float]:
    """Coefficients du modèle en unités réelles (facteurs numériques uniquement).

    x_codé = (x − c)/h ; chaque terme Π (x_i − c_i)/h_i est développé.
    Renvoie {(): constante, (i,): coef de x_i, (i, j): coef de x_i·x_j, ...}.
    """
    def ch(i):  # facteur qualitatif : reste codé (centre 0, demi-étendue 1)
        f = factors[i]
        return (f.center, f.half) if f.numeric else (0.0, 1.0)

    out: dict[tuple[int, ...], float] = {(): float(fit.coef[0])}
    for b, t in zip(fit.coef[1:], fit.terms):
        for r in range(len(t) + 1):
            for sub in itertools.combinations(t, r):
                rest = [i for i in t if i not in sub]
                c = b
                for i in sub:
                    c *= 1 / ch(i)[1]
                for i in rest:
                    c *= -ch(i)[0] / ch(i)[1]
                out[sub] = out.get(sub, 0.0) + c
    return out


def equation_text(coefs: dict, labels: list[str], yname: str = "Y", digits: int = 5) -> str:
    def f(v):
        return f"{abs(v):.{digits}g}"
    s = f"{yname} = {coefs.get((), 0):.{digits}g}"
    for k, v in coefs.items():
        if k == () or abs(v) < 1e-14:
            continue
        s += f" {'+' if v >= 0 else '−'} {f(v)}·" + "·".join(labels[i] for i in k)
    return s


def optimize(fit: Fit, k: int, goal: str = "max", target: float | None = None, fixed: dict | None = None,
             n_max: int = 200_000, discrete: list[int] | None = None):
    """Recherche sur grille dans le domaine codé [-1, 1]^k (facteurs qualitatifs : niveaux ±1 seulement)."""
    fixed = fixed or {}
    discrete = set(discrete or [])
    free = [i for i in range(k) if i not in fixed]
    cont = [i for i in free if i not in discrete]
    per = max(3, int((n_max / 2 ** len([i for i in free if i in discrete])) ** (1 / max(len(cont), 1))))
    per = min(per, 41)
    axes = [np.linspace(-1, 1, per) if i not in discrete else np.array([-1.0, 1.0]) for i in free]
    grids = np.meshgrid(*axes, indexing="ij") if free else []
    pts = np.zeros((grids[0].size if free else 1, k))
    for j, i in enumerate(free):
        pts[:, i] = grids[j].ravel()
    for i, v in fixed.items():
        pts[:, i] = v
    yp = predict(fit, pts)
    if goal == "max":
        j = int(np.argmax(yp))
    elif goal == "min":
        j = int(np.argmin(yp))
    else:
        j = int(np.argmin(np.abs(yp - target)))
    return pts[j], float(yp[j])


# ───────────────────────────── Plan courant (session) ─────────────────────────────

STATE_KEY = "doe_plan"


def plan_to_table(design: pd.DataFrame, factors: list[Factor], responses: list[str]) -> pd.DataFrame:
    """Plan en unités réelles + colonnes de réponses, prêt à saisir / exporter."""
    t = design[["Ordre std", "Ordre essai", "Point central", "Bloc"]].copy()
    for i, f in enumerate(factors):
        t[f.label()] = f.to_real(design[f"x{i + 1}"])
    for r in responses:
        t[r] = np.nan
    return t


def table_to_coded(table: pd.DataFrame, factors: list[Factor]) -> np.ndarray:
    return np.column_stack([f.to_coded(table[f.label()]) for f in factors])


def infer_factors(table: pd.DataFrame, cols: list[str], quali_cols: list[str] | None = None) -> list[Factor]:
    """Déduit bas/haut de chaque colonne facteur (min / max des valeurs, ou 2 modalités).

    Une colonne est qualitative si ses valeurs ne sont pas numériques, ou si elle figure dans `quali_cols`
    (ex. machine 1 / machine 2).
    """
    quali_cols = set(quali_cols or [])
    out = []
    for c in cols:
        s = table[c].dropna()
        num = pd.to_numeric(s, errors="coerce")
        if num.notna().all() and c not in quali_cols:
            out.append(Factor(c, float(num.min()), float(num.max()), nature=QUANTI))
        else:
            lev = sorted(s.map(_lev).unique())
            lev = [v for v in lev if v.lower() not in ("centre", "center")]
            out.append(Factor(c, lev[0], lev[-1] if len(lev) > 1 else lev[0], nature=QUALI))
    return out
