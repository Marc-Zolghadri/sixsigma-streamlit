# titre: Exemple guidé : laminage de l'acier
# icone: :material/factory:
import time

import numpy as np
import plotly.graph_objects as go
import streamlit as st

from lib import doe
from lib.doe_ui import ROLL_T, ROLL_P, rolling_model, example_plan, PAGE_BUILD, PAGE_ANALYSE
from lib.plots import layout
from lib.ui import header, box, link, ARDOISE, ORANGE

header("Exemple guidé : laminage de l'acier",
       "Un procédé simulé (jeux ISAE-Supmeca-MZ-DOE-Rolling et ISAE-Supmeca-MZ-DOE-Steel du cours) pour s'entraîner à toute la démarche.")

st.markdown("""
**Contexte.** On cherche à maîtriser l'**épaisseur** d'une tôle laminée. Trois facteurs sont étudiés :
la **température** (800 – 900 °C), la **pression** des rouleaux (1 500 – 1 750 kN) et le **lubrifiant** (A / B).
Le simulateur reproduit le procédé réel ; vous ne connaissez pas son équation : à vous de la retrouver avec un plan 2³.
""")

t1, t2 = st.tabs(["Réaliser des essais au simulateur", "Lancer le plan complet"])
with t1:
    c1, c2 = st.columns([1, 1.6], gap="large")
    with c1:
        T = st.slider("Température (°C)", 800.0, 900.0, 800.0, 5.0, key="lam_T")
        P = st.slider("Pression (kN)", 1500.0, 1750.0, 1750.0, 5.0, key="lam_P")
        lub = st.radio("Lubrifiant", ["A", "B"], horizontal=True, key="lam_L")
        noise = st.number_input("Bruit de mesure σ", 0.0, 2.0, 0.15, 0.05, key="lam_noise")
        if st.button("Réaliser l'essai", type="primary", icon=":material/play_arrow:"):
            tc, pc = (T - ROLL_T.center) / ROLL_T.half, (P - ROLL_P.center) / ROLL_P.half
            yv = rolling_model(tc, pc) + np.random.default_rng().normal(0, noise)
            st.session_state.setdefault("lam_runs", []).append((T, P, lub, round(float(yv), 3)))
        if st.button("Effacer les essais", icon=":material/delete:"):
            st.session_state["lam_runs"] = []
    with c2:
        runs = st.session_state.get("lam_runs", [])
        if runs:
            import pandas as pd
            st.dataframe(pd.DataFrame(runs, columns=["Température", "Pression", "Lubrifiant", "Épaisseur"]),
                         hide_index=True, width="stretch")
        else:
            st.info("Réglez les facteurs puis cliquez sur « Réaliser l'essai ». Essayez d'abord de trouver le "
                    "réglage qui minimise l'épaisseur en changeant un facteur à la fois…")
        box("Question : combien d'essais vous faut-il, en changeant un facteur à la fois, pour savoir si la température "
            "et la pression interagissent ? Un plan 2³ y répond en 8 essais.", "info")

with t2:
    c1, c2 = st.columns([1, 1.6], gap="large")
    with c1:
        reps = st.number_input("Répétitions", 1, 4, 2, key="lam_reps")
        noise2 = st.number_input("Bruit de mesure σ ", 0.0, 2.0, 0.15, 0.05, key="lam_noise2")
        seed = st.number_input("Graine", 1, 10**6, 7, key="lam_seed")
        if st.button("Réaliser le plan 2³ et l'envoyer à l'analyse", type="primary", icon=":material/send:"):
            p = example_plan(int(reps), 0, float(noise2), int(seed))
            p["design"], p["id"] = None, int(time.time() * 1000)
            st.session_state[doe.STATE_KEY] = p
            st.success("Plan réalisé : il est maintenant disponible à l'étape 1 (saisie) et à l'étape 2 (analyse).")
    with c2:
        if doe.STATE_KEY in st.session_state and "Laminage" in st.session_state[doe.STATE_KEY].get("name", ""):
            st.dataframe(st.session_state[doe.STATE_KEY]["table"], hide_index=True, width="stretch", height=300)
            link(PAGE_ANALYSE, "Analyser ce plan", ":material/arrow_forward:")
            link(PAGE_BUILD, "Voir le plan à l'étape 1", ":material/grid_on:")
    st.markdown("""
**À vous de jouer**
1. Analysez le plan : quels termes sont significatifs ? Le lubrifiant a-t-il un effet ?
2. Simplifiez le modèle (retirez les termes non significatifs) et notez l'équation en unités réelles.
3. Comparez-la au modèle du procédé donné dans le fichier ISAE-Supmeca-MZ-DOE-Rolling du cours.
4. Quel réglage minimise l'épaisseur ? Vérifiez-le au simulateur.
""")
    with st.expander("Solution", icon=":material/lightbulb:"):
        st.markdown("""
Le procédé simulé suit, en unités codées : **Épaisseur = 22,60 − 0,78·T − 0,64·P − 0,24·T·P** (+ bruit).
- Effets attendus : T ≈ −1,56 ; P ≈ −1,28 ; T×P ≈ −0,48 ; le **lubrifiant n'a aucun effet**.
- Épaisseur minimale vers T = 900 °C et P = 1 750 kN (≈ 20,9).
""")
