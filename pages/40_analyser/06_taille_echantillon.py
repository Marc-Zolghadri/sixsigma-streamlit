# titre: Taille d'échantillon
# icone: :material/format_list_numbered:
import numpy as np
import plotly.graph_objects as go
import streamlit as st

from lib import inference as inf
from lib.plots import layout
from lib.ui import header, box, fmt, method, conf_input, alpha_input, ARDOISE, ORANGE

header("Taille d'échantillon", "Combien de mesures faut-il pour obtenir la précision voulue, ou pour détecter un écart donné ?")

t1, t2 = st.tabs(["Pour un intervalle de confiance", "Pour un test sur une moyenne (puissance)"])

with t1:
    c1, c2 = st.columns([1, 1.5], gap="large")
    with c1:
        what = st.radio("Paramètre estimé", ["Une moyenne", "Une proportion"], horizontal=True, key="ss_what")
        conf = conf_input("ss_conf")
        if what == "Une moyenne":
            sigma = st.number_input("Écart-type estimé σ (étude pilote, historique)", value=2.0, min_value=1e-9,
                                    format="%.6g", key="ss_sig")
            E = st.number_input("Marge d'erreur souhaitée E (±)", value=0.5, min_value=1e-9, format="%.6g", key="ss_E")
            n = inf.n_for_mean(E, sigma, conf)
            Es = np.linspace(E / 3, E * 3, 100)
            ns = [inf.n_for_mean(e, sigma, conf) for e in Es]
        else:
            p = st.number_input("Proportion attendue p (0,5 si inconnue : cas le plus défavorable)", 0.001, 0.999, 0.5,
                                0.01, key="ss_p")
            E = st.number_input("Marge d'erreur souhaitée E (±, en proportion)", 0.001, 0.5, 0.03, 0.005,
                                format="%.3f", key="ss_Ep")
            n = inf.n_for_prop(E, p, conf)
            Es = np.linspace(E / 3, min(E * 3, 0.5), 100)
            ns = [inf.n_for_prop(e, p, conf) for e in Es]
    with c2:
        box(f"Taille d'échantillon nécessaire : <b style='font-size:1.4rem'>n = {n}</b><br>"
            f"pour une marge de ± {fmt(E)} avec {conf*100:g} % de confiance.")
        fig = go.Figure(go.Scatter(x=Es, y=ns, line=dict(color=ARDOISE, width=2.5)))
        fig.add_scatter(x=[E], y=[n], mode="markers", marker=dict(color=ORANGE, size=13))
        layout(fig, "n nécessaire selon la marge d'erreur visée", "Marge d'erreur E", "n", legend=False)
        st.plotly_chart(fig, width="stretch")
        st.caption("Diviser la marge d'erreur par 2 multiplie la taille d'échantillon par 4.")
    method(r"""
- Moyenne : $n = \left(\dfrac{z_{1-\alpha/2}\,\sigma}{E}\right)^2$ (arrondi à l'entier supérieur).
- Proportion : $n = \dfrac{z_{1-\alpha/2}^2\,p(1-p)}{E^2}$ ; $p = 0{,}5$ donne la taille maximale.
- σ est rarement connu : utilisez une estimation prudente (un peu plus grande).
""")

with t2:
    c1, c2 = st.columns([1, 1.5], gap="large")
    with c1:
        samples = 2 if st.radio("Test", ["Une moyenne vs cible", "Deux moyennes (groupes indépendants)"],
                                key="pw_t").startswith("Deux") else 1
        delta = st.number_input("Écart à détecter δ (différence jugée importante)", value=1.0, min_value=1e-9,
                                format="%.6g", key="pw_delta")
        sigma = st.number_input("Écart-type σ", value=2.0, min_value=1e-9, format="%.6g", key="pw_sigma")
        alpha = alpha_input("pw_alpha")
        power = st.slider("Puissance souhaitée 1 − β", 0.50, 0.99, 0.80, 0.01, key="pw_power")
        alt = st.radio("Hypothèse alternative", ["Bilatérale", "Unilatérale"], horizontal=True, key="pw_alt")
    a = "two" if alt == "Bilatérale" else "greater"
    n, pw = inf.n_for_test_mean(delta, sigma, alpha, power, a, samples)
    with c2:
        box(f"Taille nécessaire : <b style='font-size:1.4rem'>n = {n}</b>"
            + (" <b>par groupe</b>" if samples == 2 else "")
            + f"<br>Puissance obtenue : {pw:.1%} pour détecter un écart de {fmt(delta)} (δ/σ = {fmt(delta / sigma, 3)}).")
        ds = np.linspace(delta / 4, delta * 2.5, 60)
        pws = []
        for d in ds:
            from scipy import stats as _s
            k = 2 if samples == 2 else 1
            df = (n - 1) if samples == 1 else 2 * (n - 1)
            nc = d / (sigma * np.sqrt(k / n))
            tc = _s.t.ppf(1 - alpha / 2, df) if a == "two" else _s.t.ppf(1 - alpha, df)
            pws.append(_s.nct.sf(tc, df, nc) + (_s.nct.cdf(-tc, df, nc) if a == "two" else 0))
        fig = go.Figure(go.Scatter(x=ds, y=pws, line=dict(color=ARDOISE, width=2.5)))
        fig.add_hline(y=power, line=dict(color=ORANGE, dash="dash"), annotation_text="puissance visée")
        layout(fig, f"Courbe de puissance avec n = {n}", "Écart réel δ", "Puissance", legend=False)
        fig.update_yaxes(range=[0, 1.02], tickformat=".0%")
        st.plotly_chart(fig, width="stretch")
    method(r"""
Calcul exact avec la loi t non centrale (test t). Première approximation :
$n \approx k\left(\dfrac{(z_{1-\alpha/2}+z_{1-\beta})\,\sigma}{\delta}\right)^2$ avec $k=1$ (un échantillon) ou $k=2$ (deux groupes, n par groupe).
""")
