# titre: Factoriel complet · 1. Construire
# icone: :material/grid_on:
import io
import itertools
import time

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from lib import doe
from lib.doe_ui import PAGE_ANALYSE, example_plan
from lib.plots import layout
from lib.ui import header, box, link, method, ARDOISE, ORANGE, GRIS

header("Plan factoriel complet 2ᵏ — 1. Construire le plan",
       "Définir les facteurs et leurs niveaux, générer la matrice d'essais randomisée, puis saisir les résultats.")

# Valeurs proposées par défaut : l'exemple du laminage, puis des facteurs génériques
PRESETS = [("Température", doe.QUANTI, 800.0, 900.0, "A", "B", "°C"),
           ("Pression", doe.QUANTI, 1500.0, 1750.0, "A", "B", "kN"),
           ("Lubrifiant", doe.QUALI, -1.0, 1.0, "A", "B", "")]
QUANTI_HELP = ("Quantitatif : grandeur mesurable et ordonnée (température, vitesse, avance…). On choisit deux "
               "valeurs ; le modèle permet d'interpoler entre elles et d'ajouter des points centraux.")
QUALI_HELP = ("Qualitatif : modalités sans ordre ni valeur intermédiaire (fournisseur, outil, lubrifiant, machine 1 / 2…). "
              "On choisit deux modalités ; pas de point central ni d'interpolation sur ce facteur.")

st.subheader("Facteurs et réponses", divider="orange")
c1, c2 = st.columns([2, 1], gap="large")
with c1:
    k_in = st.number_input("Nombre de facteurs k", 2, 7, 3, key="fd_k",
                           help="Le plan complet comporte 2ᵏ combinaisons : 4, 8, 16, 32, 64 ou 128 essais par répétition.")
    st.caption("Pour chaque facteur : son nom, sa **nature** et ses deux niveaux (bas = −1, haut = +1).")
    h = st.columns([1.5, 1.3, 1, 1, 0.7])
    for col, lab in zip(h, ["Facteur", "Nature", "Niveau bas (−1)", "Niveau haut (+1)", "Unité"]):
        col.markdown(f"**{lab}**")
    factors = []
    for i in range(int(k_in)):
        name0, nat0, lo0, hi0, qlo0, qhi0, u0 = PRESETS[i] if i < len(PRESETS) else \
            (f"Facteur {doe.LETTERS[i]}", doe.QUANTI, -1.0, 1.0, "A", "B", "")
        r = st.columns([1.5, 1.3, 1, 1, 0.7])
        name = r[0].text_input("Facteur", name0, key=f"fd_name_{i}", label_visibility="collapsed")
        nat = r[1].selectbox("Nature", [doe.QUANTI, doe.QUALI], index=0 if nat0 == doe.QUANTI else 1,
                             key=f"fd_nat_{i}", label_visibility="collapsed",
                             help=QUANTI_HELP + "\n\n" + QUALI_HELP)
        if nat == doe.QUANTI:
            lo = r[2].number_input("Bas", value=lo0, format="%.6g", key=f"fd_lo_{i}", label_visibility="collapsed")
            hi = r[3].number_input("Haut", value=hi0, format="%.6g", key=f"fd_hi_{i}", label_visibility="collapsed")
            unit = r[4].text_input("Unité", u0, key=f"fd_u_{i}", label_visibility="collapsed")
        else:
            lo = r[2].text_input("Modalité basse", qlo0, key=f"fd_qlo_{i}", label_visibility="collapsed").strip()
            hi = r[3].text_input("Modalité haute", qhi0, key=f"fd_qhi_{i}", label_visibility="collapsed").strip()
            unit = ""
            r[4].markdown("—")
        factors.append(doe.Factor(name.strip(), lo, hi, unit.strip(), nature=nat))
