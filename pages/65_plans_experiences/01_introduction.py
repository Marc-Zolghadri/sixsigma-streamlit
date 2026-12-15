# titre: Introduction aux plans d'expériences
# icone: :material/science:
import numpy as np
import plotly.graph_objects as go
import streamlit as st

from lib.doe_ui import PAGE_BUILD, PAGE_ANALYSE, PAGE_GRAPHS, SECTION
from lib.plots import layout
from lib.ui import header, box, link, ARDOISE, ORANGE, BLEU, GRIS

header("Plans d'expériences (DOE)",
       "Faire varier plusieurs facteurs en même temps, selon un plan organisé, pour comprendre et optimiser un procédé "
       "avec un minimum d'essais.")

t1, t2, t3, t4 = st.tabs(["Pourquoi un plan ?", "Vocabulaire", "La démarche", "Les plans de cette section"])

with t1:
    c1, c2 = st.columns([1, 1.3], gap="large")
    with c1:
        st.markdown("""
#### Une variable à la fois : une méthode trompeuse
La méthode intuitive (« OFAT » : *one factor at a time*) consiste à régler un facteur, puis le suivant…
Elle **ne détecte pas les interactions** et peut conduire à un réglage loin de l'optimum.

#### Ce qu'apporte un plan factoriel
- tous les facteurs varient **simultanément** selon une matrice équilibrée (orthogonale) ;
- chaque essai sert à estimer **tous** les effets : précision maximale pour un nombre d'essais donné ;
- les **interactions** entre facteurs sont estimées ;
- on obtient un **modèle** de la réponse, utilisable pour prédire et optimiser.
""")
        inter = st.slider("Force de l'interaction A × B dans le procédé simulé", -3.0, 3.0, 2.5, 0.5, key="intro_int")
        st.caption("La démarche OFAT part du réglage (−1 ; −1), fait varier A en gardant B fixe, garde le meilleur A, "
                   "puis fait varier B.")
    with c2:
        g = np.linspace(-1, 1, 41)
        A, B = np.meshgrid(g, g)
        Y = 10 + 1.0 * A + 1.0 * B + inter * A * B
        fig = go.Figure(go.Contour(x=g, y=g, z=Y, colorscale=[[0, "#F3F3F6"], [1, ORANGE]],
                                   contours=dict(showlabels=True), showscale=False))
        # OFAT : on fixe B = -1, on choisit le meilleur A, puis on optimise B
        a_best = 1 if (1.0 - inter) > 0 else -1
        b_best = 1 if (1.0 + inter * a_best) > 0 else -1
        fig.add_scatter(x=[-1, 1, a_best, a_best], y=[-1, -1, -1, 1], mode="lines+markers",
                        line=dict(color=BLEU, width=3), marker=dict(size=10), name="Démarche OFAT")
        fig.add_scatter(x=[a_best], y=[b_best], mode="markers", marker=dict(color=BLEU, size=16, symbol="x"),
                        name="Réglage retenu (OFAT)")
        corners = [(-1, -1), (1, -1), (-1, 1), (1, 1)]
        best = max(corners, key=lambda c: 10 + c[0] + c[1] + inter * c[0] * c[1])
        fig.add_scatter(x=[c[0] for c in corners], y=[c[1] for c in corners], mode="markers",
                        marker=dict(color=ARDOISE, size=12, symbol="square"), name="Plan 2² (4 essais)")
        fig.add_scatter(x=[best[0]], y=[best[1]], mode="markers", marker=dict(color=ORANGE, size=20, symbol="star",
                                                                                line=dict(color=ARDOISE, width=1)),
                        name="Meilleur réglage (plan)")
        layout(fig, "Réponse à maximiser selon A et B (unités codées)", "Facteur A", "Facteur B", height=470)
        fig.update_layout(legend=dict(orientation="h", yanchor="top", y=-0.18, xanchor="left", x=0),
                          margin=dict(b=110))
        st.plotly_chart(fig, width="stretch")
        y_ofat = 10 + a_best + b_best + inter * a_best * b_best
        y_best = 10 + best[0] + best[1] + inter * best[0] * best[1]
        if y_best > y_ofat + 1e-9:
            box(f"Avec une interaction de {inter:+.1f}, la démarche OFAT s'arrête à y = {y_ofat:.1f} alors que le plan "
                f"2² trouve y = {y_best:.1f}, avec seulement 4 essais.")
        else:
            box(f"Sans interaction marquée, OFAT et plan aboutissent au même réglage (y = {y_best:.1f}) ; mais le plan "
                "estime en plus chaque effet avec deux fois plus de précision.", "info")

