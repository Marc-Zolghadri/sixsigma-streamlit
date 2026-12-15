# titre: Factoriel fractionnaire 2ᵏ⁻ᵖ
# icone: :material/filter_alt:
import time

import numpy as np
import pandas as pd
import streamlit as st

from lib import doe, doe_plus as P
from lib.doe_ui import pareto_effects, normal_effects, residual_plots
from lib.doe_plus_ui import (factor_inputs, factor_errors, design_to_table, results_editor, format_anova,
                             design_space_plot, note_simulated)
from lib.ui import header, box, fmt, fmt_p, method, alpha_input

header("Plan factoriel fractionnaire 2ᵏ⁻ᵖ",
       "Étudier beaucoup de facteurs avec une fraction du plan complet : choisir les générateurs, lire la structure "
       "des alias, réaliser les essais et analyser les contrastes.")

KEY = "doe_frac"
PRESETS = [("Angle de butée", doe.QUANTI, 150.0, 170.0, "°"),
           ("Position de l'élastique", doe.QUANTI, 1.0, 3.0, "trou"),
           ("Hauteur du pivot", doe.QUANTI, 16.0, 24.0, "cm"),
           ("Masse de la balle", doe.QUANTI, 10.0, 20.0, "g"),
           ("Type de balle", doe.QUALI, "Mousse", "Caoutchouc", "")]

# ───────────────────────────── 1. Définition du plan ─────────────────────────────
st.subheader("1. Facteurs et fraction", divider="orange")
c1, c2 = st.columns([2, 1], gap="large")
with c1:
    k = int(st.number_input("Nombre de facteurs k", 3, 10, 5, key="ff_k",
                            help="Au-delà de 4 ou 5 facteurs, le plan complet 2ᵏ devient coûteux : on n'en réalise qu'une fraction."))
    st.caption("Pour chaque facteur : son nom, sa **nature** et ses deux niveaux (bas = −1, haut = +1).")
    factors = factor_inputs("ff", k, PRESETS)
with c2:
    p_opts = list(range(1, k - 1))
    p = st.selectbox("Fraction p", p_opts, index=0, key=f"ff_p_{k}",
                     format_func=lambda v: f"p = {v} : 2^{k}−{v} = {2 ** (k - v)} essais (1/{2 ** v} du plan complet)")
    nb = k - p
    defaults = P.DEFAULT_GENS.get((k, p), [])
    st.markdown(f"**Générateurs** des {p} facteur(s) ajouté(s), produits des facteurs de base "
                f"{', '.join(P.LETTERS[:nb])} :")
    words = []
    gcols = st.columns(min(p, 3))
    for i in range(p):
        words.append(gcols[i % len(gcols)].text_input(f"{P.LETTERS[nb + i]} =", defaults[i] if i < len(defaults) else "",
                                                      key=f"ff_gen_{k}_{p}_{i}"))
    resp_txt = st.text_input("Réponse(s) mesurée(s), séparées par des virgules", "Distance", key="ff_resp")
    reps = int(st.number_input("Répétitions du plan", 1, 4, 1, key="ff_reps"))
    nq = sum(not f.numeric for f in factors)
    center = int(st.number_input("Points centraux", 0, 10, 0, key="ff_center", disabled=nq > 0,
                                 help="Possibles seulement si tous les facteurs sont quantitatifs."))
    if nq:
        center = 0
    rnd = st.toggle("Randomiser l'ordre des essais", True, key="ff_rnd")
    seed = int(st.number_input("Graine de randomisation", 1, 10 ** 6, 2026, key="ff_seed"))

responses = [r.strip() for r in resp_txt.split(",") if r.strip()]
errors = factor_errors(factors, responses)
info = None
try:
    info = P.fractional_structure(k, p, words)
    if info["resolution"] < 3:
        errors.append("Avec ces générateurs, deux effets principaux sont confondus (résolution II) : "
                      "choisissez d'autres générateurs.")
except ValueError as e:
    errors.append(str(e))
for e in errors:
    st.error(e)

