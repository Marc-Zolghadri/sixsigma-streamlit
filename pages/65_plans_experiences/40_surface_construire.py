# titre: Surfaces de réponse · 1. Construire
# icone: :material/blur_on:
import time

import pandas as pd
import streamlit as st

from lib import doe, doe_plus as P
from lib.doe_plus_ui import (factor_inputs, factor_errors, design_to_table, results_editor, design_space_plot,
                             note_simulated, catapult_rsm_example, PAGE_RSM_ANALYSE)
from lib.ui import header, box, link, method

header("Surfaces de réponse — 1. Construire le plan",
       "Plans composites centrés et plans de Box-Behnken : des essais à 3 niveaux ou plus pour estimer un modèle du "
       "second degré, repérer une courbure et localiser un optimum.")

KEY = "doe_rsm"
PRESETS = [("Angle de butée", doe.QUANTI, 150.0, 170.0, "°"),
           ("Hauteur du pivot", doe.QUANTI, 16.0, 24.0, "cm"),
           ("Masse de la balle", doe.QUANTI, 10.0, 20.0, "g"),
           ("Position de l'élastique", doe.QUANTI, 1.0, 3.0, "trou")]


st.subheader("1. Type de plan et facteurs", divider="orange")
c1, c2 = st.columns([2, 1], gap="large")
with c2:
    kind = st.radio("Plan", ["Composite centré", "Box-Behnken"], key="rs_kind",
                    help="Composite centré : plan 2ᵏ + points axiaux + points au centre (5 niveaux par facteur). "
                         "Box-Behnken : milieux des arêtes + centre (3 niveaux, pas d'essai aux sommets).")
    kmin = 2 if kind == "Composite centré" else 3
    k = int(st.number_input("Nombre de facteurs k", kmin, 6, max(kmin, 2), key=f"rs_k_{kind}"))
    if kind == "Composite centré":
        akind = st.radio("Distance axiale α", ["Isovariance par rotation", "Faces centrées (α = 1)", "Valeur libre"],
                         key="rs_akind")
        if akind.startswith("Iso"):
            alpha = P.ccd_alpha(k, "rotatable")
        elif akind.startswith("Faces"):
            alpha = 1.0
        else:
            alpha = float(st.number_input("α", 0.5, 3.0, 1.5, 0.05, key="rs_alpha"))
        st.caption(f"α = {alpha:.4g}" + (" : les points axiaux sortent du domaine [bas ; haut]." if alpha > 1 else ""))
    else:
        alpha = 1.0
    center = int(st.number_input("Points au centre", 1, 12, 4 if kind == "Composite centré" else 3, key="rs_center",
                                 help="Ils estiment l'erreur expérimentale (erreur pure) et stabilisent la variance "
                                      "de prédiction au centre."))
    resp_txt = st.text_input("Réponse(s) mesurée(s), séparées par des virgules", "Distance", key="rs_resp")
    rnd = st.toggle("Randomiser l'ordre des essais", True, key="rs_rnd")
    seed = int(st.number_input("Graine de randomisation", 1, 10 ** 6, 2026, key="rs_seed"))
with c1:
    st.caption("Les facteurs d'une surface de réponse sont **quantitatifs**. Le niveau bas est codé −1, le niveau haut +1.")
    factors = factor_inputs("rs", k, PRESETS, allow_quali=False)

responses = [r.strip() for r in resp_txt.split(",") if r.strip()]
errors = factor_errors(factors, responses)
for e in errors:
    st.error(e)

n_core = 2 ** k + 2 * k if kind == "Composite centré" else 2 * k * (k - 1)
n_par = 1 + 2 * k + k * (k - 1) // 2
m = st.columns(3)
m[0].metric("Nombre d'essais", n_core + center)
m[1].metric("Coefficients du modèle quadratique", n_par)
m[2].metric("Niveaux par facteur", 5 if (kind == "Composite centré" and alpha != 1) else 3)
if not errors:
    rows = [{"Facteur": f.name, "−α": f"{f.to_real(-alpha):.4g}", "−1": f"{f.low:g}", "0": f"{f.center:g}",
             "+1": f"{f.high:g}", "+α": f"{f.to_real(alpha):.4g}", "Unité": f.unit or "—"} for f in factors]
    df_lv = pd.DataFrame(rows)
    if kind != "Composite centré" or alpha == 1:
        df_lv = df_lv.drop(columns=["−α", "+α"])
    st.dataframe(df_lv, hide_index=True, width="stretch")

b1, b2 = st.columns(2)
gen = b1.button("Générer le plan", type="primary", icon=":material/grid_on:", disabled=bool(errors))
ex = b2.button("Charger l'exemple : catapulte, composite centré (résultats simulés)", icon=":material/sports_baseball:")
if gen:
    d = P.central_composite(k, alpha, center, rnd, seed) if kind == "Composite centré" else \
        P.box_behnken(k, center, rnd, seed)
    st.session_state[KEY] = dict(factors=factors, responses=responses, design=d,
                                 table=design_to_table(d, factors, responses), kind=kind, alpha=alpha,
                                 id=int(time.time() * 1000), name=f"{kind} à {k} facteurs", simulated=False)
if ex:
    st.session_state[KEY] = catapult_rsm_example()

plan = st.session_state.get(KEY)
if not plan:
    st.info("Définissez le plan puis cliquez sur « Générer le plan ».")
    st.stop()

factors, responses = plan["factors"], plan["responses"]
st.subheader(f"2. Plan en cours : {plan['name']} — {len(plan['table'])} essais", divider="orange")
if plan.get("simulated"):
    note_simulated()
t1, t2 = st.tabs(["Saisie des résultats", "Position des essais"])
with t1:
    edited = results_editor(plan, "rs", "plan_surface_reponse")
    if edited[responses].notna().all(axis=None):
        box("Tous les résultats sont saisis : passez à l'analyse.", "ok")
        link(PAGE_RSM_ANALYSE, "2. Analyser et optimiser", ":material/arrow_forward:")
with t2:
    Xc = doe.table_to_coded(plan["table"], factors)
    st.plotly_chart(design_space_plot(Xc, factors, plan["table"]["Type"].tolist()), width="stretch")
    if len(factors) > 3:
        st.caption("Représentation des 3 premiers facteurs.")

method(r"""
- **Plan composite centré** (Box et Wilson) : un plan factoriel 2ᵏ (sommets du domaine), 2k **points axiaux** à ±α sur
  chaque axe et n₀ **points au centre**. Il donne 5 niveaux par facteur (−α, −1, 0, +1, +α).
- **Choix de α** : isovariance par rotation $\alpha = (2^k)^{1/4}$ (la précision de prédiction ne dépend que de la
  distance au centre) ; faces centrées α = 1 (3 niveaux seulement, utile si l'on ne peut pas sortir du domaine).
- **Plan de Box-Behnken** : pour chaque paire de facteurs, les 4 combinaisons (±1 ; ±1), les autres facteurs au centre,
  plus n₀ points au centre. 3 niveaux par facteur et aucun essai aux sommets (utile quand les conditions extrêmes
  sont risquées ou irréalisables).
- **Modèle du second degré** : $y = a_0 + \sum a_i x_i + \sum a_{ij} x_i x_j + \sum a_{ii} x_i^2$, soit
  $1 + 2k + k(k-1)/2$ coefficients.
- Les points au centre fournissent l'**erreur pure** et permettent de tester le **manque d'ajustement**.
""")
