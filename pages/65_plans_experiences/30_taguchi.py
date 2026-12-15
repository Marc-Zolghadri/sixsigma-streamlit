# titre: Tables de Taguchi
# icone: :material/view_module:
import time

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from lib import doe_plus as P
from lib.doe_plus_ui import format_anova, note_simulated
from lib.plots import layout
from lib.ui import header, box, fmt, method, ARDOISE, ORANGE, GRIS

header("Tables de Taguchi",
       "Affecter les facteurs aux colonnes d'une table orthogonale (L4, L8, L9, L16), réaliser les essais, puis lire les "
       "effets moyens, l'ANOVA et le meilleur réglage.")

KEY = "doe_tag"
EX_FACTORS = [("Angle de butée (°)", ["140", "155", "170"]), ("Position de l'élastique (trou)", ["1", "2", "3"]),
              ("Hauteur du pivot (cm)", ["16", "20", "24"]), ("Masse de la balle (g)", ["10", "15", "20"])]

# ───────────────────────────── 1. Table et affectation ─────────────────────────────
st.subheader("1. Table et affectation des facteurs", divider="orange")
c1, c2 = st.columns([2.2, 1], gap="large")
with c2:
    tname = st.selectbox("Table orthogonale", list(P.TAGUCHI), index=1, key="tg_table")
    T = P.TAGUCHI[tname]
    arr, nlev = T["array"], T["levels"]
    ncol = arr.shape[1]
    k = int(st.number_input("Nombre de facteurs", 1, ncol, min(4, ncol), key=f"tg_k_{tname}"))
    resp = st.text_input("Nom de la réponse", "Distance", key="tg_resp").strip() or "Y"
    nrep = int(st.number_input("Mesures par essai", 1, 5, 1, key="tg_rep",
                               help="Avec au moins 2 mesures par essai, on peut calculer le rapport signal / bruit (S/N)."))
    rnd = st.toggle("Randomiser l'ordre des essais", True, key="tg_rnd")
    seed = int(st.number_input("Graine de randomisation", 1, 10 ** 6, 2026, key="tg_seed"))
with c1:
    st.caption(f"{tname} : {arr.shape[0]} essais, {ncol} colonnes à {nlev} niveaux. Indiquez la colonne de chaque facteur "
               f"et ses {nlev} niveaux (valeurs ou modalités).")
    widths = [1.6, 0.8] + [0.8] * nlev
    h = st.columns(widths)
    for col, lab in zip(h, ["Facteur", "Colonne"] + [f"Niveau {j + 1}" for j in range(nlev)]):
        col.markdown(f"**{lab}**")
    rows = []
    for i in range(k):
        name0 = EX_FACTORS[i][0] if i < len(EX_FACTORS) else f"Facteur {P.LETTERS[i]}"
        lv0 = EX_FACTORS[i][1] if i < len(EX_FACTORS) else ["bas", "centre", "haut"]
        lv0 = lv0 if nlev == 3 else [lv0[0], lv0[-1]]
        r = st.columns(widths)
        name = r[0].text_input("Facteur", name0, key=f"tg_name_{i}", label_visibility="collapsed").strip()
        col = r[1].selectbox("Colonne", list(range(1, ncol + 1)), index=T["default"][i] - 1,
                             key=f"tg_col_{tname}_{i}", label_visibility="collapsed")
        lv = [r[2 + j].text_input(f"Niveau {j + 1}", lv0[j], key=f"tg_lv_{nlev}_{i}_{j}",
                                  label_visibility="collapsed").strip() for j in range(nlev)]
        rows.append(dict(name=name, col=col, levels=lv))

errors = []
if any(not r["name"] for r in rows):
    errors.append("Chaque facteur doit avoir un nom.")
if len({r["name"] for r in rows}) < k:
    errors.append("Deux facteurs portent le même nom.")
if len({r["col"] for r in rows}) < k:
    errors.append("Deux facteurs sont affectés à la même colonne.")
if any(len(set(r["levels"])) < nlev or not all(r["levels"]) for r in rows):
    errors.append("Les niveaux de chaque facteur doivent être renseignés et différents.")
if resp in {r["name"] for r in rows}:
    errors.append("La réponse porte le même nom qu'un facteur.")
for e in errors:
    st.error(e)

