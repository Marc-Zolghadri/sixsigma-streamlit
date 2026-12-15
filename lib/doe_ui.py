"""Éléments d'interface communs à la section Plans d'expériences."""
import itertools

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from scipy import stats

from lib import doe
from lib.data import table_input, numeric_columns
from lib.plots import layout, _rgba
from lib.ui import ARDOISE, ORANGE, BLEU, VERT, GRIS, ROUGE

SECTION = "pages/65_plans_experiences/"
PAGE_BUILD = SECTION + "10_factoriel_construire.py"
PAGE_ANALYSE = SECTION + "11_factoriel_analyser.py"
PAGE_GRAPHS = SECTION + "12_factoriel_graphiques.py"

# Modèle du laminage de l'acier (jeu « ISAE-Supmeca-MZ-DOE-Rolling »), en unités codées
ROLL_T = doe.Factor("Température", 800, 900, "°C", nature=doe.QUANTI)
ROLL_P = doe.Factor("Pression", 1500, 1750, "kN", nature=doe.QUANTI)


def rolling_model(t_coded, p_coded):
    return 22.60 - 0.78 * t_coded - 0.64 * p_coded - 0.24 * t_coded * p_coded


def example_plan(reps: int = 1, center: int = 0, noise: float = 0.15, seed: int = 1) -> dict:
    """Plan 2³ du laminage (ISAE-Supmeca-MZ-DOE-Steel) rempli avec le simulateur."""
    factors = [ROLL_T, ROLL_P, doe.Factor("Lubrifiant", "A", "B", nature=doe.QUALI)]
    d = doe.full_factorial(3, reps=reps, center=center, randomize=True, seed=seed, quali=[2])
    t = doe.plan_to_table(d, factors, ["Épaisseur"])
    rng = np.random.default_rng(seed + 100)
    t["Épaisseur"] = np.round(rolling_model(d["x1"], d["x2"]) + rng.normal(0, noise, len(d)), 3)
    return dict(factors=factors, responses=["Épaisseur"], table=t, name="Laminage de l'acier (exemple)")


# ───────────────────────────── Source des données ─────────────────────────────

SRC_PLAN, SRC_EX, SRC_FILE = "Plan construit (étape 1)", "Exemple : laminage de l'acier", "Fichier ou jeu du cours"