if info is not None and info["resolution"] >= 3:
    m = st.columns(4)
    m[0].metric("Essais par répétition", 2 ** nb)
    m[1].metric("Total des essais", 2 ** nb * reps + center)
    m[2].metric("Résolution", P.ROMAN.get(info["resolution"], info["resolution"]))
    m[3].metric("Plan complet équivalent", f"{2 ** k} essais")
    st.markdown(f"**Relation de définition** : `I = {' = '.join(P.mask_name(w, k) for w in info['defining'])}`")
    res = info["resolution"]
    if res == 3:
        box("Résolution III : chaque effet principal est confondu avec des interactions d'ordre 2. "
            "Plan de <b>criblage</b> : il repère les facteurs influents en supposant les interactions négligeables.", "info")
    elif res == 4:
        box("Résolution IV : les effets principaux ne sont confondus qu'avec des interactions d'ordre 3 (en général "
            "négligeables), mais les interactions d'ordre 2 sont confondues entre elles.", "info")
    else:
        box(f"Résolution {P.ROMAN.get(res, res)} : effets principaux et interactions d'ordre 2 sont estimés sans être "
            "confondus entre eux (si les interactions d'ordre 3 et plus sont négligeables).", "ok")
    with st.expander("Structure des alias (effets principaux et interactions d'ordre 2)", icon=":material/link:",
                     expanded=True):
        legend = " · ".join(f"**{P.LETTERS[i]}** = {f.name}" for i, f in enumerate(factors))
        st.markdown(legend)
        chains = P.alias_chains(info, 2, 3)
        st.dataframe(pd.DataFrame([{"Contraste": f"ℓ{j + 1}", "Effet estimé (somme des effets confondus)":
                                    P.chain_label(ch, k)} for j, ch in enumerate(chains)]),
                     hide_index=True, width="stretch")
        st.caption("Les effets d'une même ligne sont confondus : le plan n'estime que leur somme. « … » : interactions "
                   "d'ordre 4 et plus. La lettre I est réservée à l'identité.")

b1, b2 = st.columns(2)
gen = b1.button("Générer le plan", type="primary", icon=":material/grid_on:", disabled=bool(errors))
ex = b2.button("Charger l'exemple : catapulte 2⁵⁻¹ (résultats simulés)", icon=":material/sports_baseball:")
if gen:
    d, inf = P.fractional_factorial(k, p, words, reps, center, rnd, seed)
    st.session_state[KEY] = dict(factors=factors, responses=responses, design=d, info=inf,
                                 table=design_to_table(d, factors, responses), id=int(time.time() * 1000),
                                 name=f"Plan 2^({k}−{p}) construit", simulated=False)
if ex:
    exf = [doe.Factor(*PRESETS[i][:1], PRESETS[i][2], PRESETS[i][3], PRESETS[i][4], nature=PRESETS[i][1])
           for i in range(5)]
    d, inf = P.fractional_factorial(5, 1, ["ABCD"], 1, 0, True, 7)
    X = d[[f"x{i + 1}" for i in range(5)]].to_numpy(float)
    rng = np.random.default_rng(11)
    yy = 250 + 35 * X[:, 0] + 50 * X[:, 1] + 6 * X[:, 2] - 15 * X[:, 3] + 2 * X[:, 4] + 10 * X[:, 0] * X[:, 1] \
        + rng.normal(0, 2.5, len(X))
    t = design_to_table(d, exf, ["Distance"])
    t["Distance"] = np.round(yy, 1)
    st.session_state[KEY] = dict(factors=exf, responses=["Distance"], design=d, info=inf, table=t,
                                 id=int(time.time() * 1000), name="Catapulte 2^(5−1), résultats simulés", simulated=True)

plan = st.session_state.get(KEY)
if not plan:
    st.info("Définissez les facteurs et la fraction, puis cliquez sur « Générer le plan ».")
    st.stop()

# ───────────────────────────── 2. Plan en cours ─────────────────────────────
factors, responses, info = plan["factors"], plan["responses"], plan["info"]
k = len(factors)
st.subheader(f"2. Plan en cours : {plan['name']} — {len(plan['table'])} essais", divider="orange")
if plan.get("simulated"):
    note_simulated()
