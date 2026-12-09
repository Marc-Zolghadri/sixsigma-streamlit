# titre: Choisir un test
# icone: :material/account_tree:
import streamlit as st

from lib.ui import link, header, box

header("Choisir un test", "Répondez aux questions : le test adapté et le lien vers le calculateur s'affichent.")

A = "pages/40_analyser/"
TESTS = {
    "t1": ("Test t à un échantillon", A + "11_test_une_moyenne.py"),
    "w1": ("Test des rangs signés de Wilcoxon / test du signe (médiane)", A + "11_test_une_moyenne.py"),
    "t2": ("Test t à deux échantillons (Welch ou variances égales)", A + "13_test_deux_moyennes.py"),
    "tp": ("Test t apparié", A + "13_test_deux_moyennes.py"),
    "mw": ("Test de Mann-Whitney (Wilcoxon rangs)", A + "13_test_deux_moyennes.py"),
    "wp": ("Test des rangs signés de Wilcoxon sur les différences", A + "13_test_deux_moyennes.py"),
    "an": ("ANOVA à un facteur (ou ANOVA de Welch)", A + "22_anova.py"),
    "kw": ("Test de Kruskal-Wallis", A + "22_anova.py"),
    "v1": ("Test du khi-deux sur une variance", A + "15_test_deux_variances.py"),
    "v2": ("Test F (normalité) ou test de Levene / Brown-Forsythe", A + "15_test_deux_variances.py"),
    "vk": ("Test de Bartlett (normalité) ou de Levene", A + "22_anova.py"),
    "p1": ("Test sur une proportion (binomial exact ou z)", A + "12_test_une_proportion.py"),
    "p2": ("Test sur deux proportions (z ou exact de Fisher)", A + "14_test_deux_proportions.py"),
    "chi": ("Test du khi-deux d'indépendance (tableau de contingence)", A + "14_test_deux_proportions.py"),
    "cor": ("Corrélation de Pearson / régression linéaire", A + "23_correlation_regression.py"),
    "norm": ("Test de normalité (Shapiro-Wilk, Anderson-Darling)", A + "21_normalite.py"),
}

c1, c2 = st.columns([1, 1.3], gap="large")
with c1:
    obj = st.radio("1. Que voulez-vous faire ?", [
        "Comparer une position (moyenne / médiane)",
        "Comparer une dispersion (variance)",
        "Comparer des proportions (données oui/non)",
        "Étudier la relation entre deux variables continues",
        "Vérifier si des données suivent une loi normale",
    ], key="ct_obj")
    res = None
    if obj.startswith("Comparer une position"):
        k = st.radio("2. Combien de groupes ?", ["Un groupe vs une valeur cible", "Deux groupes", "Trois groupes ou plus"],
                     key="ct_k")
        norm = st.radio("3. Les données sont-elles approximativement normales (ou n ≥ 30 par groupe) ?",
                        ["Oui", "Non"], horizontal=True, key="ct_norm")
        if k.startswith("Un"):
            res = ["t1"] if norm == "Oui" else ["w1"]
        elif k == "Deux groupes":
            pair = st.radio("4. Les mesures sont-elles appariées (mêmes unités mesurées deux fois) ?",
                            ["Non, groupes indépendants", "Oui, appariées"], key="ct_pair")
            if pair.startswith("Oui"):
                res = ["tp"] if norm == "Oui" else ["wp"]
            else:
                res = ["t2"] if norm == "Oui" else ["mw"]
        else:
            res = ["an"] if norm == "Oui" else ["kw"]
        if norm == "Oui" and "Un" not in k:
            res = res + ["v2" if k == "Deux groupes" else "vk"]
    elif obj.startswith("Comparer une dispersion"):
        k = st.radio("2. Combien de groupes ?", ["Un groupe vs une valeur cible", "Deux groupes", "Trois groupes ou plus"],
                     key="ct_kv")
        res = ["v1"] if k.startswith("Un") else (["v2"] if k == "Deux groupes" else ["vk"])
    elif obj.startswith("Comparer des proportions"):
        k = st.radio("2. Combien de groupes ?", ["Un groupe vs une proportion cible", "Deux groupes",
                                                  "Plusieurs groupes / plusieurs catégories"], key="ct_kp")
        res = ["p1"] if k.startswith("Un") else (["p2"] if k == "Deux groupes" else ["chi"])
    elif obj.startswith("Étudier"):
        res = ["cor"]
    else:
        res = ["norm"]

with c2:
    st.subheader("Test recommandé", divider="orange")
    for i, key in enumerate(res):
        name, page = TESTS[key]
        if i == 0:
            box(f"<b style='font-size:1.15rem'>{name}</b>")
            link(page, label="Ouvrir le calculateur", icon=":material/arrow_forward:")
        else:
            st.markdown(f"**Vérifier aussi :** {name}")
            link(page, label="Ouvrir", icon=":material/arrow_forward:")
    link(A + "21_normalite.py", label="Vérifier la normalité de mes données", icon=":material/insights:")
    st.caption("Ce guide donne le cas usuel. Vérifiez toujours les conditions d'application : indépendance des "
               "observations, normalité (ou grand échantillon), données appariées ou non.")
