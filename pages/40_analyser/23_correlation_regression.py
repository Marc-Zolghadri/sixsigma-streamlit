# titre: Corrélation et régression
# icone: :material/scatter_plot:
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from scipy import stats

from lib.data import table_input, numeric_columns
from lib.plots import layout, _rgba
from lib.ui import header, box, fmt, fmt_p, method, alpha_input, ARDOISE, ORANGE

header("Corrélation et régression linéaire simple",
       "Mesurer la force d'une relation linéaire entre deux variables et modéliser Y = b₀ + b₁·X.")

left, right = st.columns([1, 1.6], gap="large")
with left:
    df, _ = table_input("reg", "ISAE-Supmeca-MZ-Correlation")
    if df is None:
        st.stop()
    cols = numeric_columns(df)
    if len(cols) < 2:
        st.warning("Il faut au moins deux colonnes numériques.")
        st.stop()
    y_col = st.selectbox("Variable expliquée Y", cols, index=0, key="reg_y")
    x_col = st.selectbox("Variable explicative X", [c for c in cols if c != y_col], key="reg_x")
    alpha = alpha_input("reg_alpha")
    x0 = st.number_input("Prédire Y pour X =", value=float(pd.to_numeric(df[x_col], errors="coerce").median()),
                         format="%.6g", key="reg_x0")

d = pd.DataFrame({"x": pd.to_numeric(df[x_col], errors="coerce"), "y": pd.to_numeric(df[y_col], errors="coerce")}).dropna()
n = len(d)
if n < 3:
    st.warning("Il faut au moins 3 couples (X, Y) complets.")
    st.stop()
x, y = d["x"].to_numpy(), d["y"].to_numpy()
r, p_r = stats.pearsonr(x, y)
rho, p_s = stats.spearmanr(x, y)
lr = stats.linregress(x, y)
yhat = lr.intercept + lr.slope * x
res = y - yhat
s = np.sqrt((res**2).sum() / (n - 2))
sxx = ((x - x.mean()) ** 2).sum()
t = stats.t.ppf(1 - alpha / 2, n - 2)
r2 = lr.rvalue**2