if nlev == 2 and not errors:
    cols = [r["col"] for r in rows]
    inter = []
    for a in range(k):
        for b in range(a + 1, k):
            c = P.taguchi_interaction_column(cols[a], cols[b])
            who = [rows[j]["name"] for j in range(k) if cols[j] == c]
            inter.append({"Interaction": f"{rows[a]['name']} × {rows[b]['name']}",
                          "Colonnes": f"{cols[a]} × {cols[b]}", "Se lit dans la colonne": c,
                          "Contenu de cette colonne": f"confondue avec {who[0]}" if who else "libre"})
    with st.expander("Interactions entre facteurs (table triangulaire)", icon=":material/link:",
                     expanded=any(d["Contenu de cette colonne"] != "libre" for d in inter)):
        if inter:
            st.dataframe(pd.DataFrame(inter), hide_index=True, width="stretch")
        st.caption("Dans une table à 2 niveaux, l'interaction des colonnes a et b se lit dans la colonne a ⊕ b. "
                   "Si un facteur occupe cette colonne, son effet est confondu avec l'interaction : laissez-la libre si "
                   "l'interaction peut être importante.")
elif nlev == 3:
    st.caption("Table L9 : les interactions se répartissent sur plusieurs colonnes ; on suppose les interactions "
               "négligeables (modèle des effets principaux).")

b1, b2 = st.columns(2)
gen = b1.button("Générer le plan", type="primary", icon=":material/grid_on:", disabled=bool(errors))
ex = b2.button("Charger l'exemple : catapulte L9 (résultats simulés)", icon=":material/sports_baseball:")


def build_table(rows, arr, resp, nrep, rnd, seed):
    t = pd.DataFrame({"Essai": np.arange(1, len(arr) + 1)})
    order = np.random.default_rng(seed).permutation(len(arr)) if rnd else np.arange(len(arr))
    t["Ordre essai"] = 0
    t.loc[order, "Ordre essai"] = np.arange(1, len(arr) + 1)
    for r in rows:
        t[f"Col. {r['col']}"] = arr[:, r["col"] - 1]
    for r in rows:
        t[r["name"]] = [r["levels"][v - 1] for v in arr[:, r["col"] - 1]]
    rcols = [resp] if nrep == 1 else [f"{resp} {j + 1}" for j in range(nrep)]
    for c in rcols:
        t[c] = np.nan
    return t, rcols


if gen:
    t, rcols = build_table(rows, arr, resp, nrep, rnd, seed)
    st.session_state[KEY] = dict(rows=rows, table=t, rcols=rcols, resp=resp, tname=tname, nlev=nlev,
                                 id=int(time.time() * 1000), simulated=False)
if ex:
    exrows = [dict(name=n, col=c, levels=lv) for (n, lv), c in zip(EX_FACTORS, [1, 2, 3, 4])]
    exarr = P.TAGUCHI["L9 (3⁴)"]["array"]
    t, rcols = build_table(exrows, exarr, "Distance", 2, True, 5)
    x = exarr - 2.0
    rng = np.random.default_rng(3)
    base = 250 + 30 * x[:, 0] + 45 * x[:, 1] + 12 * x[:, 2] - 18 * x[:, 2] ** 2 - 14 * x[:, 3]
    for c in rcols:
        t[c] = np.round(base + rng.normal(0, 4, len(base)), 1)
    st.session_state[KEY] = dict(rows=exrows, table=t, rcols=rcols, resp="Distance", tname="L9 (3⁴)", nlev=3,
                                 id=int(time.time() * 1000), simulated=True)

plan = st.session_state.get(KEY)
if not plan:
    st.info("Choisissez la table, affectez les facteurs puis cliquez sur « Générer le plan ».")
    st.stop()

# ───────────────────────────── 2. Saisie ─────────────────────────────
rows, rcols, yname = plan["rows"], plan["rcols"], plan["resp"]
fnames = [r["name"] for r in rows]
st.subheader(f"2. Plan en cours : {plan['tname']} — {len(plan['table'])} essais, {len(rows)} facteurs", divider="orange")
if plan.get("simulated"):
    note_simulated()
