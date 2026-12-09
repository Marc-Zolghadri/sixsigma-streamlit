# titre: Introduction à la SPC
# icone: :material/monitoring:
import numpy as np
import plotly.graph_objects as go
import streamlit as st

from lib.plots import layout
from lib.ui import link, header, ARDOISE, ORANGE, ROUGE, VERT, method

header("Introduction à la maîtrise statistique des procédés (SPC)",
       "Distinguer la variabilité naturelle d'un procédé des causes spéciales qu'il faut identifier et éliminer.")

c1, c2 = st.columns([1.1, 1], gap="large")
with c1:
    st.markdown("""
#### Deux types de variabilité
- **Causes communes** (aléatoires) : nombreuses petites causes toujours présentes. Le procédé est
  **stable / sous contrôle** ; ses résultats sont prévisibles.
- **Causes spéciales** (assignables) : événement identifiable (outil cassé, nouveau lot de matière, réglage).
  Le procédé est **hors contrôle** ; il faut chercher la cause.

#### Le principe d'une carte de contrôle
On trace une statistique (mesure individuelle, moyenne de sous-groupe, proportion de défectueux…) dans l'ordre
chronologique, avec :
- une **ligne centrale** (LC) : la moyenne du procédé ;
- des **limites de contrôle** à ± 3 écarts-types de la statistique (LCS, LCI).

Les limites de contrôle sont calculées **à partir des données du procédé** : ce ne sont **pas** des
limites de spécification (tolérances client).
""")
with c2:
    st.markdown("""
#### Règles de détection usuelles (Western Electric / Nelson)
1. Un point au-delà de ± 3σ.
2. 9 points consécutifs du même côté de la ligne centrale.
3. 6 points consécutifs croissants ou décroissants.
4. 2 points sur 3 au-delà de ± 2σ, du même côté.

#### Quelle carte choisir ?
| Données | Carte |
|---|---|
| Mesures individuelles | I-MR |
| Mesures par sous-groupes (n = 2 à 10) | X̄-R ou X̄-S |
| Proportion de défectueux | p (ou np) |
| Nombre de défauts par unité | u (ou c) |
""")
    link("pages/60_controler/01_cartes_de_controle.py", label="Construire une carte de contrôle",
                 icon=":material/arrow_forward:")

st.subheader("Illustration", divider="orange")
shift = st.toggle("Introduire une cause spéciale (décalage de la moyenne à partir du point 26)", value=True)
rng = np.random.default_rng(3)
x = rng.normal(10, 0.5, 40)
if shift:
    x[25:] += 1.2
mr = np.abs(np.diff(x[:20]))
sig = mr.mean() / 1.128
cl = x[:20].mean()
ucl, lcl = cl + 3 * sig, cl - 3 * sig
out = (x > ucl) | (x < lcl)
fig = go.Figure()
fig.add_scatter(x=np.arange(1, 41), y=x, mode="lines+markers", line=dict(color=ARDOISE),
                marker=dict(color=[ROUGE if o else ARDOISE for o in out], size=[11 if o else 7 for o in out]),
                name="Mesure")
for v, lab, col in [(ucl, "LCS", ROUGE), (cl, "LC", VERT), (lcl, "LCI", ROUGE)]:
    fig.add_hline(y=v, line=dict(color=col, dash="dash" if lab != "LC" else "solid"),
                  annotation_text=f"{lab} = {v:.2f}", annotation_position="right")
layout(fig, "Carte des valeurs individuelles (limites calculées sur les 20 premiers points)", "Ordre de mesure",
       "Mesure", legend=False)
st.plotly_chart(fig, width="stretch")

method("""
Cette section **Fondamentaux · SPC** est prévue pour être enrichie.
Pour ajouter une page : copier le fichier `pages/15_fondamentaux_spc/_modele_page.py`, le renommer
(par exemple `02_regles_de_nelson.py`) et modifier son titre en première ligne. La page apparaît
automatiquement dans le menu, triée par son numéro.
""", "Ajouter une page à cette section")
