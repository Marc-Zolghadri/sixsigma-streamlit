# titre: Nouvelle page SPC
# icone: :material/article:
#
# ─────────────────────────────────────────────────────────────────────────
# MODÈLE DE PAGE — ce fichier commence par « _ » : il n'apparaît PAS dans le menu.
#
# Pour créer une page :
#   1. Copiez ce fichier dans le même dossier, par exemple : 02_regles_de_nelson.py
#      (le numéro fixe l'ordre dans le menu ; pas de « _ » au début du nom).
#   2. Modifiez la ligne « # titre: » ci-dessus (nom affiché dans le menu).
#   3. Choisissez une icône sur https://fonts.google.com/icons (ex. :material/timeline:).
#   4. Écrivez le contenu ci-dessous, puis envoyez le fichier sur GitHub :
#      le site se met à jour automatiquement.
# ─────────────────────────────────────────────────────────────────────────
import streamlit as st

from lib.ui import header, box, method

header("Titre de la page", "Phrase d'introduction qui dit à quoi sert la page.")

st.markdown("""
#### Une partie
Texte en **Markdown** : listes, tableaux, formules $\\bar x \\pm 3\\sigma/\\sqrt{n}$…
""")

box("Un encadré orange pour un point important.")
box("Un encadré gris pour une remarque.", "info")

method("""
Détails, formules ou références, repliés par défaut.
""")