tab_s, tab_a = st.tabs(["Saisie des résultats", "Analyse"])
with tab_s:
    sort_run = st.toggle("Trier par ordre des essais", True, key="tg_sortrun")
    tab = plan["table"].sort_values("Ordre essai" if sort_run else "Essai").reset_index(drop=True)
    edited = st.data_editor(tab, hide_index=True, width="stretch",
                            disabled=[c for c in tab.columns if c not in rcols],
                            key=f"tg_ed_{plan['id']}_{sort_run}",
                            column_config={c: st.column_config.NumberColumn(c, format="%.4f") for c in rcols})
    plan["table"] = edited.sort_values("Essai").reset_index(drop=True)
    filled = int(edited[rcols].notna().all(axis=1).sum())
    st.progress(filled / len(edited), text=f"{filled} / {len(edited)} essais renseignés")
    st.download_button("Télécharger (CSV)", edited.to_csv(index=False).encode("utf-8"), "plan_taguchi.csv", "text/csv",
                       icon=":material/download:")


def run_analysis():
    t = plan["table"].copy()
    Y = t[rcols].apply(pd.to_numeric, errors="coerce")
    ok = Y.notna().all(axis=1)
    if ok.sum() < len(t):
        st.warning("Tous les essais doivent être renseignés pour analyser une table orthogonale "
                   f"({(~ok).sum()} essai(s) incomplet(s)).")
        return
    t["Moyenne"] = Y.mean(axis=1)
    c1, c2 = st.columns([1, 2.1], gap="large")
    with c1:
        crit_opts = ["Plus grand est meilleur", "Plus petit est meilleur", "Nominal est meilleur (cible)"]
        crit = st.radio("Objectif", crit_opts, key="tg_crit")
        target = st.number_input("Cible", value=float(np.round(t["Moyenne"].mean(), 3)), format="%.6g", key="tg_target",
                                 disabled=not crit.startswith("Nominal"))
        sn_ok = len(rcols) >= 2
        what = st.radio("Grandeur analysée", ["Moyenne de la réponse"] + (["Rapport signal / bruit (S/N)"] if sn_ok else []),
                        key="tg_what")
        if not sn_ok:
            st.caption("Le rapport S/N demande au moins 2 mesures par essai.")
        alpha = st.select_slider("Risque α", [0.01, 0.05, 0.10], 0.05, key="tg_alpha")
    if what.startswith("Rapport"):
        if crit.startswith("Plus grand"):
            if (Y <= 0).any().any():
                st.error("Le S/N « plus grand est meilleur » demande des réponses strictement positives.")
                return
            t["S/N"] = -10 * np.log10((1 / Y ** 2).mean(axis=1))
        elif crit.startswith("Plus petit"):
            t["S/N"] = -10 * np.log10((Y ** 2).mean(axis=1))
        else:
            s2 = Y.var(axis=1, ddof=1).replace(0, np.nan)
            t["S/N"] = 10 * np.log10(t["Moyenne"] ** 2 / s2)
        ycol, higher = "S/N", True
    else:
        ycol = "Moyenne"
        higher = crit.startswith("Plus grand")
    # effets moyens par niveau
    with c2:
        means = {f: t.groupby(f, sort=False)[ycol].mean() for f in fnames}
        allm = t[ycol].mean()
        cols = st.columns(min(len(fnames), 4))
        lo = min(m.min() for m in means.values())
        hi = max(m.max() for m in means.values())
        pad = 0.08 * (hi - lo or 1)
        for i, f in enumerate(fnames):
            lv = rows[i]["levels"]
            mv = [means[f].get(v, np.nan) for v in lv]
            fig = go.Figure(go.Scatter(x=lv, y=mv, mode="lines+markers", line=dict(color=ARDOISE, width=3),
                                       marker=dict(size=11, color=ORANGE)))
            fig.add_hline(y=allm, line=dict(color=GRIS, dash="dot"))
            layout(fig, f, "", f"Moyenne de {ycol if ycol == 'S/N' else yname}" if i == 0 else "", height=260, legend=False)
            fig.update_xaxes(type="category")
            fig.update_yaxes(range=[lo - pad, hi + pad])
            cols[i % len(cols)].plotly_chart(fig, width="stretch")
        st.caption("Moyenne de la grandeur analysée à chaque niveau de chaque facteur ; ligne pointillée : moyenne "
                   "générale. Plus l'écart entre niveaux est grand, plus le facteur est influent.")
    # ANOVA avec regroupement
    st.markdown("##### Analyse de la variance")
    n_runs = len(t)
    df_free = n_runs - 1 - sum(len(r["levels"]) - 1 for r in rows)
    pooled = st.multiselect("Facteurs regroupés dans l'erreur (pooling)", fnames, default=[], key=f"tg_pool_{plan['id']}",
                            help="Quand toutes les colonnes sont occupées, il ne reste aucun degré de liberté pour l'erreur : "
                                 "on regroupe dans l'erreur les facteurs dont l'effet est le plus faible.")
    if df_free <= 0 and not pooled:
        st.caption("Aucun degré de liberté libre pour l'erreur : regroupez les facteurs les moins influents pour obtenir "
                   "les tests F.")
    res = P.level_anova(t, fnames, ycol, pooled)
    st.dataframe(format_anova(res["anova"]), hide_index=True, width="stretch")
    an = res["anova"]
    if "p-value" in an:
        sig = an.loc[an["p-value"].notna() & (an["p-value"] <= alpha), "Source"].tolist()
        if sig:
            box(f"Facteurs significatifs au risque α = {alpha} : <b>{', '.join(sig)}</b>.")
        else:
            box(f"Aucun facteur significatif au risque α = {alpha}.", "info")
    # meilleur réglage (modèle additif)
    st.markdown("##### Meilleur réglage (modèle additif des effets principaux)")
    keep = [f for f in fnames if f not in pooled]
    best, pred = [], res["mean"]
    nominal = crit.startswith("Nominal") and ycol == "Moyenne"
    for i, f in enumerate(fnames):
        m = means[f]
        if nominal:
            v = (m - target).abs().idxmin()
        else:
            v = m.idxmax() if higher else m.idxmin()
        best.append({"Facteur": f, "Niveau retenu": v, f"Moyenne à ce niveau ({ycol})": fmt(m[v]),
                     "Pris en compte": "oui" if f in keep else "non (regroupé)"})
        if f in keep:
            pred += m[v] - res["mean"]
    st.dataframe(pd.DataFrame(best), hide_index=True, width="stretch")
    box(f"Valeur prédite au réglage retenu ({ycol}) : <b>{fmt(pred)}</b>. Le modèle additif suppose les interactions "
        "négligeables : confirmez ce réglage par des essais de confirmation.", "ok")
    if nominal:
        st.caption("Objectif nominal : chaque facteur est placé au niveau dont la moyenne est la plus proche de la cible ; "
                   "en pratique, on réduit d'abord la dispersion (S/N), puis on ajuste la moyenne avec un facteur "
                   "d'ajustement qui n'influe pas sur le S/N.")