t1, t2, t3 = st.tabs(["Saisie des résultats", "Matrice en unités codées", "Analyse"])

with t1:
    results_editor(plan, "ff", "plan_fractionnaire")

with t2:
    Xc_all = doe.table_to_coded(plan["table"], factors)
    coded = plan["table"][["Ordre std", "Ordre essai"]].copy()
    for i, f in enumerate(factors):
        coded[f"{P.LETTERS[i]} : {f.name}"] = Xc_all[:, i].astype(int)
    st.dataframe(coded.sort_values("Ordre std"), hide_index=True, width="stretch")
    gens = [f"{P.LETTERS[info['nb'] + i]} = {P.mask_name(m, info['nb'])}" for i, m in enumerate(info["masks"])]
    st.caption(f"Facteurs de base : {', '.join(P.LETTERS[:info['nb']])} (plan complet 2^{info['nb']} en ordre standard). "
               f"Colonnes générées : {' ; '.join(gens)} (produit des colonnes correspondantes).")
    if k >= 3:
        st.plotly_chart(design_space_plot(Xc_all, factors), width="stretch")

def run_analysis():
    resp = st.selectbox("Réponse", responses, key="ff_an_resp") if len(responses) > 1 else responses[0]
    table = plan["table"]
    y_all = pd.to_numeric(table[resp], errors="coerce")
    ok = y_all.notna().to_numpy()
    if ok.sum() < len(table):
        st.warning(f"{(~ok).sum()} essai(s) sans réponse : complétez la saisie (ils sont ignorés).")
    Xc = doe.table_to_coded(table, factors)[ok]
    y = y_all[ok].to_numpy(float)
    if len(y) < 3:
        st.info("Saisissez les résultats des essais pour lancer l'analyse.")
        return
    cmask = np.all(np.isclose(Xc, 0), axis=1)
    a1, a2 = st.columns([1, 2.1], gap="large")
    with a1:
        alpha = alpha_input("ff_alpha", 0.05)
        lead = st.radio("Contrastes à estimer", ["Effets principaux et interactions d'ordre 2",
                                                 "Effets principaux seulement"], key="ff_lead")
        chains = P.alias_chains(info, 2 if lead.startswith("Effets principaux et") else 1, 3)
        labels_all = [P.chain_label(ch, k) for ch in chains]
        # un contraste par chaîne ; nombre de contrastes limité par le nombre d'essais distincts
        n_distinct = len(np.unique(np.round(Xc[~cmask], 6), axis=0)) if (~cmask).any() else 0
        chains, labels_all = chains[: max(n_distinct - 1, 1)], labels_all[: max(n_distinct - 1, 1)]
        chosen = st.multiselect("Contrastes du modèle (retirez les contrastes négligeables pour libérer des ddl)",
                                labels_all, default=labels_all, key=f"ff_terms_{plan['id']}_{lead}")
        curv = st.checkbox("Tester la courbure (points centraux)", True, key="ff_curv") if cmask.any() else False
    if not chosen:
        st.warning("Sélectionnez au moins un contraste.")
        return
    sel = [chains[labels_all.index(c)] for c in chosen]
    terms = [P.mask_term(ch["lead"], k) for ch in sel]
    letters = list(P.LETTERS[:k])
    fit = doe.fit_factorial(Xc, y, terms, letters, cmask, with_curvature=bool(curv), alpha=alpha)
    labs = chosen
    pvals = fit.p[1:] if fit.df_resid > 0 else fit.lenth["p"]
    sig = [labs[i] for i in range(len(labs)) if pvals[i] <= alpha]
    with a2:
        m = st.columns(4)
        m[0].metric("Essais analysés", len(y))
        m[1].metric("R²", f"{fit.r2:.1%}" if np.isfinite(fit.r2) else "—")
        m[2].metric("R² ajusté", f"{fit.r2_adj:.1%}" if np.isfinite(fit.r2_adj) else "—")
        m[3].metric("ddl résiduels", fit.df_resid)
        how = f"test t, {fit.df_resid} ddl" if fit.df_resid > 0 else "méthode de Lenth, modèle saturé"
        if sig:
            box(f"Contrastes significatifs au risque α = {alpha} ({how}) : <b>{' ; '.join(sig)}</b>.<br>"
                "Chaque contraste est la <b>somme</b> des effets confondus : on l'attribue en général au terme d'ordre le "
                "plus bas (principe de parcimonie), à confirmer par la connaissance du procédé ou des essais complémentaires.")
        else:
            box(f"Aucun contraste significatif au risque α = {alpha} ({how}).", "info")
        st.markdown(" · ".join(f"**{P.LETTERS[i]}** = {f.label()}" for i, f in enumerate(factors)))
        tab = pd.DataFrame({"Contraste": ["Constante"] + labs, "Effet": [""] + [fmt(v) for v in fit.effects],
                            "Coefficient": [fmt(v) for v in fit.coef]})
        if fit.df_resid > 0:
            tab["Erreur type"] = [fmt(v) for v in fit.se]
            tab["t"] = [fmt(v, 3) for v in fit.t]
            tab["p-value"] = [fmt_p(v) for v in fit.p]
        else:
            tab["t (Lenth)"] = [""] + [fmt(v, 3) for v in fit.lenth["t"]]
            tab["p (Lenth)"] = [""] + [fmt_p(v) for v in fit.lenth["p"]]
        tab["Significatif"] = [""] + ["oui" if v <= alpha else "" for v in pvals]
        st.dataframe(tab, hide_index=True, width="stretch")
    g1, g2, g3, g4 = st.tabs(["Pareto", "Diagrammes normaux", "ANOVA", "Résidus"])
    with g1:
        fig, _ = pareto_effects(fit, alpha, labels=labs)
        st.plotly_chart(fig, width="stretch")
    with g2:
        c1, c2 = st.columns(2)
        c1.plotly_chart(normal_effects(fit, alpha, False, labels=labs), width="stretch")
        c2.plotly_chart(normal_effects(fit, alpha, True, labels=labs), width="stretch")
        if fit.lenth:
            st.caption(f"Lenth : PSE = {fmt(fit.lenth['pse'])}, marge d'erreur ME = {fmt(fit.lenth['me'])}. "
                       "Un contraste dont |effet| > ME est jugé actif.")
    with g3:
        rename = {doe.term_name(t, letters): lab for t, lab in zip(terms, labs)}
        st.dataframe(format_anova(fit.anova, rename), hide_index=True, width="stretch")
        if fit.df_resid == 0:
            st.caption("Aucun degré de liberté résiduel : retirez les contrastes négligeables pour obtenir les tests F.")
    with g4:
        residual_plots(fit, table["Ordre essai"].to_numpy()[ok] if "Ordre essai" in table else None)
        if fit.df_resid == 0:
            st.caption("Modèle saturé : les résidus sont nuls.")


with t3:
    run_analysis()

method(r"""
- **Fraction 2ᵏ⁻ᵖ** : on construit le plan complet des k − p **facteurs de base**, puis chaque facteur ajouté est le
  produit de facteurs de base (son **générateur**, par exemple E = ABCD).
- **Relation de définition** : I = mots des générateurs (ici I = ABCDE) et tous leurs produits. Un effet est
  **confondu** (alias) avec son produit par chaque mot : avec I = ABCDE, A = BCDE, AB = CDE…
- **Résolution** : longueur du plus court mot de la relation de définition. III : effets principaux confondus avec des
  interactions d'ordre 2 ; IV : effets principaux libres, interactions d'ordre 2 confondues entre elles ;
  V : effets principaux et interactions d'ordre 2 libres.
- **Analyse** : chaque contraste estime la **somme** des effets d'une chaîne d'alias. On l'attribue au terme le plus simple
  (parcimonie, hérédité : une interaction n'est en général active que si un de ses facteurs l'est). En cas de doute, un
  **plan complémentaire** (fold-over) lève l'ambiguïté.
- Les générateurs proposés par défaut donnent la résolution maximale possible pour le couple (k, p).
""")
