# titre: Statistiques descriptives
# icone: :material/query_stats:
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from scipy import stats

from lib.data import table_input, numeric_columns
from lib.plots import layout, histogram
from lib.ui import header, fmt, ARDOISE, ORANGE, BLEU, VERT, GRIS

header("Statistiques descriptives", "Résumer et représenter une ou plusieurs variables, éventuellement par groupe.")

df, _ = table_input("desc", "ISAE-Supmeca-MZ-Courier Process")
if df is None:
    st.stop()
nums = numeric_columns(df)
if not nums:
    st.warning("Aucune colonne numérique.")
    st.stop()
c1, c2 = st.columns(2)
var = c1.selectbox("Variable", nums, key="desc_var")
grp_opts = ["(aucun)"] + [c for c in df.columns if c != var and df[c].nunique() <= 20]
grp = c2.selectbox("Par groupe (facultatif)", grp_opts, key="desc_grp")

sub = pd.DataFrame({"v": pd.to_numeric(df[var], errors="coerce")})
sub["g"] = df[grp].astype(str) if grp != "(aucun)" else "Tous"
sub = sub.dropna()


def describe(x):
    x = np.asarray(x, float)
    q1, med, q3 = np.percentile(x, [25, 50, 75])
    n = len(x)
    return {"n": n, "Moyenne": x.mean(), "Écart-type": x.std(ddof=1) if n > 1 else np.nan,
            "Erreur type": x.std(ddof=1) / np.sqrt(n) if n > 1 else np.nan,
            "Min": x.min(), "Q1": q1, "Médiane": med, "Q3": q3, "Max": x.max(), "Étendue": x.max() - x.min(),
            "CV (%)": x.std(ddof=1) / x.mean() * 100 if n > 1 and x.mean() != 0 else np.nan,
            "Asymétrie": stats.skew(x) if n > 2 else np.nan,
            "Aplatissement": stats.kurtosis(x) if n > 3 else np.nan}


tab = pd.DataFrame({g: describe(d["v"]) for g, d in sub.groupby("g")}).T
st.dataframe(tab.map(lambda v: fmt(v)), width="stretch")

colors = [ARDOISE, ORANGE, BLEU, VERT, GRIS]
t1, t2, t3, t4 = st.tabs(["Histogramme", "Boîtes à moustaches", "Diagramme à points", "Série chronologique"])
with t1:
    nb = st.slider("Nombre de classes", 5, 60, 20, key="desc_nb")
    fig = go.Figure()
    for i, (g, d) in enumerate(sub.groupby("g")):
        fig.add_histogram(x=d["v"], nbinsx=nb, name=g, marker_color=colors[i % 5], opacity=.75)
    fig.update_layout(barmode="overlay")
    st.plotly_chart(layout(fig, "", var, "Effectif", height=400), width="stretch")
with t2:
    fig = go.Figure()
    for i, (g, d) in enumerate(sub.groupby("g")):
        fig.add_box(y=d["v"], name=g, marker_color=colors[i % 5], boxmean=True, boxpoints="outliers")
    st.plotly_chart(layout(fig, "◆ / pointillé : moyenne · points : valeurs atypiques (> 1,5 × IQR)", "", var,
                           height=400, legend=False), width="stretch")
with t3:
    fig = go.Figure()
    for i, (g, d) in enumerate(sub.groupby("g")):
        fig.add_scatter(x=d["v"], y=[g] * len(d), mode="markers", name=g,
                        marker=dict(color=colors[i % 5], size=9, opacity=.6))
    st.plotly_chart(layout(fig, "", var, "", height=120 + 60 * sub["g"].nunique(), legend=False), width="stretch")
with t4:
    v = sub["v"].to_numpy()
    fig = go.Figure(go.Scatter(y=v, x=np.arange(1, len(v) + 1), mode="lines+markers", line=dict(color=ARDOISE)))
    fig.add_hline(y=np.median(v), line=dict(color=ORANGE, dash="dash"), annotation_text="médiane")
    st.plotly_chart(layout(fig, "Carte de suivi (run chart) dans l'ordre des lignes", "Ordre", var, legend=False),
                    width="stretch")
    # Test des suites (runs) autour de la médiane
    above = v[v != np.median(v)] > np.median(v)
    if len(above) > 10:
        runs = 1 + np.sum(above[1:] != above[:-1])
        n1, n2 = above.sum(), (~above).sum()
        mu = 2 * n1 * n2 / (n1 + n2) + 1
        var_r = 2 * n1 * n2 * (2 * n1 * n2 - n1 - n2) / ((n1 + n2) ** 2 * (n1 + n2 - 1))
        z = (runs - mu) / np.sqrt(var_r)
        p = 2 * stats.norm.sf(abs(z))
        st.caption(f"Test des suites autour de la médiane : {runs} suites observées pour {mu:.1f} attendues "
                   f"(p = {p:.4f}). Trop peu de suites → tendance ou décalage ; trop de suites → alternance.")