with tab_a:
    run_analysis()

method(r"""
- **Tables orthogonales** : dans chaque colonne, chaque niveau apparaît le même nombre de fois, et pour deux colonnes
  quelconques chaque couple de niveaux apparaît le même nombre de fois. Les effets des facteurs s'estiment donc séparément.
- **L4, L8, L16** : 2 niveaux (1 = bas, 2 = haut) ; ce sont des fractions de plans 2ᵏ. **L9** : 3 niveaux, 4 colonnes.
- **Interactions (tables à 2 niveaux)** : l'interaction des colonnes a et b se lit dans la colonne a ⊕ b (OU exclusif des
  numéros, par exemple 1 ⊕ 2 = 3, 2 ⊕ 4 = 6).
- **Rapport signal / bruit** (n mesures par essai) :
  plus grand est meilleur $S/N = -10\log_{10}\big(\tfrac1n\sum 1/y_i^2\big)$ ;
  plus petit est meilleur $S/N = -10\log_{10}\big(\tfrac1n\sum y_i^2\big)$ ;
  nominal est meilleur $S/N = 10\log_{10}(\bar y^2/s^2)$. On cherche toujours à **maximiser** le S/N.
- **ANOVA** : somme des carrés d'un facteur $SC = \sum_\ell n_\ell(\bar y_\ell - \bar y)^2$, avec (niveaux − 1) ddl.
  Le **regroupement** (pooling) place dans l'erreur les facteurs aux effets les plus faibles.
- **Prédiction** au réglage retenu : $\hat y = \bar y + \sum_{\text{facteurs retenus}} (\bar y_{\text{niveau}} - \bar y)$.
""")
