# titre: Factoriel complet · 2. Analyser
# icone: :material/analytics:
import numpy as np
import pandas as pd
import streamlit as st

from lib import doe
from lib.doe_ui import plan_source, pareto_effects, normal_effects, residual_plots, PAGE_GRAPHS
from lib.ui import header, box, fmt, fmt_p, link, method, alpha_input

header("Plan factoriel complet 2ᵏ — 2. Analyser",
       "Estimer les effets et les interactions, tester leur significativité et construire le modèle de la réponse.")

left, right = st.columns([1, 2.1], gap="large")
with left:
    src = plan_source("fa")
    if src is None:
        st.stop()
    factors, y, Xc, center = src["factors"], src["y"], src["Xc"], src["center"]
    k = len(factors)
    names = [f.name for f in factors]
    st.subheader("Modèle", divider="orange")
    alpha = alpha_input("fa_alpha", 0.05)
    order = st.slider("Ordre maximal des interactions", 1, k, min(k, 3), key=f"fa_order_{k}")
    cand = doe.all_terms(k, order)
    labels = [doe.term_name(t, names) for t in cand]
    chosen = st.multiselect("Termes du modèle (retirez les termes non significatifs pour simplifier)", labels,
                            default=labels, key=f"fa_terms_{k}_{order}_{src['name']}")
    terms = [cand[labels.index(c)] for c in chosen]
    curv = st.checkbox("Tester la courbure (points centraux)", True, key="fa_curv",
                       disabled=not center.any()) if center.any() else False
    if not terms:
        st.warning("Sélectionnez au moins un terme.")
        st.stop()
    # Hiérarchie
    missing = sorted({doe.term_name(sub, names) for t in terms for r in range(1, len(t))
                      for sub in __import__("itertools").combinations(t, r) if sub not in terms})
    if missing:
        st.caption(f"Remarque : modèle non hiérarchique (absents : {', '.join(missing)}). "
                   "On conserve en général les effets principaux qui composent une interaction retenue.")

fit = doe.fit_factorial(Xc, y, terms, names, center, with_curvature=bool(curv), alpha=alpha)
st.session_state["doe_model"] = dict(fit=fit, factors=factors, yname=src["response"], Xc=Xc, y=y, center=center,
                                     alpha=alpha, name=src["name"])
lab = fit.term_labels
if fit.df_resid > 0:
    pvals = fit.p[1:]
    method_txt = f"test t, {fit.df_resid} ddl résiduels"
else:
    pvals = fit.lenth["p"]
    method_txt = "méthode de Lenth, plan non répété"
sig = [lab[i] for i in range(len(lab)) if pvals[i] <= alpha]

