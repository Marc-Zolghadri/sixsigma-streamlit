# titre: Diagramme de Pareto
# icone: :material/bar_chart:
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from lib.data import table_input, numeric_columns
from lib.plots import layout
from lib.ui import header, box, method, ARDOISE, ORANGE, GRIS

header("Diagramme de Pareto", "Identifier les quelques causes qui expliquent l'essentiel des problèmes (règle des 80/20).")

left, right = st.columns([1, 1.7], gap="large")
with left:
    df, _ = table_input("par", "Pareto-Postage.XLS", "Reason code data for postage delays")
    if df is None:
        st.stop()
    fmt_ = st.radio("Format", ["Données brutes (une ligne par défaut)", "Données résumées (catégorie + effectif)"],
                    key="par_fmt")
    cols = list(df.columns)
    if fmt_.startswith("Données brutes"):
        dflt = "Reason for postage delay" if "Reason for postage delay" in cols else cols[0]
        cat = st.selectbox("Colonne des catégories", cols, index=cols.index(dflt), key="par_cat")
        by_opts = ["(aucune)"] + [c for c in cols if c != cat]
        by = st.selectbox("Stratifier par (facultatif)", by_opts,
                          index=by_opts.index("Location") if "Location" in by_opts else 0, key="par_by")
        sub = df[[cat] + ([by] if by != "(aucune)" else [])].dropna()
        sub[cat] = sub[cat].astype(str).str.strip()
        counts = sub[cat].value_counts()
    else:
        cat = st.selectbox("Colonne des catégories", cols, key="par_cat2")
        nums = numeric_columns(df, 1)
        val = st.selectbox("Colonne des effectifs", nums, key="par_val")
        sub = df[[cat, val]].dropna()
        counts = sub.groupby(sub[cat].astype(str).str.strip())[val].sum().sort_values(ascending=False)
        by = "(aucune)"
    threshold = st.slider("Seuil « peu nombreux mais vitaux »", 50, 95, 80, 5, format="%d %%", key="par_th")
    other = st.number_input("Regrouper en « Autres » les catégories sous (% du total)", 0.0, 20.0, 0.0, 0.5,
                            key="par_other")

total = counts.sum()
if other > 0:
    small = counts[counts / total * 100 < other]
    if len(small) > 1:
        counts = pd.concat([counts.drop(small.index), pd.Series({"Autres": small.sum()})])
order = counts.drop("Autres", errors="ignore").sort_values(ascending=False)
if "Autres" in counts:
    order = pd.concat([order, counts[["Autres"]]])
cum = order.cumsum() / total * 100
vital = list(order.index[: int(np.searchsorted(cum.values, threshold) + 1)])

with right:
    fig = go.Figure()
    fig.add_bar(x=order.index, y=order.values, name="Effectif",
                marker_color=[ORANGE if c in vital else GRIS for c in order.index],
                text=order.values, textposition="outside")
    fig.add_scatter(x=order.index, y=cum.values, yaxis="y2", mode="lines+markers", name="% cumulé",
                    line=dict(color=ARDOISE, width=2.5))
    fig.add_hline(y=threshold, yref="y2", line=dict(color=ARDOISE, dash="dot"), annotation_text=f"{threshold} %")
    fig.update_layout(yaxis2=dict(overlaying="y", side="right", range=[0, 105], ticksuffix=" %", showgrid=False))
    layout(fig, "Diagramme de Pareto", cat, "Effectif", height=430)
    st.plotly_chart(fig, width="stretch")
    box(f"<b>{len(vital)} catégorie(s) sur {len(order)}</b> représentent {cum.iloc[len(vital) - 1]:.1f} % des cas : "
        f"<b>{', '.join(vital)}</b>. C'est là qu'il faut concentrer les efforts.")
    tab = pd.DataFrame({"Catégorie": order.index, "Effectif": order.values,
                        "%": (order.values / total * 100).round(1), "% cumulé": cum.values.round(1)})
    st.dataframe(tab, hide_index=True, width="stretch")

    if by != "(aucune)":
        st.subheader(f"Pareto stratifié par « {by} »", divider="orange")
        sub[by] = sub[by].astype(str).str.strip()
        strata = sorted(sub[by].unique())
        cols_ = st.columns(min(len(strata), 3))
        for i, s_ in enumerate(strata[:6]):
            cc = sub[sub[by] == s_][cat].value_counts()
            f = go.Figure(go.Bar(x=cc.index, y=cc.values, marker_color=ARDOISE))
            f.add_scatter(x=cc.index, y=cc.cumsum() / cc.sum() * 100, yaxis="y2", mode="lines+markers",
                          line=dict(color=ORANGE))
            f.update_layout(yaxis2=dict(overlaying="y", side="right", range=[0, 105], ticksuffix=" %", showgrid=False))
            layout(f, f"{by} = {s_}", "", "Effectif", height=300, legend=False)
            cols_[i % len(cols_)].plotly_chart(f, width="stretch")

method("""
Les catégories sont classées par effectif décroissant ; la courbe donne le pourcentage cumulé.
La catégorie « Autres » est toujours placée à droite. La **stratification** (par lieu, équipe, produit…) permet de vérifier
si les causes prioritaires sont les mêmes partout.
""")
