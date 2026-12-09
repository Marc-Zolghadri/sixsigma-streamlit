# titre: Hypothèses, p-value et risques
# icone: :material/rule:
import numpy as np
import plotly.graph_objects as go
import streamlit as st
from scipy import stats

from lib.plots import layout, _rgba
from lib.ui import header, box, fmt, fmt_p, ARDOISE, ORANGE, BLEU

header("Hypothèses, p-value et risques α / β",
       "Comprendre la logique d'un test d'hypothèse à l'aide d'un test sur une moyenne.")

t1, t2, t3 = st.tabs(["La démarche", "Visualiser la p-value", "Risques α, β et puissance"])

with t1:
    c1, c2 = st.columns(2, gap="large")
    with c1:
        st.markdown("""
#### Les deux hypothèses
- **H₀ (hypothèse nulle)** : « rien n'a changé », « pas de différence » — elle contient toujours le signe **=**.
  Exemple : $\\mu = 50$.
- **Hₐ (hypothèse alternative)** : ce que l'on cherche à démontrer.
  Bilatérale $\\mu \\ne 50$, ou unilatérale $\\mu > 50$ / $\\mu < 50$.

On ne « prouve » jamais H₀ : on cherche si les données sont **suffisamment incompatibles** avec H₀ pour la rejeter.

#### Les 5 étapes
1. Formuler H₀ et Hₐ à partir du problème.
2. Choisir le risque **α** (souvent 5 %) **avant** de regarder les données.
3. Choisir le test adapté (voir *Choisir un test*) et vérifier ses conditions.
4. Calculer la statistique de test et la **p-value**.
5. Décider et conclure **dans le langage du problème**.
""")
    with c2:
        st.markdown("""
#### La p-value
C'est la probabilité, **si H₀ était vraie**, d'observer un résultat au moins aussi éloigné de H₀ que celui obtenu.

| p-value | Décision |
|---|---|
| p ≤ α | on **rejette H₀** — résultat statistiquement significatif |
| p > α | on **ne rejette pas H₀** — preuve insuffisante |

#### Erreurs fréquentes
- La p-value **n'est pas** la probabilité que H₀ soit vraie.
- « Non significatif » ne veut pas dire « pas de différence » : l'échantillon est peut-être trop petit.
- « Significatif » ne veut pas dire « important » : avec un très grand n, une différence minime devient significative.
  Regardez toujours **l'intervalle de confiance** de l'effet.
""")
    st.markdown("""
| | H₀ vraie en réalité | H₀ fausse en réalité |
|---|---|---|
| **On rejette H₀** | Erreur de 1ʳᵉ espèce (**α**, fausse alarme) | Bonne décision (**puissance 1 − β**) |
| **On ne rejette pas H₀** | Bonne décision (1 − α) | Erreur de 2ᵉ espèce (**β**, effet manqué) |
""")

