# titre: Factoriel complet · 3. Graphiques et optimisation
# icone: :material/tune:
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from lib import doe
from lib.doe_ui import (main_effects, interaction_plots, cube_plot, surface_grid, example_plan, PAGE_ANALYSE)
from lib.plots import layout
from lib.ui import header, box, fmt, link, method, ARDOISE, ORANGE

header("Plan factoriel complet 2ᵏ — 3. Graphiques et optimisation",
       "Visualiser les effets et les interactions, explorer la surface de réponse et trouver le meilleur réglage.")

model = st.session_state.get("doe_model")
if model is None:
    st.info("Aucun modèle analysé pour l'instant : affichage de l'exemple du laminage (modèle complet). "
            "Analysez votre propre plan à l'étape 2 pour le retrouver ici.")
    link(PAGE_ANALYSE, "2. Analyser un plan", ":material/arrow_back:")
    p = example_plan(2, 0, 0.15)
    factors = p["factors"]
    Xc = doe.table_to_coded(p["table"], factors)
    y = p["table"]["Épaisseur"].to_numpy(float)
    center = np.zeros(len(y), bool)
    fit = doe.fit_factorial(Xc, y, doe.all_terms(3), [f.name for f in factors])
    model = dict(fit=fit, factors=factors, yname="Épaisseur", Xc=Xc, y=y, center=center, alpha=0.05,
                 name=p["name"])
fit, factors, Xc, y, center = model["fit"], model["factors"], model["Xc"], model["y"], model["center"]
yname = model["yname"]
k = len(factors)
st.caption(f"Plan : **{model['name']}** · réponse : **{yname}** · modèle : constante + "
           f"{', '.join(fit.term_labels)}")


def coded_slider(i, key, label_suffix=""):
    f = factors[i]
    if f.numeric:
        v = st.slider(f"{f.label()}{label_suffix}", float(f.low), float(f.high), float(f.center),
                      float((f.high - f.low) / 50), key=key)
        return (v - f.center) / f.half
    v = st.radio(f"{f.name}{label_suffix}", [str(f.low), str(f.high)], horizontal=True, key=key)
    return -1.0 if v == str(f.low) else 1.0


t1, t2, t3, t4, t5 = st.tabs(["Effets principaux", "Interactions", "Cube", "Surface de réponse",
                              "Profileur et optimisation"])

with t1:
    main_effects(fit, Xc, y, factors, center)
    st.caption("Moyennes observées de la réponse à chaque niveau ; ligne pointillée : moyenne générale. "
               "Plus la pente est forte, plus l'effet est important.")

with t2:
    interaction_plots(Xc, y, factors, center)

with t3:
    if k < 3:
        st.info("Le cube nécessite au moins 3 facteurs.")
    else:
        c1, c2 = st.columns([1, 2.2], gap="large")
        with c1:
            names = [f.name for f in factors]
            sel = st.multiselect("3 facteurs à représenter", names, default=names[:3], max_selections=3, key="fg_cube")
            fixed = np.zeros(k)
            for i in range(k):
                if names[i] not in sel:
                    fixed[i] = coded_slider(i, f"fg_cube_fix_{i}", " (fixé)")
        with c2:
            if len(sel) == 3:
                st.plotly_chart(cube_plot(fit, factors, [names.index(s) for s in sel], fixed), width="stretch")
            else:
                st.info("Choisissez exactement 3 facteurs.")

with t4:
    numeric = [i for i, f in enumerate(factors) if f.numeric] or list(range(k))
    c1, c2 = st.columns([1, 2.2], gap="large")
    with c1:
        names = [f.name for f in factors]
        a = st.selectbox("Axe horizontal", names, index=0, key="fg_sa")
        b = st.selectbox("Axe vertical", [n for n in names if n != a], index=0, key="fg_sb")
        ia, ib = names.index(a), names.index(b)
        fixed = np.zeros(k)
        for i in range(k):
            if i not in (ia, ib):
                fixed[i] = coded_slider(i, f"fg_surf_fix_{i}", " (fixé)")
        kind = st.radio("Représentation", ["Courbes d'isoréponse", "Surface 3D"], key="fg_kind")
    with c2:
        g, Z = surface_grid(fit, k, ia, ib, fixed)
        fa, fb = factors[ia], factors[ib]
        xa = fa.to_real(g) if fa.numeric else g
        xb = fb.to_real(g) if fb.numeric else g
        if kind.startswith("Courbes"):
            fig = go.Figure(go.Contour(x=xa, y=xb, z=Z, colorscale=[[0, "#F3F3F6"], [1, ORANGE]],
                                       contours=dict(showlabels=True), colorbar=dict(title=yname)))
            fig.add_scatter(x=[fa.to_real(v) if fa.numeric else v for v in (-1, 1, 1, -1)],
                            y=[fb.to_real(v) if fb.numeric else v for v in (-1, -1, 1, 1)],
                            mode="markers", marker=dict(color=ARDOISE, size=10, symbol="square"), name="Essais")
            layout(fig, f"{yname} prédite", fa.label(), fb.label(), height=480, legend=False)
        else:
            fig = go.Figure(go.Surface(x=xa, y=xb, z=Z, colorscale=[[0, "#E8E8EC"], [1, ORANGE]],
                                       colorbar=dict(title=yname)))
            fig.update_layout(scene=dict(xaxis_title=fa.name, yaxis_title=fb.name, zaxis_title=yname), height=520,
                              margin=dict(l=0, r=0, t=30, b=0))
        if not fa.numeric:
            fig.update_xaxes(tickvals=[-1, 1], ticktext=[str(fa.low), str(fa.high)])
        if not fb.numeric:
            fig.update_yaxes(tickvals=[-1, 1], ticktext=[str(fb.low), str(fb.high)])
        st.plotly_chart(fig, width="stretch")
        st.caption("Avec un plan à 2 niveaux, la surface est un plan « tordu » par les interactions ; "
                   "les prédictions en dehors du domaine expérimental ne sont pas fiables.")

