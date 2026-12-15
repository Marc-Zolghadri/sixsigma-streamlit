# titre: Charte de projet
# icone: :material/assignment:
import datetime as dt

import streamlit as st

import io

import pandas as pd

from lib.data import read_sheets
from lib.ui import header, box

header("Charte de projet", "Cadrer le projet Six Sigma sur une page : problème, objectif, périmètre, équipe, planning.")

c1, c2 = st.columns(2, gap="large")
with c1:
    titre = st.text_input("Titre du projet", "Réduire le temps de réparation des pannes", key="ch_titre")
    pb = st.text_area("Énoncé du problème (quoi, où, depuis quand, combien ?)",
                      "Le temps moyen de réparation est de 5,3 h alors que l'engagement client est de 4 h.", key="ch_pb")
    obj = st.text_area("Objectif mesurable (SMART)", "Ramener le temps moyen de réparation sous 4 h d'ici juin.",
                       key="ch_obj")
    y = st.text_input("Indicateur(s) Y du projet", "Temps de réparation (h)", key="ch_y")
    enjeu = st.text_area("Enjeux / gains attendus", "", key="ch_enjeu")
with c2:
    dans = st.text_area("Dans le périmètre", "", key="ch_in")
    hors = st.text_area("Hors périmètre", "", key="ch_out")
    equipe = st.text_area("Équipe (rôle : nom)", "Sponsor : \nPilote (Black/Green Belt) : \nMembres : ", key="ch_team")
    st.markdown("**Jalons DMAIC**")
    today = dt.date.today()
    dates = {}
    cols = st.columns(5)
    for i, (k, lab) in enumerate([("D", "Définir"), ("M", "Mesurer"), ("A", "Analyser"), ("I", "Améliorer"), ("C", "Contrôler")]):
        dates[k] = cols[i].date_input(lab, today + dt.timedelta(weeks=3 * (i + 1)), key=f"ch_{k}", format="DD/MM/YYYY")

md = f"""# Charte de projet — {titre}

## Problème
{pb}

## Objectif
{obj}

**Indicateur(s) Y :** {y}

## Enjeux / gains attendus
{enjeu or '—'}

## Périmètre
- **Dans le périmètre :** {dans or '—'}
- **Hors périmètre :** {hors or '—'}

## Équipe
{equipe}

## Jalons
| Étape | Date cible |
|---|---|
""" + "\n".join(f"| {lab} | {dates[k].strftime('%d/%m/%Y')} |" for k, lab in
               [("D", "Définir"), ("M", "Mesurer"), ("A", "Analyser"), ("I", "Améliorer"), ("C", "Contrôler")])

st.divider()
c1, c2 = st.columns(2)
c1.download_button("Télécharger la charte (Markdown)", md.encode("utf-8"), "charte_projet.md", "text/markdown",
                   icon=":material/download:", type="primary")
tpl = read_sheets("ISAE-Supmeca-MZ-Project Charter Template")
if tpl:
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as w:
        for name, d in tpl.items():
            d.to_excel(w, sheet_name=name[:31], index=False)
    c2.download_button("Télécharger le modèle Excel du cours", buf.getvalue(), "ISAE-Supmeca-MZ-Charte de projet.xlsx",
                       icon=":material/table_view:")
with st.expander("Aperçu", icon=":material/visibility:"):
    st.markdown(md)
box("Les informations saisies restent dans votre navigateur le temps de la session : pensez à télécharger la charte.", "info")