def plan_source(key: str):
    """Choix du plan à analyser. Renvoie dict(table, factors, response, Xc, center, name) ou None."""
    opts = ([SRC_PLAN] if doe.STATE_KEY in st.session_state else []) + [SRC_EX, SRC_FILE]
    src = st.radio("Plan à analyser", opts, key=f"{key}_src")
    if src == SRC_PLAN:
        plan = st.session_state[doe.STATE_KEY]
        table, factors = plan["table"], plan["factors"]
        resp = st.selectbox("Réponse", plan["responses"], key=f"{key}_resp") if len(plan["responses"]) > 1 \
            else plan["responses"][0]
        name = plan.get("name", "Plan construit")
    elif src == SRC_EX:
        c1, c2 = st.columns(2)
        reps = c1.number_input("Répétitions", 1, 4, 1, key=f"{key}_exreps")
        noise = c2.number_input("Bruit de mesure σ", 0.0, 2.0, 0.15, 0.05, key=f"{key}_exnoise")
        plan = example_plan(int(reps), 0, float(noise))
        table, factors, resp, name = plan["table"], plan["factors"], "Épaisseur", plan["name"]
    else:
        df, fname = table_input(f"{key}_tbl", "ISAE-Supmeca-MZ-DOE-Steel")
        if df is None:
            return None
        cols = list(df.columns)
        guess = [c for c in cols if c.lower() not in ("stdorder", "runorder", "centerpt", "blocks", "ordre std",
                                                       "ordre essai", "point central", "bloc", "results",
                                                       "résultat")]
        fcols = st.multiselect("Colonnes des facteurs", cols, default=guess[:-1] if len(guess) > 1 else guess,
                               key=f"{key}_fcols")
        rcands = [c for c in numeric_columns(df, 2) if c not in fcols]
        if not fcols or not rcands:
            st.info("Choisissez au moins un facteur et une colonne de réponse numérique.")
            return None
        resp = st.selectbox("Colonne de la réponse", rcands, index=len(rcands) - 1, key=f"{key}_rcol")
        table = df[fcols + [resp]].copy()
        table[resp] = pd.to_numeric(table[resp], errors="coerce")
        auto_q = [c for c in fcols if pd.to_numeric(table[c], errors="coerce").isna().any()]
        qcols = st.multiselect("Facteurs qualitatifs", fcols, default=auto_q, key=f"{key}_qcols",
                               help="Ajoutez ici un facteur codé par des nombres mais sans ordre (machine 1 / 2, "
                                    "fournisseur 1 / 2…) : il n'aura ni point central ni valeur intermédiaire.")
        factors = doe.infer_factors(table, fcols, qcols)
        name = fname
    table = table.copy()
    y = pd.to_numeric(table[resp], errors="coerce")
    ok = y.notna()
    if ok.sum() < len(table):
        st.warning(f"{(~ok).sum()} essai(s) sans réponse sont ignorés.")
    table = table[ok].reset_index(drop=True)
    Xc = doe.table_to_coded(table, factors)
    num_idx = [i for i, f in enumerate(factors) if f.numeric]
    # point central : tous les facteurs quantitatifs au centre (les qualitatifs restent à une modalité)
    center = (np.all(np.isclose(Xc[:, num_idx], 0), axis=1) if num_idx else np.zeros(len(Xc), bool))
    for i, f in enumerate(factors):
        if not f.numeric and np.isclose(Xc[:, i], 0).any():
            st.error(f"Le facteur qualitatif « {f.name} » a plus de deux modalités : un plan 2ᵏ n'en admet que deux "
                     f"({f.low} et {f.high}).")
            return None
    bad = ~np.all(np.isin(np.round(Xc, 6), [-1, 0, 1]), axis=1)
    if bad.any():
        st.warning("Certains niveaux ne sont ni bas, ni haut, ni centre : ils sont traités en unités codées continues.")
    if len(table) < len(factors) + 2:
        st.error("Trop peu d'essais pour estimer le modèle.")
        return None
    return dict(table=table, factors=factors, response=resp, Xc=Xc, center=center,
                y=table[resp].to_numpy(float), name=name)


# ───────────────────────────── Graphiques ─────────────────────────────

def pareto_effects(fit: doe.Fit, alpha: float, labels: list[str] | None = None):
    if fit.df_resid > 0:
        z = np.abs(fit.t[1:])
        crit = stats.t.ppf(1 - alpha / 2, fit.df_resid)
        ttl = f"Pareto des effets standardisés (|t|) — seuil t = {crit:.2f} (α = {alpha}, ddl = {fit.df_resid})"
    else:
        z = np.abs(fit.lenth["t"])
        crit = stats.t.ppf(1 - alpha / 2, fit.lenth["df"])
        ttl = f"Pareto des effets standardisés (méthode de Lenth) — seuil = {crit:.2f}"
    lab = labels or fit.term_labels
    o = np.argsort(z)
    fig = go.Figure(go.Bar(x=z[o], y=[lab[i] for i in o], orientation="h",
                           marker_color=[ORANGE if z[i] > crit else GRIS for i in o],
                           hovertemplate="%{y} : %{x:.3f}<extra></extra>"))
    fig.add_vline(x=crit, line=dict(color=ARDOISE, dash="dash"), annotation_text=f"{crit:.2f}")
    return layout(fig, ttl, "|effet standardisé|", "", height=140 + 26 * len(lab), legend=False), crit


