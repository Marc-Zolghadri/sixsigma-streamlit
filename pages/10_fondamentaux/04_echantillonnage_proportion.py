# titre: Échantillonnage de la proportion
# icone: :material/pie_chart:
import numpy as np
import streamlit as st
from scipy import stats

from lib.plots import histogram, add_curve
from lib.ui import header, fmt, box, method, ARDOISE

header("Distribution d'échantillonnage de la proportion",
       "Tirer de nombreux échantillons de n unités et observer la loi de la proportion p̂ de « succès » (ex. : défectueux).")

left, right = st.columns([1, 1.8], gap="large")
with left:
    p = st.slider("Proportion dans la population p", 0.0, 1.0, 0.10, 0.01, key="prop_p")
    n = st.slider("Taille de chaque échantillon n", 1, 1000, 50, key="prop_n")
    k = st.select_slider("Nombre d'échantillons tirés", [100, 500, 1000, 2000, 5000, 10000], 2000, key="prop_k")
    seed = st.number_input("Graine", 0, 10**9, 11, key="prop_seed")

rng = np.random.default_rng(int(seed))
counts = rng.binomial(int(n), p, size=int(k))
phat = counts / n
se = np.sqrt(p * (1 - p) / n)

with right:
    fig = histogram(phat, nbins=min(n + 1, 60), density=True, color=ARDOISE,
                    title=f"Distribution des {k} proportions p̂ (n = {n})", xtitle="p̂")
    if se > 0:
        xs = np.linspace(max(0, p - 4.5 * se), min(1, p + 4.5 * se), 400)
        add_curve(fig, xs, stats.norm(p, se).pdf(xs), "Approximation normale N(p, √(p(1−p)/n))")
    st.plotly_chart(fig, width="stretch")
    m = st.columns(4)
    m[0].metric("p (population)", fmt(p))
    m[1].metric("Moyenne des p̂", fmt(phat.mean()))
    m[2].metric("√(p(1−p)/n)", fmt(se))
    m[3].metric("Écart-type des p̂", fmt(phat.std(ddof=1)))
    npq = (n * p, n * (1 - p))
    if min(npq) >= 10:
        box(f"np = {fmt(npq[0], 1)} et n(1−p) = {fmt(npq[1], 1)} sont tous deux ≥ 10 : "
            "l'approximation normale de p̂ est satisfaisante.", "ok")
    else:
        box(f"np = {fmt(npq[0], 1)} et n(1−p) = {fmt(npq[1], 1)} : au moins un est < 10. "
            "La distribution de p̂ est asymétrique et discrète ; l'approximation normale est médiocre. "
            "Préférez les méthodes exactes (binomiales) pour les intervalles et les tests.")

method("""
Le nombre de succès $X$ dans un échantillon de $n$ unités suit une loi **binomiale** $\\mathcal B(n, p)$ et
$\\hat p = X/n$. On a $E[\\hat p] = p$ et $\\sigma_{\\hat p} = \\sqrt{p(1-p)/n}$.
Si $np \\ge 10$ et $n(1-p) \\ge 10$, $\\hat p$ suit approximativement $\\mathcal N\\big(p, \\sqrt{p(1-p)/n}\\big)$.

À essayer : p = 0,02 (taux de défauts faible) avec n = 50, puis n = 1000.
""", "À retenir")