with c2:
    resp_txt = st.text_input("Réponse(s) mesurée(s), séparées par des virgules", "Épaisseur", key="fd_resp")
    reps = st.number_input("Nombre de répétitions du plan", 1, 5, 1, key="fd_reps")
    nq = sum(not f.numeric for f in factors)
    all_quali = nq == len(factors)
    center = st.number_input("Points centraux" + (" (par combinaison des facteurs qualitatifs)" if 0 < nq < len(factors) else ""),
                             0, 10, 0, key="fd_center", disabled=all_quali,
                             help="Placés au milieu des facteurs quantitatifs. S'il y a des facteurs qualitatifs, "
                                  "on les répète pour chaque combinaison de leurs modalités.")
    if all_quali:
        center = 0
    rnd = st.toggle("Randomiser l'ordre des essais", True, key="fd_rnd")
    blocks = st.toggle("Une répétition = un bloc", False, key="fd_blocks", disabled=reps < 2)
    seed = st.number_input("Graine de randomisation", 1, 10**6, 2026, key="fd_seed")

responses = [r.strip() for r in resp_txt.split(",") if r.strip()]
k = len(factors)
quali = [i for i, f in enumerate(factors) if not f.numeric]
errors = []
if any(not f.name for f in factors):
    errors.append("Chaque facteur doit avoir un nom.")
if len({f.name for f in factors}) < k:
    errors.append("Deux facteurs portent le même nom.")
if any(f.numeric and float(f.low) >= float(f.high) for f in factors):
    errors.append("Pour chaque facteur quantitatif, le niveau bas doit être inférieur au niveau haut.")
if any((not f.numeric) and (not f.low or not f.high or doe._lev(f.low) == doe._lev(f.high)) for f in factors):
    errors.append("Les deux modalités d'un facteur qualitatif doivent être renseignées et différentes.")
if len({f.label() for f in factors} | set(responses)) < k + len(responses):
    errors.append("Une réponse porte le même nom qu'un facteur.")
if not responses:
    errors.append("Indiquez au moins une réponse.")
for e in errors:
    st.error(e)

with st.expander("Récapitulatif des facteurs", icon=":material/list:", expanded=False):
    st.dataframe(pd.DataFrame([{"Code": doe.LETTERS[i], "Facteur": f.name, "Nature": f.kind,
                                "−1": f"{f.low:g}" if f.numeric else str(f.low), "+1": f"{f.high:g}" if f.numeric else str(f.high), "Unité": f.unit or "—",
                                "Centre (0)": (f"{f.center:g}" if f.numeric else "aucun")}
                               for i, f in enumerate(factors)]), hide_index=True, width="stretch")

n_center = center * (2 ** len(quali) if quali else 1)
n_runs = 2 ** k * reps + n_center
st.markdown(f"**{n_runs} essais** : 2^{k} = {2 ** k} combinaisons × {reps} répétition(s)"
            + (f" + {n_center} point(s) central(aux)" + (f" ({center} × {2 ** len(quali)} combinaisons qualitatives)"
                                                         if quali else "") if center else "")
            + f" — {k - len(quali)} facteur(s) quantitatif(s), {len(quali)} qualitatif(s).")

b1, b2 = st.columns(2)
gen = b1.button("Générer le plan", type="primary", icon=":material/grid_on:", disabled=bool(errors))
ex = b2.button("Charger l'exemple du laminage (résultats simulés)", icon=":material/factory:")
if gen:
    d = doe.full_factorial(k, int(reps), int(center), rnd, int(seed), blocks_by_rep=blocks, quali=quali)
    st.session_state[doe.STATE_KEY] = dict(factors=factors, responses=responses, design=d,
                                           table=doe.plan_to_table(d, factors, responses),
                                           id=int(time.time() * 1000), name="Plan construit")
if ex:
    p = example_plan(1, 0, 0.15)
    p["design"] = None
    p["id"] = int(time.time() * 1000)
    st.session_state[doe.STATE_KEY] = p

plan = st.session_state.get(doe.STATE_KEY)
if not plan:
    st.info("Définissez les facteurs puis cliquez sur « Générer le plan ».")
    st.stop()

factors, responses = plan["factors"], plan["responses"]
k = len(factors)
st.subheader(f"Plan en cours : {plan.get('name', '')} — {len(plan['table'])} essais, {k} facteurs",
             divider="orange")