def normal_effects(fit: doe.Fit, alpha: float, half: bool = False, labels: list[str] | None = None):
    e = fit.effects
    lab = labels or fit.term_labels
    if fit.df_resid > 0:
        sig = fit.p[1:] <= alpha
    else:
        sig = fit.lenth["p"] <= alpha
    v = np.abs(e) if half else e
    o = np.argsort(v)
    n = len(v)
    pr = (np.arange(1, n + 1) - 0.5) / n
    q = stats.halfnorm.ppf(pr) if half else stats.norm.ppf(pr)
    fig = go.Figure()
    fig.add_scatter(x=v[o], y=q, mode="markers+text", text=[lab[i] if sig[i] else "" for i in o],
                    textposition="middle right", marker=dict(size=10, color=[ORANGE if sig[i] else ARDOISE for i in o]),
                    hovertext=[lab[i] for i in o], hovertemplate="%{hovertext} : %{x:.4g}<extra></extra>")
    # Droite de référence passant par les petits effets (PSE de Lenth)
    pse = doe.lenth(e, alpha)["pse"]
    if pse > 0:
        qm = float(np.max(np.abs(q)))
        xs = np.array([0 if half else -qm * pse, qm * pse])
        fig.add_scatter(x=xs, y=xs / pse, mode="lines", line=dict(color=BLEU, dash="dash"), hoverinfo="skip")
    return layout(fig, ("Demi-normal" if half else "Diagramme normal") + " des effets (en orange : significatifs)",
                  "|Effet|" if half else "Effet", "Quantile", height=380, legend=False)


def main_effects(fit: doe.Fit, Xc, y, factors, center):
    k = len(factors)
    cols = st.columns(min(k, 4))
    lo_all, hi_all = float(np.min(y)), float(np.max(y))
    pad = 0.08 * (hi_all - lo_all or 1)
    for i, f in enumerate(factors):
        m_lo = y[(Xc[:, i] == -1) & ~center].mean()
        m_hi = y[(Xc[:, i] == 1) & ~center].mean()
        xl = [str(f.low), str(f.high)]
        fig = go.Figure(go.Scatter(x=xl, y=[m_lo, m_hi], mode="lines+markers", line=dict(color=ARDOISE, width=3),
                                   marker=dict(size=11, color=ORANGE)))
        fig.add_hline(y=y[~center].mean(), line=dict(color=GRIS, dash="dot"))
        if center.any():
            fig.add_scatter(x=[xl[0], xl[1]], y=[y[center].mean()] * 2, mode="lines", line=dict(color=VERT, dash="dash"),
                            hoverinfo="skip")
        layout(fig, f.label(), "", "Moyenne de la réponse", height=270, legend=False)
        fig.update_yaxes(range=[lo_all - pad, hi_all + pad])
        cols[i % len(cols)].plotly_chart(fig, width="stretch")
    if center.any():
        st.caption("Ligne verte : moyenne des points centraux. Si elle s'écarte nettement des droites, la réponse est courbe.")


def interaction_plots(Xc, y, factors, center):
    k = len(factors)
    pairs = list(itertools.combinations(range(k), 2))
    cols = st.columns(min(len(pairs), 3))
    for j, (a, b) in enumerate(pairs):
        fig = go.Figure()
        for lvl, col, lab in ((-1, BLEU, factors[b].low), (1, ORANGE, factors[b].high)):
            m = [y[(Xc[:, a] == -1) & (Xc[:, b] == lvl)].mean(), y[(Xc[:, a] == 1) & (Xc[:, b] == lvl)].mean()]
            fig.add_scatter(x=[str(factors[a].low), str(factors[a].high)], y=m, mode="lines+markers",
                            name=f"{factors[b].name} = {lab}", line=dict(color=col, width=3), marker=dict(size=9))
        cols[j % len(cols)].plotly_chart(layout(fig, f"{factors[a].name} × {factors[b].name}", factors[a].name,
                                                "Réponse", height=290), width="stretch")
    st.caption("Des droites non parallèles signalent une interaction : l'effet d'un facteur dépend du niveau de l'autre.")


