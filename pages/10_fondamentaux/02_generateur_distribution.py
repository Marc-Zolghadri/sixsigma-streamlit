# titre: Générateur de distribution
# icone: :material/casino:
import numpy as np
import pandas as pd
import streamlit as st

from lib.distributions import loi_inputs
from lib.plots import histogram, add_curve
from lib.ui import header, fmt, ORANGE, method

header("Générateur de distribution",
       "Tirer un échantillon aléatoire d'une loi, comparer l'histogramme à la loi théorique, puis télécharger les valeurs.")

left, right = st.columns([1, 1.6], gap="large")
with left:
    loi, params, d = loi_inputs("gen")
    n = st.number_input("Taille de l'échantillon n", 1, 100_000, 100, step=10, key="gen_n")
    c1, c2 = st.columns(2)
    seed = c1.number_input("Graine (reproductibilité)", 0, 10**9, 2026, key="gen_seed")
    decimals = c2.number_input("Décimales", 0, 8, 3, key="gen_dec")
    if st.button("Nouveau tirage", icon=":material/refresh:", type="primary"):
        st.session_state["gen_seed"] = int(np.random.default_rng().integers(0, 10**9))
        st.rerun()

rng = np.random.default_rng(int(seed))
x = d.rvs(size=int(n), random_state=rng)
x = np.round(x, int(decimals)) if not loi.discrete else x.astype(int)

with right:
    nb = None if not loi.discrete else int(x.max() - x.min() + 1)
    fig = histogram(x, nbins=nb, density=True, title=f"{n} valeurs tirées d'une loi {loi.nom}", xtitle="x")
    if loi.discrete:
        k = np.arange(x.min(), x.max() + 1)
        fig.add_scatter(x=k, y=d.pmf(k), mode="markers", marker=dict(color=ORANGE, size=9),
                        name="Loi théorique P(X = k)")
        fig.update_layout(showlegend=True)
    else:
        xs = np.linspace(min(x.min(), d.ppf(0.001)), max(x.max(), d.ppf(0.999)), 400)
        add_curve(fig, xs, d.pdf(xs), "Densité théorique")
    st.plotly_chart(fig, width="stretch")

    stats_tbl = pd.DataFrame({
        "": ["Moyenne", "Écart-type", "Minimum", "Médiane", "Maximum"],
        "Échantillon": [fmt(np.mean(x)), fmt(np.std(x, ddof=1)) if n > 1 else "—", fmt(np.min(x)),
                        fmt(np.median(x)), fmt(np.max(x))],
        "Loi théorique": [fmt(d.mean()), fmt(d.std()), "", fmt(d.median()), ""],
    })
    st.dataframe(stats_tbl, hide_index=True, width="stretch")
    csv = pd.DataFrame({"x": x}).to_csv(index=False).encode("utf-8")
    st.download_button("Télécharger les valeurs (CSV)", csv, file_name=f"echantillon_{loi.nom}.csv",
                       mime="text/csv", icon=":material/download:")

method("""
Chaque valeur est tirée indépendamment de la loi choisie (générateur pseudo-aléatoire de NumPy).
Avec la **même graine**, on obtient exactement le même échantillon : pratique pour qu'une classe travaille sur
les mêmes données. Plus $n$ est grand, plus l'histogramme se rapproche de la courbe théorique.
""", "Comment ça marche")
