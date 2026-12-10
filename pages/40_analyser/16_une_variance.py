# titre: IC et test · une variance
# icone: :material/swap_vert:
import numpy as np
import plotly.graph_objects as go
import streamlit as st
from scipy import stats

from lib.data import series_input
from lib.plots import layout
from lib.ui import header, box, fmt, fmt_p, method, conf_input, decision, ARDOISE, ORANGE, VERT

header("Intervalle de confiance et test pour une variance",
       "Estimer l'écart-type d'une population normale, ou le comparer à une valeur cible (loi du khi-deux).")

left, right = st.columns([1, 1.6], gap="large")
with left:
    mode = st.radio("Entrée", ["Données", "Résumé (n et s)"], horizontal=True, key="v1_entree")
    if mode == "Données":
        x = series_input("v1", "Données", "MSPR TD4 - Inference", "Turbidite (ppm)")
        if x is None or len(x) < 2:
            st.info("Au moins 2 valeurs sont nécessaires.")
            st.stop()
        x = np.asarray(x, float)
        n, s = len(x), float(x.std(ddof=1))
    else:
        x = None
        n = st.number_input("Taille de l'échantillon n", 2, 100000, 10, key="v1_n")
        s = st.number_input("Écart-type de l'échantillon s", 0.0, value=1.0, format="%.6g", key="v1_s")
    conf = conf_input("v1_conf", 0.95)
    st.caption("Pour le test, α = 1 − niveau de confiance.")
    st.divider()
    do_test = st.checkbox("Tester une valeur cible σ₀", value=False, key="v1_test")
    if do_test:
        s0 = st.number_input("σ₀ (écart-type sous H₀)", 0.0, value=max(s, 1e-6), format="%.6g", key="v1_s0")
        alt = st.radio("Hypothèse alternative H₁", ["σ ≠ σ₀", "σ > σ₀", "σ < σ₀"], horizontal=True, key="v1_alt")

nu = n - 1
a = 1 - conf
chi_hi, chi_lo = stats.chi2.ppf(1 - a / 2, nu), stats.chi2.ppf(a / 2, nu)
v_lo, v_hi = nu * s**2 / chi_hi, nu * s**2 / chi_lo

with right:
    c = st.columns(3)
    c[0].metric("n", n)
    c[1].metric("s", fmt(s))
    c[2].metric("s²", fmt(s**2))
    box(f"IC à {conf * 100:g} % de <b>σ²</b> : [{fmt(v_lo)} ; {fmt(v_hi)}]<br>"
        f"IC à {conf * 100:g} % de <b>σ</b> : [{fmt(np.sqrt(v_lo))} ; {fmt(np.sqrt(v_hi))}]", "info")
    st.caption(f"ν = {nu} ; χ²(α/2) = {fmt(chi_hi)} (quantile {1 - a / 2:g}) ; χ²(1−α/2) = {fmt(chi_lo)} "
               f"(quantile {a / 2:g}). L'intervalle n'est pas symétrique autour de s.")
    if do_test:
        chi_obs = nu * s**2 / s0**2 if s0 > 0 else float("inf")
        if alt == "σ > σ₀":
            pv = stats.chi2.sf(chi_obs, nu)
        elif alt == "σ < σ₀":
            pv = stats.chi2.cdf(chi_obs, nu)
        else:
            pv = 2 * min(stats.chi2.cdf(chi_obs, nu), stats.chi2.sf(chi_obs, nu))
        st.markdown(f"Statistique **χ² = (n−1)s²/σ₀² = {fmt(chi_obs, 4)}**, ν = {nu}")
        ha = {"σ ≠ σ₀": "est différent de", "σ > σ₀": "est supérieur à", "σ < σ₀": "est inférieur à"}[alt]
        decision(min(pv, 1.0), round(1 - conf, 6), f"σ = {fmt(s0)}", f"l'écart-type {ha} {fmt(s0)}")
    xs = np.linspace(0, stats.chi2.ppf(0.999, nu), 400)
    fig = go.Figure()
    fig.add_scatter(x=xs, y=stats.chi2.pdf(xs, nu), mode="lines", line=dict(color=ARDOISE, width=2), name=f"χ²({nu})")
    for q, lab in ((chi_lo, "χ² bas"), (chi_hi, "χ² haut")):
        fig.add_vline(x=q, line=dict(color=ORANGE, dash="dash"), annotation_text=lab)
    if do_test:
        fig.add_vline(x=chi_obs, line=dict(color=VERT, width=3), annotation_text="χ² observé")
    st.plotly_chart(layout(fig, "Loi du khi-deux", "χ²", "Densité", height=320, legend=False), width="stretch")

method(r"""
Si la population est **normale**, $(n-1)s^2/\sigma^2$ suit une loi du khi-deux à $n-1$ degrés de liberté.

- IC de la variance : $\left[\dfrac{(n-1)s^2}{\chi^2_{\alpha/2}} ;\ \dfrac{(n-1)s^2}{\chi^2_{1-\alpha/2}}\right]$, où
  $\chi^2_{\alpha/2}$ laisse $\alpha/2$ à sa droite ; l'IC de σ s'obtient en prenant les racines.
- Test de $H_0 : \sigma = \sigma_0$ : $\chi^2 = (n-1)s^2/\sigma_0^2$, comparé aux quantiles de $\chi^2_{n-1}$.
- Ce test est **très sensible à la non-normalité** : vérifiez-la d'abord (page *Test de normalité*).
- Avec peu de valeurs, l'intervalle est très large : 4 valeurs ne suffisent pas pour estimer une dispersion.
""")