def cube_plot(fit: doe.Fit, factors, idx, fixed_coded):
    """Cube des réponses prédites pour 3 facteurs (les autres fixés)."""
    k = len(factors)
    pts = []
    for c in itertools.product([-1, 1], repeat=3):
        x = np.array(fixed_coded, float)
        for i, v in zip(idx, c):
            x[i] = v
        pts.append((c, float(doe.predict(fit, x[None, :])[0])))
    fig = go.Figure()
    edges = [(a, b) for a in range(8) for b in range(a + 1, 8)
             if sum(u != v for u, v in zip(pts[a][0], pts[b][0])) == 1]
    for a, b in edges:
        fig.add_scatter3d(x=[pts[a][0][0], pts[b][0][0]], y=[pts[a][0][1], pts[b][0][1]],
                          z=[pts[a][0][2], pts[b][0][2]], mode="lines", line=dict(color=GRIS, width=4),
                          hoverinfo="skip", showlegend=False)
    vals = np.array([p[1] for p in pts])
    fig.add_scatter3d(x=[p[0][0] for p in pts], y=[p[0][1] for p in pts], z=[p[0][2] for p in pts],
                      mode="markers+text", text=[f"{v:.4g}" for v in vals], textposition="top center",
                      marker=dict(size=9, color=vals, colorscale=[[0, "#E8E8EC"], [1, ORANGE]], line=dict(color=ARDOISE)),
                      showlegend=False, hovertemplate="%{text}<extra></extra>")
    ax = lambda i: dict(title=factors[i].name, tickvals=[-1, 1], ticktext=[str(factors[i].low), str(factors[i].high)])
    fig.update_layout(scene=dict(xaxis=ax(idx[0]), yaxis=ax(idx[1]), zaxis=ax(idx[2])), height=480,
                      margin=dict(l=0, r=0, t=30, b=0), title="Cube des réponses prédites")
    return fig


def surface_grid(fit, k, i, j, fixed_coded, n=41):
    g = np.linspace(-1, 1, n)
    A, B = np.meshgrid(g, g)
    X = np.tile(np.asarray(fixed_coded, float), (n * n, 1))
    X[:, i] = A.ravel()
    X[:, j] = B.ravel()
    return g, doe.predict(fit, X).reshape(n, n)


def residual_plots(fit: doe.Fit, run_order=None):
    res = fit.y - fit.yhat
    c1, c2, c3 = st.columns(3)
    f1 = go.Figure(go.Scatter(x=fit.yhat, y=res, mode="markers", marker=dict(color=ARDOISE, size=8)))
    f1.add_hline(y=0, line=dict(color=ORANGE, dash="dash"))
    c1.plotly_chart(layout(f1, "Résidus vs valeurs ajustées", "Ŷ", "Résidu", height=280, legend=False), width="stretch")
    if np.ptp(res) > 0:
        (osm, osr), (sl, ic, _) = stats.probplot(res)
        f2 = go.Figure(go.Scatter(x=osm, y=osr, mode="markers", marker=dict(color=ARDOISE, size=8)))
        f2.add_scatter(x=[osm.min(), osm.max()], y=[ic + sl * osm.min(), ic + sl * osm.max()], line=dict(color=ORANGE))
        c2.plotly_chart(layout(f2, "Droite de Henry des résidus", "Quantiles N(0,1)", "Résidu", height=280, legend=False),
                        width="stretch")
    if run_order is not None:
        o = np.argsort(run_order)
        f3 = go.Figure(go.Scatter(x=np.asarray(run_order)[o], y=res[o], mode="lines+markers",
                                  line=dict(color=ARDOISE), marker=dict(size=7)))
        f3.add_hline(y=0, line=dict(color=ORANGE, dash="dash"))
        c3.plotly_chart(layout(f3, "Résidus dans l'ordre des essais", "Ordre essai", "Résidu", height=280, legend=False),
                        width="stretch")