with t5:
    c1, c2 = st.columns([1, 1.6], gap="large")
    with c1:
        st.markdown("**Profileur** : choisissez un réglage")
        x = np.array([coded_slider(i, f"fg_prof_{i}") for i in range(k)])
    yp, ci, pi = doe.predict_ci(fit, x, model["alpha"])
    with c2:
        box(f"{yname} prédite : <b style='font-size:1.4rem'>{fmt(yp)}</b>"
            + (f"<br>IC de la moyenne ({(1 - model['alpha']) * 100:g} %) : [{fmt(ci[0])} ; {fmt(ci[1])}]"
               f" · intervalle de prévision : [{fmt(pi[0])} ; {fmt(pi[1])}]" if ci else
               "<br><small>Intervalles indisponibles : aucun degré de liberté résiduel.</small>"))
        cols = st.columns(min(k, 4))
        for i, f in enumerate(factors):
            g = np.linspace(-1, 1, 41)
            X = np.tile(x, (41, 1))
            X[:, i] = g
            yy = doe.predict(fit, X)
            xr = f.to_real(g) if f.numeric else g
            fig = go.Figure(go.Scatter(x=xr, y=yy, mode="lines", line=dict(color=ARDOISE, width=3)))
            fig.add_scatter(x=[f.to_real(x[i]) if f.numeric else x[i]], y=[yp], mode="markers",
                            marker=dict(color=ORANGE, size=12))
            layout(fig, f.name, "", yname if i == 0 else "", height=230, legend=False)
            if not f.numeric:
                fig.update_xaxes(tickvals=[-1, 1], ticktext=[str(f.low), str(f.high)])
            cols[i % len(cols)].plotly_chart(fig, width="stretch")

    st.subheader("Recherche du meilleur réglage", divider="orange")
    o1, o2, o3 = st.columns([1, 1, 2])
    goal = o1.radio("Objectif", ["Maximiser", "Minimiser", "Atteindre une cible"], key="fg_goal")
    target = o2.number_input("Cible", value=float(np.round(np.mean(y), 3)), format="%.6g", key="fg_target",
                             disabled=not goal.startswith("Atteindre"))
    best, ybest = doe.optimize(fit, k, {"Maximiser": "max", "Minimiser": "min"}.get(goal, "target"), target,
                              discrete=[i for i, f in enumerate(factors) if not f.numeric])
    rows = []
    for i, f in enumerate(factors):
        val = f.to_real(best[i]) if f.numeric else (f.low if best[i] < 0 else f.high)
        rows.append({"Facteur": f.label(), "Réglage codé": round(float(best[i]), 3),
                     "Réglage réel": fmt(val) if f.numeric else val})
    with o3:
        st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
        box(f"Réponse prédite au réglage optimal : <b>{fmt(ybest)}</b> (recherche limitée au domaine expérimental). "
            "Confirmez toujours ce réglage par des essais.", "ok")

method("""
- **Effets principaux** et **interactions** : moyennes observées (pas le modèle).
- **Cube, surface, profileur, optimisation** : réponses **prédites** par le modèle retenu à l'étape 2.
- Le profileur montre comment la réponse varie avec chaque facteur, les autres restant au réglage choisi ;
  des courbes qui changent de pente quand on déplace un autre curseur traduisent une interaction.
- L'optimisation explore une grille fine du domaine codé [−1 ; +1]ᵏ ; pour un facteur qualitatif, seuls les niveaux ±1 ont un sens.
""")
