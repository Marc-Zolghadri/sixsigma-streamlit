# titre: Échantillonnage de la moyenne
# icone: :material/stacked_bar_chart:
import numpy as np
import streamlit as st
from scipy import stats

from lib.distributions import loi_inputs
from lib.plots import histogram, add_curve, layout
from lib.ui import header, fmt, box, method, ARDOISE, ORANGE
import plotly.graph_objects as go

header("Distribution d'échantillonnage de la moyenne",
       "Tirer de nombreux échantillons de taille n et observer la loi de leurs moyennes x̄ : théorème central limite.")

left, right = st.columns([1, 1.8], gap="large")
with left:
    st.subheader("Population", divider="orange")
    loi, params, pop = loi_inputs("tcl", default="Exponentielle")
    st.subheader("Échantillonnage", divider="orange")
    n = st.slider("Taille de chaque échantillon n", 1, 200, 5, key="tcl_n")
    k = st.select_slider("Nombre d'échantillons tirés", [100, 500, 1000, 2000, 5000, 10000], 2000, key="tcl_k")
    seed = st.number_input("Graine", 0, 10**9, 7, key="tcl_seed")

rng = np.random.default_rng(int(seed))
samples = pop.rvs(size=(int(k), int(n)), random_state=rng)
means = samples.mean(axis=1)
mu, sigma = pop.mean(), pop.std()
se = sigma / np.sqrt(n)

with right:
    c1, c2 = st.columns(2)
    with c1:
        lo, hi = pop.ppf(0.001), pop.ppf(0.999)
        if loi.discrete:
            kk = np.arange(int(lo), int(hi) + 1)
            f = go.Figure(go.Bar(x=kk, y=pop.pmf(kk), marker_color=ARDOISE))
            layout(f, "Population", "x", "P(X = k)", height=300, legend=False)
        else:
            xs = np.linspace(lo, hi, 400)
            f = go.Figure(go.Scatter(x=xs, y=pop.pdf(xs), fill="tozeroy", line=dict(color=ARDOISE)))
            layout(f, "Population", "x", "Densité", height=300, legend=False)
        f.add_vline(x=mu, line=dict(color=ORANGE, dash="dash"), annotation_text="μ")
        st.plotly_chart(f, width="stretch")
    with c2:
        f2 = histogram(samples[0], title="Un des échantillons tirés", xtitle="x")
        f2.update_layout(height=300)
        f2.add_vline(x=means[0], line=dict(color=ORANGE, width=2), annotation_text="x̄")
        st.plotly_chart(f2, width="stretch")

    fig = histogram(means, nbins=50, density=True, color=ARDOISE,
                    title=f"Distribution des {k} moyennes d'échantillons (n = {n})", xtitle="x̄")
    xs = np.linspace(means.min(), means.max(), 400)
    add_curve(fig, xs, stats.norm(mu, se).pdf(xs), "Approximation normale N(μ, σ/√n)")
    st.plotly_chart(fig, width="stretch")

    m = st.columns(4)
    m[0].metric("μ (population)", fmt(mu))
    m[1].metric("Moyenne des x̄", fmt(means.mean()))
    m[2].metric("σ/√n (théorique)", fmt(se))
    m[3].metric("Écart-type des x̄", fmt(means.std(ddof=1)))
    skew = stats.skew(means)
    box(f"Asymétrie de la distribution des moyennes : <b>{fmt(skew, 3)}</b> "
        f"(population : {fmt(float(pop.stats(moments='s')), 3)}). "
        "Quand n augmente, la distribution de x̄ se resserre (écart-type σ/√n) et devient de plus en plus normale, "
        "même si la population ne l'est pas.", "info")

method("""
**Théorème central limite.** Si $X_1,\\dots,X_n$ sont indépendantes de moyenne $\\mu$ et d'écart-type $\\sigma$,
alors $\\bar X$ a pour moyenne $\\mu$ et pour écart-type (**erreur type**) $\\sigma/\\sqrt n$, et sa loi tend vers
$\\mathcal N(\\mu,\\ \\sigma/\\sqrt n)$ quand $n$ augmente.

À essayer : population **exponentielle** avec n = 1, 5, 30 ; puis population **uniforme** avec n = 2 ou 3.
""", "À retenir")