with t2:
    c1, c2 = st.columns([1, 1.8], gap="large")
    with c1:
        mu0 = st.number_input("μ₀ (valeur sous H₀)", value=50.0, key="pv_mu0")
        xbar = st.number_input("Moyenne observée x̄", value=51.2, key="pv_xbar")
        sigma = st.number_input("Écart-type σ", value=3.0, min_value=1e-9, key="pv_s")
        n = st.number_input("Taille n", 2, 100000, 25, key="pv_n")
        alt = st.radio("Hypothèse alternative Hₐ", ["μ ≠ μ₀", "μ > μ₀", "μ < μ₀"], key="pv_alt")
        alpha = st.select_slider("α", [0.01, 0.025, 0.05, 0.10], 0.05, key="pv_a")
    z = (xbar - mu0) / (sigma / np.sqrt(n))
    N = stats.norm()
    if alt == "μ ≠ μ₀":
        p = 2 * N.sf(abs(z)); crit = [-N.isf(alpha / 2), N.isf(alpha / 2)]
    elif alt == "μ > μ₀":
        p = N.sf(z); crit = [N.isf(alpha)]
    else:
        p = N.cdf(z); crit = [-N.isf(alpha)]
    with c2:
        lim = max(4, abs(z) + 0.5)
        xs = np.linspace(-lim, lim, 800)
        fig = go.Figure(go.Scatter(x=xs, y=N.pdf(xs), line=dict(color=ARDOISE, width=2.5), name="Loi de Z sous H₀"))

        def shade(a, b, color, name):
            xx = np.linspace(a, b, 200)
            fig.add_scatter(x=np.r_[a, xx, b], y=np.r_[0, N.pdf(xx), 0], fill="toself",
                            fillcolor=_rgba(color, .5), line=dict(width=0), name=name)
        if alt == "μ ≠ μ₀":
            shade(abs(z), lim, ORANGE, "p-value"); shade(-lim, -abs(z), ORANGE, "p-value ")
        elif alt == "μ > μ₀":
            shade(z, lim, ORANGE, "p-value")
        else:
            shade(-lim, z, ORANGE, "p-value")
        for c in crit:
            fig.add_vline(x=c, line=dict(color=BLEU, dash="dot"), annotation_text=f"valeur critique {c:.3f}")
        fig.add_vline(x=z, line=dict(color=ORANGE, width=3), annotation_text=f"z observé = {z:.3f}",
                      annotation_position="bottom right")
        layout(fig, "Statistique z sous H₀ : la zone orange est la p-value", "z", "Densité")
        st.plotly_chart(fig, width="stretch")
        box(f"z = (x̄ − μ₀)/(σ/√n) = <b>{z:.3f}</b> ; p-value = <b>{fmt_p(p)}</b> → "
            + ("on <b>rejette H₀</b> au risque α." if p <= alpha else "on <b>ne rejette pas H₀</b> au risque α."))

with t3:
    c1, c2 = st.columns([1, 1.8], gap="large")
    with c1:
        delta = st.slider("Écart réel μ − μ₀ (en unités de σ)", 0.0, 2.0, 0.5, 0.05, key="pw_d")
        n2 = st.slider("Taille n", 2, 200, 25, key="pw_n")
        a2 = st.select_slider("α ", [0.01, 0.025, 0.05, 0.10], 0.05, key="pw_a")
    zc = stats.norm.isf(a2)  # test unilatéral μ > μ₀
    shift = delta * np.sqrt(n2)
    beta = stats.norm.cdf(zc - shift)
    with c2:
        xs = np.linspace(-4, shift + 4, 800)
        fig = go.Figure()
        fig.add_scatter(x=xs, y=stats.norm.pdf(xs), line=dict(color=ARDOISE, width=2.5), name="Sous H₀")
        fig.add_scatter(x=xs, y=stats.norm.pdf(xs, shift), line=dict(color=BLEU, width=2.5), name="Sous Hₐ (réalité)")
        xa = np.linspace(zc, xs.max(), 200)
        fig.add_scatter(x=np.r_[zc, xa, xa[-1]], y=np.r_[0, stats.norm.pdf(xa), 0], fill="toself",
                        fillcolor=_rgba(ORANGE, .55), line=dict(width=0), name="α")
        xb = np.linspace(xs.min(), zc, 200)
        fig.add_scatter(x=np.r_[xb[0], xb, zc], y=np.r_[0, stats.norm.pdf(xb, shift), 0], fill="toself",
                        fillcolor=_rgba(BLEU, .3), line=dict(width=0), name="β")
        fig.add_vline(x=zc, line=dict(color=ORANGE, dash="dash"), annotation_text="seuil de rejet")
        layout(fig, "Test unilatéral Hₐ : μ > μ₀", "statistique z", "Densité")
        st.plotly_chart(fig, width="stretch")
        m = st.columns(3)
        m[0].metric("α (fausse alarme)", f"{a2:.1%}")
        m[1].metric("β (effet manqué)", f"{beta:.1%}")
        m[2].metric("Puissance 1 − β", f"{1 - beta:.1%}")
        st.caption("Pour augmenter la puissance : augmenter n, accepter un α plus grand, ou réduire la variabilité σ.")
