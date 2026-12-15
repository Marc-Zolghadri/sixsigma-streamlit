# titre: Surfaces de réponse · 2. Analyser et optimiser
# icone: :material/landscape:
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from lib import doe, doe_plus as P
from lib.data import table_input, numeric_columns
from lib.doe_ui import residual_plots
from lib.doe_plus_ui import format_anova, contour_figure, note_simulated, catapult_rsm_example, PAGE_RSM_BUILD
from lib.ui import header, box, fmt, fmt_p, link, method, alpha_input, ORANGE

header("Surfaces de réponse — 2. Analyser et optimiser",
       "Ajuster un modèle du second degré, tracer les courbes d'isoréponse, localiser le point stationnaire et "
       "chercher le meilleur réglage.")

KEY = "doe_rsm"
SRC_PLAN, SRC_EX, SRC_FILE = "Plan construit (étape 1)", "Exemple : catapulte (résultats simulés)", "Fichier ou jeu du cours"


left, right = st.columns([1, 2.1], gap="large")
with left:
    opts = ([SRC_PLAN] if KEY in st.session_state else []) + [SRC_EX, SRC_FILE]
    src = st.radio("Plan à analyser", opts, key="ra_src")
    simulated = False
    if src == SRC_PLAN:
        plan = st.session_state[KEY]
        table, factors = plan["table"], plan["factors"]
        resp = st.selectbox("Réponse", plan["responses"], key="ra_resp") if len(plan["responses"]) > 1 \
            else plan["responses"][0]
        name, simulated = plan["name"], plan.get("simulated", False)
    elif src == SRC_EX:
        ex = catapult_rsm_example()
        table, factors, resp, name, simulated = ex["table"], ex["factors"], "Distance", SRC_EX, True
    else:
        df, fname = table_input("ra_tbl", None)
        if df is None:
            st.stop()
        cols = list(df.columns)
        ncols = numeric_columns(df, 3)
        skip = {"ordre std", "ordre essai", "point central", "bloc", "type", "stdorder", "runorder", "essai"}
        guess = [c for c in ncols if c.lower() not in skip]
        fcols = st.multiselect("Colonnes des facteurs (quantitatifs)", ncols, default=guess[:-1], key="ra_fcols")
        rc = [c for c in ncols if c not in fcols]
        if not fcols or not rc:
            st.info("Choisissez au moins deux facteurs et une colonne de réponse.")
            st.stop()
        resp = st.selectbox("Colonne de la réponse", rc, index=len(rc) - 1, key="ra_rcol")
        table = df[fcols + [resp]].apply(pd.to_numeric, errors="coerce")
        st.caption("Codage : centre u₀ et demi-étendue Δu de chaque facteur (x = (u − u₀)/Δu). Par défaut, le niveau bas "
                   "et le niveau haut sont le 2ᵉ plus petit et le 2ᵉ plus grand niveau distinct s'il y en a 5 (composite "
                   "centré), sinon le minimum et le maximum.")
        rows = []
        for c in fcols:
            lv = np.unique(table[c].dropna().to_numpy(float))
            lo, hi = (lv[1], lv[-2]) if len(lv) == 5 else (lv.min(), lv.max())
            rows.append(dict(Facteur=c, Bas=float(lo), Haut=float(hi)))
        cod = st.data_editor(pd.DataFrame(rows), hide_index=True, disabled=["Facteur"], key=f"ra_cod_{'|'.join(fcols)}")
        factors = [doe.Factor(r.Facteur, float(r.Bas), float(r.Haut), nature=doe.QUANTI) for r in cod.itertuples()]
        name = fname
    if not all(f.numeric for f in factors):
        st.error("Les facteurs d'une surface de réponse doivent être quantitatifs.")
        st.stop()
    y_all = pd.to_numeric(table[resp], errors="coerce")
    ok = y_all.notna().to_numpy()
    if ok.sum() < len(table):
        st.warning(f"{(~ok).sum()} essai(s) sans réponse sont ignorés.")
    Xc = doe.table_to_coded(table, factors)[ok]
    y = y_all[ok].to_numpy(float)
    k = len(factors)
    names = [f.name for f in factors]

    st.subheader("Modèle", divider="orange")
    alpha = alpha_input("ra_alpha", 0.05)
    nlev = [len(np.unique(np.round(Xc[:, i], 6))) for i in range(k)]
    kinds = {"Quadratique complet": "quad", "Linéaire + interactions": "inter", "Linéaire": "lin"}
    mk = st.radio("Type de modèle", list(kinds), key="ra_kind")
    cand = P.rsm_terms(k, kinds[mk])
    cand = [t for t in cand if not (len(t) == 2 and t[0] == t[1] and nlev[t[0]] < 3)]
    labels = [P.rsm_label(t, names) for t in cand]
    chosen = st.multiselect("Termes du modèle (retirez les termes non significatifs pour simplifier)", labels,
                            default=labels, key=f"ra_terms_{name}_{mk}_{k}")
    terms = [cand[labels.index(c)] for c in chosen]

