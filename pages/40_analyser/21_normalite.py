# titre: Test de normalité
# icone: :material/insights:
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from scipy import stats

from lib.data import series_input
from lib.plots import histogram, add_curve, layout
from lib.ui import header, box, fmt, fmt_p, method, alpha_input, ARDOISE, ORANGE

header("Test de normalité", "Vérifier si des données peuvent être considérées comme issues d'une loi normale.")

left, right = st.columns([1, 1.6], gap="large")
with left:
    x = series_input("norm", "Données", "ISAE-Supmeca-MZ-Capability-Queue Times")
    alpha = alpha_input("norm_alpha")
if x is None or len(x) < 3:
    st.info("Au moins 3 valeurs sont nécessaires.")
    st.stop()
x = np.asarray(x, dtype=float)
n, m, s = len(x), x.mean(), x.std(ddof=1)

sw = stats.shapiro(x)
ad = stats.anderson(x, dist="norm")
# p-value approchée d'Anderson-Darling (D'Agostino & Stephens, A² ajusté)
A2 = ad.statistic * (1 + 0.75 / n + 2.25 / n**2)
if A2 >= 0.6:
    p_ad = np.exp(1.2937 - 5.709 * A2 + 0.0186 * A2**2)
elif A2 >= 0.34:
    p_ad = np.exp(0.9177 - 4.279 * A2 - 1.38 * A2**2)
elif A2 >= 0.2:
    p_ad = 1 - np.exp(-8.318 + 42.796 * A2 - 59.938 * A2**2)
else:
    p_ad = 1 - np.exp(-13.436 + 101.14 * A2 - 223.73 * A2**2)
p_ad = float(np.clip(p_ad, 0, 1))

with right:
    tbl = pd.DataFrame({"Test": ["Shapiro-Wilk", "Anderson-Darling"],
                        "Statistique": [fmt(sw.statistic, 4), fmt(ad.statistic, 4)],
                        "p-value": [fmt_p(sw.pvalue), fmt_p(p_ad)]})
    st.dataframe(tbl, hide_index=True, width="stretch")
    pmin = min(sw.pvalue, p_ad)
    if pmin <= alpha:
        box(f"Au moins un test donne p ≤ {alpha} : <b>la normalité est rejetée</b>. "
            "Envisagez un test non paramétrique, une transformation (log…) ou une autre loi (capabilité non normale).")
    else:
        box(f"Les deux tests donnent p > {alpha} : <b>pas de raison de rejeter la normalité</b>.", "ok")
    c1, c2 = st.columns(2)
    with c1:
        fig = histogram(x, density=True, title="Histogramme et loi normale ajustée", xtitle=getattr(x, "name", ""))
        xs = np.linspace(x.min() - s, x.max() + s, 300)
        add_curve(fig, xs, stats.norm(m, s).pdf(xs), "N(x̄, s)")
        fig.update_layout(height=340)
        st.plotly_chart(fig, width="stretch")
    with c2:
        (osm, osr), (slope, inter, _) = stats.probplot(x, dist="norm")
        fig = go.Figure()
        fig.add_scatter(x=osm, y=osr, mode="markers", marker=dict(color=ARDOISE, size=7), name="Données")
        fig.add_scatter(x=[osm.min(), osm.max()], y=[inter + slope * osm.min(), inter + slope * osm.max()],
                        mode="lines", line=dict(color=ORANGE, width=2), name="Droite normale")
        layout(fig, "Diagramme quantile-quantile (Q-Q)", "Quantiles théoriques N(0,1)", "Valeurs observées",
               height=340, legend=False)
        st.plotly_chart(fig, width="stretch")
    with st.expander("Droite de Henry (méthode du cours)", icon=":material/show_chart:"):
        xsrt = np.sort(x)
        i = np.arange(1, n + 1)
        Fi = (i - 0.375) / (n + 0.25)
        zi = stats.norm.ppf(Fi)
        rH = np.corrcoef(xsrt, zi)[0, 1]
        hc1, hc2 = st.columns([1, 1.4])
        with hc1:
            st.dataframe(pd.DataFrame({"i": i, "xᵢ (trié)": xsrt, "Fᵢ": np.round(Fi, 4), "zᵢ": np.round(zi, 4)}),
                         hide_index=True, height=300, width="stretch")
        with hc2:
            fig = go.Figure()
            fig.add_scatter(x=xsrt, y=zi, mode="markers", marker=dict(color=ARDOISE, size=7), name="(xᵢ, zᵢ)")
            xl = np.array([xsrt.min(), xsrt.max()])
            fig.add_scatter(x=xl, y=(xl - m) / s, mode="lines", line=dict(color=ORANGE, width=2), name="z = (x − x̄)/s")
            layout(fig, f"Droite de Henry — r = {rH:.4f}", "Valeur xᵢ", "zᵢ = Φ⁻¹(Fᵢ)", height=300, legend=False)
            st.plotly_chart(fig, width="stretch")
        st.caption("Fᵢ = (i − 0,375)/(n + 0,25) ; zᵢ est le quantile de la loi normale centrée réduite tel que Φ(zᵢ) = Fᵢ. "
                   "Si les points sont alignés, la normalité est plausible ; la droite coupe z = 0 en x̄ et a pour pente 1/s. "
                   "Voir aussi la page « Khi-deux d'ajustement ».")
    c = st.columns(4)
    c[0].metric("n", n)
    c[1].metric("Moyenne", fmt(m))
    c[2].metric("Asymétrie", fmt(stats.skew(x), 3))
    c[3].metric("Aplatissement (excès)", fmt(stats.kurtosis(x), 3))

method("""
- **H₀ : les données suivent une loi normale.** Une petite p-value conduit à rejeter la normalité.
- **Shapiro-Wilk** : le plus puissant pour les petits et moyens échantillons.
- **Anderson-Darling** : sensible aux écarts dans les queues de distribution (utilisé par Minitab/JMP).
- **Diagramme Q-Q** : si les points s'alignent sur la droite, les données sont compatibles avec la normalité.
- Avec de très grands échantillons, des écarts minimes deviennent significatifs : regardez aussi les graphiques.
""")