with right:
    m = st.columns(5)
    m[0].metric("Essais", len(y))
    m[1].metric("R²", f"{fit.r2:.1%}" if np.isfinite(fit.r2) else "—")
    m[2].metric("R² ajusté", f"{fit.r2_adj:.1%}" if np.isfinite(fit.r2_adj) else "—")
    m[3].metric("R² prédit", f"{fit.r2_pred:.1%}" if np.isfinite(fit.r2_pred) else "—")
    m[4].metric("Écart-type résiduel s", fmt(fit.s) if np.isfinite(fit.s) else "—")
    if sig:
        box(f"Termes significatifs au risque α = {alpha} ({method_txt}) : <b>{', '.join(sig)}</b>.")
    else:
        box(f"Aucun terme significatif au risque α = {alpha} ({method_txt}).", "info")
    if fit.curvature is not None:
        pc = fit.anova.set_index("Source").loc["Courbure (points centraux)", "p-value"] if fit.df_resid > 0 else np.nan
        if np.isfinite(pc) and pc <= alpha:
            box(f"<b>Courbure significative</b> (p = {fmt_p(pc)}) : la réponse au centre ({fmt(y[center].mean())}) "
                f"s'écarte de la moyenne des sommets ({fmt(y[~center].mean())}). Un modèle linéaire ne suffit pas : "
                "un plan pour surface de réponse sera nécessaire.")
        elif np.isfinite(pc):
            st.caption(f"Courbure non significative (p = {fmt_p(pc)}) : le modèle linéaire avec interactions est adapté.")
    if fit.lof:
        st.caption(f"Manque d'ajustement : F = {fit.lof['F']:.3f}, p = {fmt_p(fit.lof['p'])}"
                   + (" → le modèle n'explique pas toute la structure des données." if fit.lof["p"] <= alpha else " → pas de défaut d'ajustement."))
    if fit.df_resid == 0:
        st.caption("Plan non répété et modèle complet : aucun degré de liberté pour l'erreur. La significativité est jugée "
                   "par la méthode de Lenth. Retirez les termes négligeables pour obtenir un test t classique.")

    t1, t2, t3, t4 = st.tabs(["Effets", "ANOVA", "Modèle", "Résidus"])
    with t1:
        tab = pd.DataFrame({"Terme": ["Constante"] + lab, "Effet": [""] + [fmt(v) for v in fit.effects],
                            "Coefficient": [fmt(v) for v in fit.coef]})
        if fit.df_resid > 0:
            tab["Erreur type"] = [fmt(v) for v in fit.se]
            tab["t"] = [fmt(v, 3) for v in fit.t]
            tab["p-value"] = [fmt_p(v) for v in fit.p]
        else:
            tab["t (Lenth)"] = [""] + [fmt(v, 3) for v in fit.lenth["t"]]
            tab["p (Lenth)"] = [""] + [fmt_p(v) for v in fit.lenth["p"]]
        tab["Significatif"] = [""] + ["oui" if p <= alpha else "" for p in pvals]
        st.dataframe(tab, hide_index=True, width="stretch")
        fig, crit = pareto_effects(fit, alpha)
        st.plotly_chart(fig, width="stretch")
        c1, c2 = st.columns(2)
        c1.plotly_chart(normal_effects(fit, alpha, False), width="stretch")
        c2.plotly_chart(normal_effects(fit, alpha, True), width="stretch")
        if fit.lenth:
            st.caption(f"Lenth : pseudo-erreur type PSE = {fmt(fit.lenth['pse'])}, marge d'erreur ME = {fmt(fit.lenth['me'])}, "
                       f"marge simultanée SME = {fmt(fit.lenth['sme'])}. Un effet dont |effet| > ME est jugé actif.")
    with t2:
        an = fit.anova.copy()
        for c in ["SC", "CM", "F"]:
            if c in an:
                an[c] = an[c].map(lambda v: "" if pd.isna(v) else fmt(v))
        if "p-value" in an:
            an["p-value"] = an["p-value"].map(lambda v: "" if pd.isna(v) else fmt_p(v))
        st.dataframe(an, hide_index=True, width="stretch")
        if fit.df_resid == 0:
            st.caption("Pas de degré de liberté résiduel : F et p-values ne peuvent pas être calculés (voir Lenth).")
    with t3:
        coded = {(): fit.coef[0], **{t: c for t, c in zip(fit.terms, fit.coef[1:])}}
        st.markdown("**Modèle en unités codées** (facteurs entre −1 et +1)")
        st.code(doe.equation_text(coded, names, src["response"]), language=None)
        st.markdown("**Modèle en unités réelles**")
        real_names = [f.name if f.numeric else f"{f.name}[{f.low}=−1 ; {f.high}=+1]" for f in factors]
        st.code(doe.equation_text(doe.uncoded_equation(fit, factors), real_names, src["response"]), language=None)
        if not all(f.numeric for f in factors):
            st.caption("Les facteurs qualitatifs restent codés : −1 pour le premier niveau, +1 pour le second.")
        if fit.curvature is not None:
            st.caption(f"Terme de courbure (points centraux) : {fmt(fit.curvature)} — il n'est pas inclus dans l'équation.")
        st.caption("Dans un plan 2ᵏ orthogonal, chaque coefficient vaut la moitié de l'effet correspondant ; "
                   "retirer un terme ne modifie pas les autres coefficients.")
    with t4:
        residual_plots(fit, src["table"]["Ordre essai"].to_numpy() if "Ordre essai" in src["table"] else None)
        if fit.df_resid == 0:
            st.caption("Modèle saturé : les résidus sont nuls. Simplifiez le modèle pour analyser les résidus.")

    link(PAGE_GRAPHS, "3. Graphiques et optimisation de ce modèle", ":material/arrow_forward:")

method(r"""
- **Effet** d'un terme : $E = \bar y_{+} - \bar y_{-}$ (moyenne des essais où la colonne du terme vaut + moins moyenne où elle vaut −).
- **Coefficient** : $b = E/2$ ; modèle $\hat y = b_0 + \sum b_i x_i + \sum b_{ij} x_i x_j + \dots$ en unités codées.
- **Significativité** : avec des répétitions ou des points centraux, test $t = b / SE(b)$ ; sans répétition et avec un modèle
  complet, **méthode de Lenth** : $s_0 = 1{,}5\,\mathrm{médiane}|E|$, $PSE = 1{,}5\,\mathrm{médiane}\{|E| : |E| < 2{,}5\,s_0\}$.
- **Courbure** : comparaison de la moyenne des points centraux à la moyenne des sommets (1 ddl).
- **R² prédit** : calculé par validation croisée (PRESS) ; s'il est très inférieur au R², le modèle est sur-ajusté.
- **Principe de hiérarchie** : si une interaction est conservée, on conserve ses effets principaux.
""")