with t2:
    st.markdown("""
| Terme | Définition | Exemple (laminage) |
|---|---|---|
| **Réponse (Y)** | Grandeur mesurée que l'on veut comprendre ou optimiser | Épaisseur de la tôle |
| **Facteur (X)** | Paramètre que l'on fait varier volontairement | Température, pression, lubrifiant |
| **Niveau** | Valeur prise par un facteur ; ici 2 niveaux : bas (−1) et haut (+1) | 800 °C / 900 °C |
| **Unités codées** | Transformation x = (valeur − centre) / demi-étendue, qui ramène chaque facteur entre −1 et +1 | 850 °C → 0 |
| **Essai** | Une combinaison de niveaux des facteurs | (900 °C ; 1 500 kN ; B) |
| **Effet principal** | Variation moyenne de Y quand un facteur passe de −1 à +1 | Effet température = −1,48 |
| **Interaction** | L'effet d'un facteur dépend du niveau d'un autre | T × P |
| **Plan factoriel complet 2ᵏ** | Toutes les combinaisons de k facteurs à 2 niveaux : 2ᵏ essais | 2³ = 8 essais |
| **Répétition** | Refaire entièrement le plan pour estimer l'erreur expérimentale | 2 répétitions = 16 essais |
| **Point central** | Essai au milieu du domaine (tous les facteurs à 0) ; teste la courbure | 850 °C ; 1 625 kN |
| **Randomisation** | Ordre des essais tiré au hasard pour se protéger des dérives | Ordre essai |
| **Orthogonalité** | Les colonnes de la matrice sont indépendantes : les effets s'estiment séparément | — |
""")

with t3:
    st.markdown("""
1. **Définir l'objectif** et la (les) réponse(s) mesurée(s), avec un système de mesure validé (Gage R&R).
2. **Choisir les facteurs** et leurs niveaux (assez écartés pour voir un effet, mais réalistes).
3. **Choisir le plan** : factoriel complet si k ≤ 4 ou 5, sinon fractionnaire ; répétitions, points centraux.
4. **Randomiser** et réaliser les essais en notant tout incident.
5. **Analyser** : effets, diagramme de Pareto, ANOVA, résidus ; simplifier le modèle.
6. **Interpréter** : graphiques des effets et des interactions, surface de réponse.
7. **Optimiser** et **confirmer** par des essais au réglage retenu.
""")
    box("Règle d'or : un plan d'expériences ne remplace pas la connaissance du procédé. Les facteurs, les niveaux et "
        "l'interprétation se décident avec les experts du métier.", "info")

with t4:
    c = st.columns(3)
    with c[0].container(border=True):
        st.markdown("**1. Construire le plan**")
        st.caption("Facteurs, niveaux, répétitions, points centraux, randomisation, matrice des signes, saisie des résultats.")
        link(PAGE_BUILD, "Ouvrir", ":material/build:")
    with c[1].container(border=True):
        st.markdown("**2. Analyser**")
        st.caption("Effets, Pareto, diagramme normal, ANOVA, courbure, modèle codé et réel, résidus.")
        link(PAGE_ANALYSE, "Ouvrir", ":material/analytics:")
    with c[2].container(border=True):
        st.markdown("**3. Graphiques et optimisation**")
        st.caption("Effets principaux, interactions, cube, surface de réponse, profileur et réglage optimal.")
        link(PAGE_GRAPHS, "Ouvrir", ":material/tune:")
    link(SECTION + "90_exemple_laminage.py", "Exemple guidé : laminage de l'acier", ":material/factory:")
    st.markdown("**Au-delà du plan complet**")
    c = st.columns(3)
    with c[0].container(border=True):
        st.markdown("**Factoriel fractionnaire 2ᵏ⁻ᵖ**")
        st.caption("Criblage de nombreux facteurs : générateurs, relation de définition, résolution, alias, analyse des contrastes.")
        link(SECTION + "20_fractionnaire.py", "Ouvrir", ":material/filter_alt:")
    with c[1].container(border=True):
        st.markdown("**Tables de Taguchi**")
        st.caption("L4, L8, L9, L16 : affectation des colonnes, interactions, effets moyens, rapport S/N, ANOVA avec regroupement.")
        link(SECTION + "30_taguchi.py", "Ouvrir", ":material/view_module:")
    with c[2].container(border=True):
        st.markdown("**Surfaces de réponse**")
        st.caption("Composite centré, Box-Behnken, modèle du second degré, isoréponses, point stationnaire, optimisation.")
        link(SECTION + "40_surface_construire.py", "Construire", ":material/blur_on:")
        link(SECTION + "41_surface_analyser.py", "Analyser et optimiser", ":material/landscape:")
