import streamlit as st

from lib.ui import link, header, box, ORANGE

header("Six Sigma · Outils statistiques",
       "Plateforme pédagogique ISAE-Supméca : calculateurs et analyses en ligne, organisés selon la démarche DMAIC. "
       "Aucun logiciel à installer.")

P = "pages/"
SECTIONS = [
    ("F", "Fondamentaux", "Lois de probabilité, échantillonnage, logique des tests, SPC.", [
        ("Calculateur de distribution", P + "10_fondamentaux/01_calculateur_distribution.py"),
        ("Générateur de distribution", P + "10_fondamentaux/02_generateur_distribution.py"),
        ("Échantillonnage de la moyenne", P + "10_fondamentaux/03_echantillonnage_moyenne.py"),
        ("Échantillonnage de la proportion", P + "10_fondamentaux/04_echantillonnage_proportion.py"),
        ("Hypothèses et p-value", P + "10_fondamentaux/05_hypotheses_pvalue.py"),
        ("Choisir un test", P + "10_fondamentaux/06_choisir_un_test.py"),
        ("Introduction à la SPC", P + "15_fondamentaux_spc/01_introduction_spc.py"),
    ]),
    ("D", "Définir", "Cadrer le problème et prioriser.", [
        ("Charte de projet", P + "20_definir/01_charte_de_projet.py"),
        ("Diagramme de Pareto", P + "20_definir/02_pareto.py"),
    ]),
    ("M", "Mesurer", "Décrire les données, valider la mesure, évaluer la capabilité.", [
        ("Statistiques descriptives", P + "30_mesurer/01_statistiques_descriptives.py"),
        ("Capabilité", P + "30_mesurer/02_capabilite.py"),
        ("Niveaux sigma, Z ↔ PPM", P + "30_mesurer/03_niveaux_sigma.py"),
        ("Gage R&R croisé", P + "30_mesurer/04_gage_rr.py"),
    ]),
    ("A", "Analyser", "Intervalles de confiance et tests d'hypothèse.", [
        ("Graphiques", P + "40_analyser/20_graphiques.py"),
        ("Identifier la distribution", P + "40_analyser/21_identification_distribution.py"),
        ("Intervalles de confiance", P + "40_analyser/01_ic_une_moyenne.py"),
        ("Taille d'échantillon", P + "40_analyser/06_taille_echantillon.py"),
        ("Tests d'hypothèse", P + "40_analyser/11_test_une_moyenne.py"),
        ("ANOVA", P + "40_analyser/22_anova.py"),
        ("Corrélation et régression", P + "40_analyser/23_correlation_regression.py"),
    ]),
    ("I", "Innover / Améliorer", "Tester des solutions et réduire les risques.", [
        ("Plans d'expériences", P + "65_plans_experiences/01_introduction.py"),
        ("AMDE", P + "50_ameliorer/02_amde.py"),
    ]),
    ("C", "Contrôler", "Pérenniser les gains par la SPC.", [
        ("Cartes de contrôle", P + "60_controler/01_cartes_de_controle.py"),
    ]),
    ("X", "Plans d'expériences", "Plans factoriels complets 2ᵏ : construire, analyser, optimiser.", [
        ("Introduction", P + "65_plans_experiences/01_introduction.py"),
        ("1. Construire le plan", P + "65_plans_experiences/10_factoriel_construire.py"),
        ("2. Analyser", P + "65_plans_experiences/11_factoriel_analyser.py"),
        ("3. Graphiques et optimisation", P + "65_plans_experiences/12_factoriel_graphiques.py"),
        ("Exemple guidé : laminage", P + "65_plans_experiences/90_exemple_laminage.py"),
    ]),
]

cols = st.columns(3, gap="medium")
for i, (letter, name, desc, links) in enumerate(SECTIONS):
    with cols[i % 3].container(border=True):
        st.markdown(f"<span class='ss-letter'>{letter}</span> <b style='font-size:1.15rem'>{name}</b>",
                    unsafe_allow_html=True)
        st.caption(desc)
        for lab, page in links:
            link(page, label=lab, icon=":material/chevron_right:")

st.write("")
c1, c2 = st.columns(2)
with c1:
    box("<b>Vos données ou celles du cours.</b> Chaque outil accepte les 40 jeux de données du cours, "
        "un fichier CSV/Excel importé, ou des valeurs collées. Les calculs sont faits sur le serveur et "
        "les fichiers importés ne sont pas conservés.", "info")
with c2:
    box("<b>Usage pédagogique.</b> Avant toute décision sur un procédé réel, vérifiez les conditions "
        "d'application des tests (indépendance, normalité, stabilité du procédé).", "info")
link(P + "90_ressources/01_jeux_de_donnees.py", label="Parcourir les jeux de données",
             icon=":material/dataset:")