if len(y) < 3:
    st.info("Saisissez les résultats des essais pour lancer l'analyse.")
    st.stop()
if not terms:
    st.warning("Sélectionnez au moins un terme.")
    st.stop()
if len(y) < len(terms) + 1:
    st.error(f"Trop peu d'essais ({len(y)}) pour estimer {len(terms) + 1} coefficients.")
    st.stop()

fit = doe.fit_factorial(Xc, y, terms, names, None, with_curvature=False, alpha=alpha)
labs = [P.rsm_label(t, names) for t in terms]
rename = {doe.term_name(t, names): lab for t, lab in zip(terms, labs)}

with right:
    if simulated:
        note_simulated()
    st.caption(f"Plan : **{name}** · réponse : **{resp}** · {len(y)} essais")
    m = st.columns(5)
    m[0].metric("R²", f"{fit.r2:.1%}" if np.isfinite(fit.r2) else "—")
    m[1].metric("R² ajusté", f"{fit.r2_adj:.1%}" if np.isfinite(fit.r2_adj) else "—")
    m[2].metric("R² prédit", f"{fit.r2_pred:.1%}" if np.isfinite(fit.r2_pred) else "—")
    m[3].metric("Écart-type résiduel s", fmt(fit.s) if np.isfinite(fit.s) else "—")
    m[4].metric("ddl résiduels", fit.df_resid)
    if fit.df_resid > 0:
        sig = [labs[i] for i in range(len(labs)) if fit.p[i + 1] <= alpha]
        box(f"Termes significatifs au risque α = {alpha} : <b>{', '.join(sig) or 'aucun'}</b>.", "" if sig else "info")
        if fit.lof:
            if fit.lof["p"] <= alpha:
                box(f"<b>Manque d'ajustement significatif</b> (F = {fit.lof['F']:.3f}, p = {fmt_p(fit.lof['p'])}) : "
                    "le modèle ne décrit pas toute la structure de la réponse dans le domaine.")
            else:
                st.caption(f"Manque d'ajustement non significatif (F = {fit.lof['F']:.3f}, p = {fmt_p(fit.lof['p'])}) : "
                           "rien n'indique que le modèle soit inadapté.")
    else:
        st.warning("Aucun degré de liberté résiduel : ajoutez des points au centre ou simplifiez le modèle.")

    tabs = st.tabs(["Coefficients", "ANOVA", "Isoréponses et surface", "Optimisation", "Résidus"])
    with tabs[0]:
        tab = pd.DataFrame({"Terme": ["Constante"] + labs, "Coefficient (codé)": [fmt(v) for v in fit.coef]})
        if fit.df_resid > 0:
            tab["Erreur type"] = [fmt(v) for v in fit.se]
            tab["t"] = [fmt(v, 3) for v in fit.t]
            tab["p-value"] = [fmt_p(v) for v in fit.p]
            tab["Significatif"] = [""] + ["oui" if v <= alpha else "" for v in fit.p[1:]]
        st.dataframe(tab, hide_index=True, width="stretch")
        coded = {(): fit.coef[0], **{t: c for t, c in zip(fit.terms, fit.coef[1:])}}
        st.markdown("**Modèle en unités codées** (−1 = niveau bas, +1 = niveau haut)")
        st.code(P.equation_text(coded, names, resp), language=None)
        st.markdown("**Modèle en unités réelles**")
        st.code(P.equation_text(P.real_equation(fit, factors), names, resp), language=None)
    with tabs[1]:
        st.dataframe(format_anova(fit.anova, rename), hide_index=True, width="stretch")
        st.caption("Sommes des carrés de type III : chaque terme est testé en présence de tous les autres. Le plan composite "
                   "n'étant pas orthogonal pour les termes carrés, retirer un terme modifie légèrement les autres coefficients.")

    lo_c = Xc.min(axis=0)
    hi_c = Xc.max(axis=0)

    def slider_coded(i, key, label=""):
        f = factors[i]
        a, b = float(f.to_real(lo_c[i])), float(f.to_real(hi_c[i]))
        v = st.slider(f"{f.label()}{label}", a, b, float(f.center), (b - a) / 100, key=key)
        return (v - f.center) / f.half

    with tabs[2]:
        stat = P.stationary_point(fit, k) if any(len(t) == 2 and t[0] == t[1] for t in fit.terms) else None
        c1, c2 = st.columns([1, 2.3], gap="large")
        with c1:
            ia = names.index(st.selectbox("Axe horizontal", names, index=0, key="ra_ca"))
            ib = names.index(st.selectbox("Axe vertical", [n for n in names if n != names[ia]], index=0, key="ra_cb"))
            fixed = np.zeros(k)
            for i in range(k):
                if i not in (ia, ib):
                    fixed[i] = slider_coded(i, f"ra_fix_{i}", " (fixé)")
            rep = st.radio("Représentation", ["Courbes d'isoréponse", "Surface 3D"], key="ra_rep")
        with c2:
            n = 61
            ga = np.linspace(lo_c[ia], hi_c[ia], n)
            gb = np.linspace(lo_c[ib], hi_c[ib], n)
            A, B = np.meshgrid(ga, gb)
            X = np.tile(fixed, (n * n, 1))
            X[:, ia], X[:, ib] = A.ravel(), B.ravel()
            Z = doe.predict(fit, X).reshape(n, n)
            fa, fb = factors[ia], factors[ib]
            if rep.startswith("Courbes"):
                mark = None
                if stat is not None and lo_c[ia] <= stat["x"][ia] <= hi_c[ia] and lo_c[ib] <= stat["x"][ib] <= hi_c[ib]:
                    mark = (stat["x"][ia], stat["x"][ib], "Point stationnaire")
                fig = contour_figure(ga, gb, Z, fa, fb, resp, Xc[:, [ia, ib]], mark)
            else:
                fig = go.Figure(go.Surface(x=fa.to_real(ga), y=fb.to_real(gb), z=Z,
                                           colorscale=[[0, "#E8E8EC"], [1, ORANGE]], colorbar=dict(title=resp)))
                fig.update_layout(scene=dict(xaxis_title=fa.label(), yaxis_title=fb.label(), zaxis_title=resp),
                                  height=540, margin=dict(l=0, r=0, t=30, b=0))
            st.plotly_chart(fig, width="stretch")
            st.caption("Réponse prédite par le modèle dans le domaine expérimenté (les autres facteurs fixés au réglage "
                       "choisi). Cercles : essais réalisés. Les prédictions hors du domaine ne sont pas fiables.")

    with tabs[3]:
        st.markdown("##### Point stationnaire")
        if stat is None:
            st.info("Le point stationnaire demande un modèle comportant le terme carré de chaque facteur.")
        else:
            inside = bool(np.all((stat["x"] >= lo_c - 1e-9) & (stat["x"] <= hi_c + 1e-9)))
            box(f"Le point où toutes les dérivées s'annulent est un <b>{stat['nature']}</b>, de réponse prédite "
                f"<b>{fmt(stat['y'])}</b>, situé {'dans le domaine expérimenté' if inside else '<b>hors du domaine expérimenté</b> : c’est une extrapolation'}.",
                "ok" if inside and stat["nature"] != "col (point selle)" else "info")
            st.dataframe(pd.DataFrame([{"Facteur": f.label(), "x codé": round(float(stat["x"][i]), 4),
                                        "Valeur réelle": fmt(f.to_real(stat["x"][i]))} for i, f in enumerate(factors)]),
                         hide_index=True, width="stretch")
            st.caption("Valeurs propres de la matrice des termes du second degré : "
                       + " ; ".join(fmt(v) for v in stat["eig"])
                       + ". Toutes négatives : maximum ; toutes positives : minimum ; signes mélangés : col.")
        st.markdown("##### Meilleur réglage dans le domaine expérimenté")
        o1, o2 = st.columns(2)
        goal = o1.radio("Objectif", ["Maximiser", "Minimiser", "Atteindre une cible"], key="ra_goal")
        target = o2.number_input("Cible", value=float(np.round(np.mean(y), 3)), format="%.6g", key="ra_target",
                                 disabled=not goal.startswith("Atteindre"))
        per = {2: 121, 3: 41, 4: 19, 5: 11, 6: 7}.get(k, 5)
        grids = np.meshgrid(*[np.linspace(lo_c[i], hi_c[i], per) for i in range(k)], indexing="ij")
        P_all = np.column_stack([g.ravel() for g in grids])
        yp = doe.predict(fit, P_all)
        j = int(np.argmax(yp)) if goal == "Maximiser" else int(np.argmin(yp)) if goal == "Minimiser" \
            else int(np.argmin(np.abs(yp - target)))
        best = P_all[j]
        yb, ci, pi = doe.predict_ci(fit, best, alpha)
        st.dataframe(pd.DataFrame([{"Facteur": f.label(), "Réglage codé": round(float(best[i]), 3),
                                    "Réglage réel": fmt(f.to_real(best[i]))} for i, f in enumerate(factors)]),
                     hide_index=True, width="stretch")
        box(f"Réponse prédite : <b>{fmt(yb)}</b>"
            + (f"<br>IC de la moyenne ({(1 - alpha) * 100:g} %) : [{fmt(ci[0])} ; {fmt(ci[1])}] · "
               f"intervalle de prévision : [{fmt(pi[0])} ; {fmt(pi[1])}]" if ci else "")
            + "<br>Recherche sur une grille du domaine expérimenté. Confirmez ce réglage par des essais.", "ok")

    with tabs[4]:
        residual_plots(fit, table["Ordre essai"].to_numpy()[ok] if "Ordre essai" in table else None)

link(PAGE_RSM_BUILD, "1. Construire un plan pour surface de réponse", ":material/arrow_back:")

method(r"""
- **Modèle** : $\hat y = a_0 + \sum a_i x_i + \sum a_{ij}x_ix_j + \sum a_{ii}x_i^2$ en unités codées, ajusté par
  moindres carrés. Le modèle en unités réelles s'obtient en remplaçant $x_i$ par $(u_i - u_{0,i})/\Delta u_i$.
- **Manque d'ajustement** : compare l'écart du modèle aux moyennes des essais répétés (erreur pure, points au centre).
- **Point stationnaire** : en écrivant $\hat y = a_0 + x^\top b + x^\top B x$ ($B$ symétrique : $a_{ii}$ sur la
  diagonale, $a_{ij}/2$ ailleurs), $x_s = -\tfrac12 B^{-1} b$. Les **valeurs propres** de $B$ donnent sa nature
  (analyse canonique).
- **Optimisation** : recherche sur une grille fine du domaine réellement expérimenté (de −α à +α pour un composite
  centré) ; aucune extrapolation.
""")
