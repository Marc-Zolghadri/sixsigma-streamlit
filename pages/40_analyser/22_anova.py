# titre: ANOVA à un facteur
# icone: :material/view_column:
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from scipy import stats

from lib.data import groups_input
from lib.plots import layout
from lib.ui import header, decision, fmt, fmt_p, method, alpha_input, ARDOISE, ORANGE, BLEU, VERT, GRIS

header("ANOVA à un facteur", "Comparer les moyennes de trois groupes ou plus (et leurs dispersions).")

left, right = st.columns([1, 1.6], gap="large")
with left:
    g = groups_input("anova", "ISAE-Supmeca-MZ-ANOVA-Sales", "Donnees empilees", min_groups=2, max_groups=None,
                     defaults=("Ventes (k€)", "Centre"), stacked=True)
    alpha = alpha_input("anova_alpha")
    welch = st.checkbox("Variances inégales : ANOVA de Welch", key="anova_welch")
if g is None:
    st.stop()

names = list(g)
data = [np.asarray(v, float) for v in g.values()]
k, N = len(data), sum(len(d) for d in data)
grand = np.concatenate(data).mean()
ssb = sum(len(d) * (d.mean() - grand) ** 2 for d in data)
ssw = sum(((d - d.mean()) ** 2).sum() for d in data)
dfb, dfw = k - 1, N - k
msb, msw = ssb / dfb, ssw / dfw
F = msb / msw
p = stats.f.sf(F, dfb, dfw)
if welch:
    w = np.array([len(d) / d.var(ddof=1) for d in data])
    mw = (w * np.array([d.mean() for d in data])).sum() / w.sum()
    A = (w * (np.array([d.mean() for d in data]) - mw) ** 2).sum() / (k - 1)
    tmp = ((1 - w / w.sum()) ** 2 / np.array([len(d) - 1 for d in data])).sum()
    B = 1 + 2 * (k - 2) / (k**2 - 1) * tmp
    Fw = A / B
    dfw2 = (k**2 - 1) / (3 * tmp)
    pw = stats.f.sf(Fw, k - 1, dfw2)

with right:
    tab = pd.DataFrame({
        "Source": ["Facteur (entre groupes)", "Erreur (intra-groupes)", "Total"],
        "ddl": [dfb, dfw, N - 1],
        "Somme des carrés": [fmt(ssb), fmt(ssw), fmt(ssb + ssw)],
        "Carré moyen": [fmt(msb), fmt(msw), ""],
        "F": [fmt(F, 4), "", ""],
        "p-value": [fmt_p(p), "", ""],
    })
    st.dataframe(tab, hide_index=True, width="stretch")
    if welch:
        st.caption(f"ANOVA de Welch : F = {fmt(Fw, 4)}, ddl = ({k - 1} ; {fmt(dfw2, 2)}), p = {fmt_p(pw)}")
        decision(pw, alpha, "toutes les moyennes sont égales", "au moins une moyenne diffère des autres")
    else:
        decision(p, alpha, "toutes les moyennes sont égales", "au moins une moyenne diffère des autres")
    st.caption(f"R² = SC facteur / SC totale = {fmt(ssb / (ssb + ssw) * 100, 2)} % de la variabilité expliquée par le facteur.")

    fig = go.Figure()
    for i, (nm, d) in enumerate(zip(names, data)):
        fig.add_box(y=d, name=nm, marker_color=[ARDOISE, ORANGE, BLEU, VERT, GRIS][i % 5], boxmean=True)
    layout(fig, "Répartition par groupe (◆ / pointillé = moyenne)", "", "", height=340, legend=False)
    st.plotly_chart(fig, width="stretch")

    # Intervalles de confiance des moyennes avec l'écart-type commun
    sp = np.sqrt(msw)
    t = stats.t.ppf(1 - alpha / 2, dfw)
    rows = pd.DataFrame({"Groupe": names, "n": [len(d) for d in data], "Moyenne": [d.mean() for d in data],
                         "Écart-type": [d.std(ddof=1) for d in data]})
    rows[f"IC {1 - alpha:.0%} bas"] = rows["Moyenne"] - t * sp / np.sqrt(rows["n"])
    rows[f"IC {1 - alpha:.0%} haut"] = rows["Moyenne"] + t * sp / np.sqrt(rows["n"])
    st.dataframe(rows.round(4), hide_index=True, width="stretch")

    st.subheader("Comparaisons multiples et conditions", divider="orange")
    tk = stats.tukey_hsd(*data)
    pairs = []
    for i in range(k):
        for j in range(i + 1, k):
            pairs.append({"Comparaison": f"{names[i]} − {names[j]}", "Différence": round(data[i].mean() - data[j].mean(), 4),
                          "p ajustée (Tukey)": fmt_p(tk.pvalue[i, j]),
                          "Significatif": "oui" if tk.pvalue[i, j] <= alpha else "non"})
    st.dataframe(pd.DataFrame(pairs), hide_index=True, width="stretch")
    kw = stats.kruskal(*data)
    lev = stats.levene(*data, center="median")
    bart = stats.bartlett(*data)
    st.dataframe(pd.DataFrame({
        "Test": ["Kruskal-Wallis (non paramétrique, médianes)", "Brown-Forsythe / Levene (égalité des variances)",
                 "Bartlett (égalité des variances, normalité)"],
        "Statistique": [fmt(kw.statistic, 4), fmt(lev.statistic, 4), fmt(bart.statistic, 4)],
        "p-value": [fmt_p(kw.pvalue), fmt_p(lev.pvalue), fmt_p(bart.pvalue)]}), hide_index=True, width="stretch")

method(r"""
- **H₀** : $\mu_1 = \mu_2 = \dots = \mu_k$ ; **Hₐ** : au moins une moyenne diffère.
- $F = \dfrac{CM_{facteur}}{CM_{erreur}}$ avec $(k-1,\ N-k)$ ddl.
- Si l'ANOVA est significative, la méthode de **Tukey** indique quelles paires diffèrent en contrôlant le risque global.
- Conditions : indépendance, normalité dans chaque groupe, variances comparables (sinon : ANOVA de Welch).
  Si la normalité n'est pas acceptable : **Kruskal-Wallis**.
""")