t1, t2, t3, t4 = st.tabs(["Saisie des résultats", "Matrice en unités codées", "Matrice des signes", "Visualisation"])

with t1:
    st.caption("Réalisez les essais dans l'**ordre essai** et saisissez les résultats dans la (les) colonne(s) de réponse.")
    sort_run = st.toggle("Trier par ordre des essais", True, key="fd_sortrun")
    tab = plan["table"].sort_values("Ordre essai" if sort_run else "Ordre std").reset_index(drop=True)
    locked = [c for c in tab.columns if c not in responses]
    edited = st.data_editor(tab, hide_index=True, width="stretch", disabled=locked, key=f"fd_ed_{plan['id']}_{sort_run}",
                            column_config={r: st.column_config.NumberColumn(r, format="%.4f") for r in responses})
    plan["table"] = edited.sort_values("Ordre std").reset_index(drop=True)
    filled = int(edited[responses].notna().all(axis=1).sum())
    st.progress(filled / len(edited), text=f"{filled} / {len(edited)} essais renseignés")
    c1, c2, c3 = st.columns(3)
    c1.download_button("Télécharger (CSV)", edited.to_csv(index=False).encode("utf-8"), "plan_factoriel.csv",
                       "text/csv", icon=":material/download:")
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as w:
        edited.to_excel(w, sheet_name="Plan", index=False)
        pd.DataFrame([dict(Facteur=f.name, Nature=f.kind, Bas=f.low, Haut=f.high, Unité=f.unit) for f in factors]).to_excel(
            w, sheet_name="Facteurs", index=False)
    c2.download_button("Télécharger (Excel)", buf.getvalue(), "plan_factoriel.xlsx", icon=":material/table_view:")
    up = c3.file_uploader("Recharger des résultats (CSV)", type=["csv"], key=f"fd_up_{plan['id']}",
                          label_visibility="collapsed")
    if up is not None:
        try:
            r = pd.read_csv(up)
            if "Ordre std" in r.columns and all(x in r.columns for x in responses):
                base = plan["table"].set_index("Ordre std")
                base.update(r.set_index("Ordre std")[responses])
                plan["table"] = base.reset_index()
                st.success("Résultats importés.")
                st.rerun()
            else:
                st.error("Le fichier doit contenir la colonne « Ordre std » et la (les) colonne(s) de réponse.")
        except Exception as e:  # noqa: BLE001
            st.error(f"Lecture impossible : {e}")
    if filled == len(edited):
        box("Tous les résultats sont saisis : passez à l'analyse.", "ok")
        link(PAGE_ANALYSE, "2. Analyser le plan", ":material/arrow_forward:")

with t2:
    Xc = doe.table_to_coded(plan["table"], factors)
    coded = plan["table"][["Ordre std", "Ordre essai"]].copy()
    for i, f in enumerate(factors):
        coded[f.name] = Xc[:, i].astype(int)
    st.dataframe(coded.sort_values("Ordre std"), hide_index=True, width="stretch")
    st.caption("Unités codées : x = (valeur − centre) / demi-étendue → −1 au niveau bas, +1 au niveau haut, 0 au centre. "
               "Facteur qualitatif : −1 pour la première modalité, +1 pour la seconde (codage arbitraire, sans centre).")

with t3:
    names = [f.name for f in factors]
    st.dataframe(doe.sign_table(k, names), width="stretch")
    st.caption("Chaque colonne d'interaction est le produit des colonnes des facteurs concernés. Toutes les colonnes sont "
               "orthogonales : chacune comporte autant de + que de −, et le produit de deux colonnes quelconques somme à 0. "
               "L'effet d'un terme = moyenne des réponses où le signe est + moins moyenne où il est −.")