with right:
    c = st.columns(4)
    c[0].metric("Corrélation r", fmt(r, 4))
    c[1].metric("p-value (r = 0)", fmt_p(p_r))
    c[2].metric("R²", f"{r2:.1%}")
    c[3].metric("n", n)
    box(f"Équation : <b>{y_col} = {fmt(lr.intercept)} {'+' if lr.slope >= 0 else '−'} {fmt(abs(lr.slope))} × {x_col}</b><br>"
        + (f"Relation linéaire significative (p ≤ {alpha}) ; " if p_r <= alpha else f"Pas de relation linéaire significative (p > {alpha}) ; ")
        + f"le modèle explique {r2:.1%} de la variabilité de Y.")

    xs = np.linspace(x.min(), x.max(), 100)
    se_fit = s * np.sqrt(1 / n + (xs - x.mean()) ** 2 / sxx)
    se_pred = s * np.sqrt(1 + 1 / n + (xs - x.mean()) ** 2 / sxx)
    fit = lr.intercept + lr.slope * xs
    fig = go.Figure()
    fig.add_scatter(x=np.r_[xs, xs[::-1]], y=np.r_[fit + t * se_pred, (fit - t * se_pred)[::-1]], fill="toself",
                    fillcolor=_rgba(ARDOISE, .08), line=dict(width=0), name=f"Intervalle de prédiction {1 - alpha:.0%}")
    fig.add_scatter(x=np.r_[xs, xs[::-1]], y=np.r_[fit + t * se_fit, (fit - t * se_fit)[::-1]], fill="toself",
                    fillcolor=_rgba(ORANGE, .25), line=dict(width=0), name=f"IC de la droite {1 - alpha:.0%}")
    fig.add_scatter(x=x, y=y, mode="markers", marker=dict(color=ARDOISE, size=8), name="Observations")
    fig.add_scatter(x=xs, y=fit, mode="lines", line=dict(color=ORANGE, width=3), name="Droite de régression")
    layout(fig, "", x_col, y_col, height=420)
    st.plotly_chart(fig, width="stretch")

    se_b1 = lr.stderr
    se_b0 = lr.intercept_stderr
    coef = pd.DataFrame({
        "Terme": ["Constante b₀", f"Pente b₁ ({x_col})"],
        "Estimation": [fmt(lr.intercept), fmt(lr.slope)],
        "Erreur type": [fmt(se_b0), fmt(se_b1)],
        "t": [fmt(lr.intercept / se_b0, 4), fmt(lr.slope / se_b1, 4)],
        "p-value": [fmt_p(2 * stats.t.sf(abs(lr.intercept / se_b0), n - 2)), fmt_p(lr.pvalue)],
        f"IC {1 - alpha:.0%}": [f"[{fmt(lr.intercept - t * se_b0)} ; {fmt(lr.intercept + t * se_b0)}]",
                                f"[{fmt(lr.slope - t * se_b1)} ; {fmt(lr.slope + t * se_b1)}]"],
    })
    st.dataframe(coef, hide_index=True, width="stretch")
    y0 = lr.intercept + lr.slope * x0
    sp0 = s * np.sqrt(1 + 1 / n + (x0 - x.mean()) ** 2 / sxx)
    st.caption(f"Prédiction pour X = {fmt(x0)} : Ŷ = {fmt(y0)} ; intervalle de prédiction {1 - alpha:.0%} : "
               f"[{fmt(y0 - t * sp0)} ; {fmt(y0 + t * sp0)}]. Écart-type résiduel s = {fmt(s)}. "
               f"Corrélation de Spearman (rangs) : ρ = {fmt(rho, 4)}, p = {fmt_p(p_s)}.")
    if x0 < x.min() or x0 > x.max():
        box("Attention : X est en dehors du domaine observé (extrapolation). La prédiction est peu fiable.")

    with st.expander("Analyse des résidus", icon=":material/troubleshoot:"):
        c1, c2 = st.columns(2)
        f1 = go.Figure(go.Scatter(x=yhat, y=res, mode="markers", marker=dict(color=ARDOISE)))
        f1.add_hline(y=0, line=dict(color=ORANGE, dash="dash"))
        c1.plotly_chart(layout(f1, "Résidus vs valeurs ajustées", "Ŷ", "Résidu", height=300, legend=False), width="stretch")
        (osm, osr), (sl, ic, _) = stats.probplot(res)
        f2 = go.Figure(go.Scatter(x=osm, y=osr, mode="markers", marker=dict(color=ARDOISE)))
        f2.add_scatter(x=[osm.min(), osm.max()], y=[ic + sl * osm.min(), ic + sl * osm.max()], line=dict(color=ORANGE))
        c2.plotly_chart(layout(f2, "Q-Q des résidus", "Quantiles N(0,1)", "Résidus", height=300, legend=False), width="stretch")
        st.caption("Les résidus doivent être répartis au hasard autour de 0 (pas de courbure, pas d'entonnoir) "
                   "et approximativement normaux.")

method(r"""
- **Coefficient de Pearson** $r \in [-1 ; 1]$ : force et sens de la relation **linéaire**. Test de H₀ : ρ = 0 avec
  $t = r\sqrt{(n-2)/(1-r^2)}$ à $n-2$ ddl.
- **Régression** par les moindres carrés : $b_1 = \dfrac{\sum (x_i-\bar x)(y_i-\bar y)}{\sum (x_i-\bar x)^2}$, $b_0 = \bar y - b_1\bar x$.
- **R²** : part de la variabilité de Y expliquée par X (en simple, $R^2 = r^2$).
- **Corrélation ≠ causalité** : une relation statistique ne prouve pas un effet de cause à effet.
""")