with t4:
    if k == 2:
        fig = go.Figure()
        fig.add_scatter(x=[-1, 1, 1, -1, -1], y=[-1, -1, 1, 1, -1], mode="lines", line=dict(color=GRIS))
        fig.add_scatter(x=[-1, 1, -1, 1], y=[-1, -1, 1, 1], mode="markers+text", text=["1", "2", "3", "4"],
                        textposition="top center", marker=dict(size=14, color=ORANGE))
        layout(fig, "Domaine expérimental (2² essais)", factors[0].label(), factors[1].label(), height=420, legend=False)
        fig.update_xaxes(tickvals=[-1, 1], ticktext=[str(factors[0].low), str(factors[0].high)])
        fig.update_yaxes(tickvals=[-1, 1], ticktext=[str(factors[1].low), str(factors[1].high)])
        st.plotly_chart(fig, width="stretch")
    else:
        idx = [0, 1, 2]
        fig = go.Figure()
        pts = list(itertools.product([-1, 1], repeat=3))
        for a in range(8):
            for b in range(a + 1, 8):
                if sum(u != v for u, v in zip(pts[a], pts[b])) == 1:
                    fig.add_scatter3d(x=[pts[a][0], pts[b][0]], y=[pts[a][1], pts[b][1]], z=[pts[a][2], pts[b][2]],
                                      mode="lines", line=dict(color=GRIS, width=4), showlegend=False, hoverinfo="skip")
        fig.add_scatter3d(x=[p[0] for p in pts], y=[p[1] for p in pts], z=[p[2] for p in pts], mode="markers",
                          marker=dict(size=8, color=ORANGE), showlegend=False)
        cmask = (plan["table"]["Point central"] == 1).to_numpy()
        if cmask.any():
            cp = np.unique(doe.table_to_coded(plan["table"], factors)[cmask][:, :3], axis=0)
            fig.add_scatter3d(x=cp[:, 0], y=cp[:, 1], z=cp[:, 2], mode="markers",
                              marker=dict(size=8, color=ARDOISE, symbol="diamond"), showlegend=False)
        ax = lambda i: dict(title=factors[i].name, tickvals=[-1, 1], ticktext=[str(factors[i].low), str(factors[i].high)])
        fig.update_layout(scene=dict(xaxis=ax(0), yaxis=ax(1), zaxis=ax(2)), height=480, margin=dict(l=0, r=0, t=30, b=0))
        st.plotly_chart(fig, width="stretch")
        if k > 3:
            st.caption(f"Représentation des 3 premiers facteurs ; les {k - 3} autres dédoublent chaque sommet "
                       f"({2 ** (k - 3)} essais par sommet).")

method("""
- **Nature des facteurs.** Un facteur **quantitatif** (température, avance, vitesse) se règle sur une échelle continue :
  on peut interpoler entre ses niveaux, tracer des surfaces de réponse, ajouter des points centraux et chercher un optimum
  intermédiaire. Un facteur **qualitatif** (fournisseur, outil, lubrifiant, machine) n'a que des modalités : son effet
  compare deux modalités, sans valeur intermédiaire ; le codage −1 / +1 est arbitraire et l'optimum se choisit parmi
  les modalités. Un facteur noté par des nombres sans ordre (machine 1 / machine 2) est **qualitatif**.
- **Points centraux et facteurs qualitatifs** : les points centraux sont placés au milieu des facteurs quantitatifs et
  répétés pour chaque combinaison des modalités qualitatives (ex. 2 facteurs qualitatifs et 3 points centraux → 3 × 4 = 12).
- **Ordre standard (Yates)** : le 1er facteur alterne à chaque ligne (−, +, −, +…), le 2ᵉ toutes les 2 lignes, le 3ᵉ toutes
  les 4 lignes, etc.
- **Répétitions** : elles permettent d'estimer l'erreur expérimentale (erreur pure) et donc de tester chaque effet.
  Sans répétition, on utilise la méthode de Lenth ou on regroupe les interactions d'ordre élevé dans l'erreur.
- **Points centraux** : ils ne modifient pas l'estimation des effets mais permettent de détecter une **courbure**
  et d'estimer l'erreur sans répéter tout le plan.
- **Randomisation** : elle protège contre les dérives (usure, température ambiante, opérateur…). Si une contrainte
  empêche de randomiser un facteur (difficile à changer), signalez-le : l'analyse devra en tenir compte.
""", "Bonnes pratiques")
