# titre: Gage R&R croisé
# icone: :material/precision_manufacturing:
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from scipy import stats

from lib.data import table_input, numeric_columns
from lib.plots import layout
from lib.spc import D2
from lib.ui import header, box, fmt, method, ARDOISE, ORANGE, BLEU, VERT, GRIS

# d₂* pour une seule étendue (g = 1) de m valeurs (tables AIAG) ; au-delà de 20, d₂ suffit
_D2S = {2: 1.41, 3: 1.91, 4: 2.24, 5: 2.48, 6: 2.67, 7: 2.83, 8: 2.96, 9: 3.08, 10: 3.18, 11: 3.27, 12: 3.35,
        13: 3.42, 14: 3.49, 15: 3.55, 16: 3.61, 17: 3.66, 18: 3.71, 19: 3.76, 20: 3.81}


def d2_star(m: int) -> float:
    return _D2S.get(m, D2.get(m, 3.93))

header("Étude Gage R&R croisée",
       "Évaluer si le système de mesure est adapté : répétabilité (instrument) et reproductibilité (opérateurs).")

left, right = st.columns([1, 1.7], gap="large")
with left:
    df, _ = table_input("grr", "ISAE-Supmeca-MZ-GR&R-Crossed")
    if df is None:
        st.stop()
    cols = list(df.columns)

    def _ix(name, fallback):
        return cols.index(name) if name in cols else fallback
    part = st.selectbox("Colonne pièce", cols, index=_ix("Pièce", 0), key="grr_part")
    op = st.selectbox("Colonne opérateur", cols, index=_ix("Opérateur", min(1, len(cols) - 1)), key="grr_op")
    nums = numeric_columns(df)
    meas = st.selectbox("Colonne mesure", nums, index=nums.index("Mesure (mm)") if "Mesure (mm)" in nums else 0,
                        key="grr_meas")
    tol_default = 0.0
    if "Tolérance (mm)" in cols:
        tv = pd.to_numeric(df["Tolérance (mm)"], errors="coerce").dropna()
        tol_default = float(tv.iloc[0]) if len(tv) else 0.0
    tol = st.number_input("Tolérance (LSS − LSI), facultatif", 0.0, value=tol_default, format="%.6g", key="grr_tol")
    meth = st.radio("Méthode de calcul", ["ANOVA (Minitab)", "Moyennes et étendues (AIAG)"], key="grr_meth",
                    help="La méthode des moyennes et étendues est celle du manuel MSA de l'AIAG et du cours MSPR ; "
                         "elle ne sépare pas l'interaction pièce × opérateur.")
    aiag = meth.startswith("Moyennes")
    k = st.radio("Étendue de l'étude", ["6 σ", "5,15 σ"], horizontal=True, key="grr_k")
    kk = 6.0 if k == "6 σ" else 5.15

d = pd.DataFrame({"P": df[part].astype(str), "O": df[op].astype(str), "Y": pd.to_numeric(df[meas], errors="coerce")}).dropna()
p, o = d["P"].nunique(), d["O"].nunique()
cnt = d.groupby(["P", "O"]).size()
if p < 2 or o < 2 or cnt.min() < 2 or cnt.nunique() != 1 or len(cnt) != p * o:
    st.error("Plan croisé équilibré requis : chaque opérateur mesure chaque pièce le même nombre de fois (≥ 2).")
    st.stop()
r = int(cnt.iloc[0])
g = d["Y"].mean()
mp = d.groupby("P")["Y"].mean()
mo = d.groupby("O")["Y"].mean()
mpo = d.groupby(["P", "O"])["Y"].mean()
ssp = o * r * ((mp - g) ** 2).sum()
sso = p * r * ((mo - g) ** 2).sum()
sspo = r * ((mpo - mpo.index.get_level_values(0).map(mp).values - mpo.index.get_level_values(1).map(mo).values + g) ** 2).sum()
sst = ((d["Y"] - g) ** 2).sum()
sse = sst - ssp - sso - sspo
dfp, dfo, dfpo, dfe = p - 1, o - 1, (p - 1) * (o - 1), p * o * (r - 1)
msp, mso, mspo, mse = ssp / dfp, sso / dfo, sspo / dfpo, sse / dfe
F_po = mspo / mse
p_po = stats.f.sf(F_po, dfpo, dfe)
anova = [("Pièce", dfp, ssp, msp, msp / mspo, stats.f.sf(msp / mspo, dfp, dfpo)),
         ("Opérateur", dfo, sso, mso, mso / mspo, stats.f.sf(mso / mspo, dfo, dfpo)),
         ("Pièce × Opérateur", dfpo, sspo, mspo, F_po, p_po),
         ("Répétabilité", dfe, sse, mse, None, None)]
pooled = p_po > 0.25
if pooled:  # interaction non significative : on la regroupe avec l'erreur
    mse_r = (sspo + sse) / (dfpo + dfe)
    var_rep = mse_r
    var_op = max(0, (mso - mse_r) / (p * r))
    var_int = 0.0
    var_part = max(0, (msp - mse_r) / (o * r))
else:
    var_rep = mse
    var_op = max(0, (mso - mspo) / (p * r))
    var_int = max(0, (mspo - mse) / r)
    var_part = max(0, (msp - mspo) / (o * r))
if aiag:
    # Méthode des moyennes et étendues (AIAG MSA, 4e éd.)
    rbar_o = d.groupby(["O", "P"])["Y"].agg(lambda v: v.max() - v.min()).groupby("O").mean()
    rbb = rbar_o.mean()
    xdiff = mo.max() - mo.min()
    rp = mp.max() - mp.min()
    var_rep = (rbb / D2[r]) ** 2 if r in D2 else float(d.groupby(["P", "O"])["Y"].var().mean())
    var_op = max(0.0, (xdiff / d2_star(o)) ** 2 - var_rep / (p * r))
    var_int = 0.0
    var_part = (rp / d2_star(p)) ** 2
var_repro = var_op + var_int
var_grr = var_rep + var_repro
var_tot = var_grr + var_part
comp = [("R&R total du système de mesure", var_grr), ("  Répétabilité (instrument)", var_rep),
        ("  Reproductibilité (opérateurs)", var_repro), ("    Opérateur", var_op),
        ("    Pièce × Opérateur", var_int), ("Variation pièce à pièce", var_part), ("Variation totale", var_tot)]
tab = pd.DataFrame({
    "Source": [c for c, _ in comp],
    "Variance": [fmt(v) for _, v in comp],
    "% contribution": [f"{v / var_tot * 100:.2f}" for _, v in comp],
    "Écart-type": [fmt(np.sqrt(v)) for _, v in comp],
    f"Variation d'étude ({k})": [fmt(kk * np.sqrt(v)) for _, v in comp],
    "% variation d'étude": [f"{np.sqrt(v / var_tot) * 100:.2f}" for _, v in comp],
})
if tol > 0:
    tab["% tolérance"] = [f"{kk * np.sqrt(v) / tol * 100:.2f}" for _, v in comp]
pct = np.sqrt(var_grr / var_tot) * 100
ndc = max(1, int(np.floor(1.41 * np.sqrt(var_part / var_grr)))) if var_grr > 0 else 99

with right:
    c = st.columns(4 if tol > 0 else 3)
    c[0].metric("% R&R (variation d'étude)", f"{pct:.1f} %")
    c[1].metric("Nombre de catégories distinctes", ndc)
    ratio = np.sqrt(var_grr / var_part) if var_part > 0 else float("inf")
    c[2].metric("σ R&R / σ pièces", fmt(ratio, 3),
                help="Rapport utilisé dans le cours MSPR : au-delà de 1, l'instrument varie plus que les pièces.")
    if tol > 0:
        c[3].metric("% R&R / tolérance", f"{kk * np.sqrt(var_grr) / tol * 100:.1f} %")
    verdict = ("acceptable (< 10 %)" if pct < 10 else "acceptable sous conditions (10 – 30 %)" if pct <= 30
               else "non acceptable (> 30 %)")
    box(f"Système de mesure <b>{verdict}</b> selon le critère AIAG. Nombre de catégories distinctes = {ndc} "
        f"({'≥ 5 : discrimination suffisante' if ndc >= 5 else '< 5 : le système ne distingue pas assez les pièces'}).",
        "ok" if pct < 10 and ndc >= 5 else "")
    st.dataframe(tab, hide_index=True, width="stretch")
    if aiag:
        st.caption(f"R̄̄ = {fmt(rbb)} ; X̄diff (opérateurs) = {fmt(xdiff)} ; Rp (moyennes des pièces) = {fmt(rp)} ; "
                   f"d₂({r}) = {D2.get(r, '—')}, d₂*({o}) = {d2_star(o)}, d₂*({p}) = {d2_star(p)}.")
    with st.expander("Tableau d'ANOVA", icon=":material/table:"):
        st.dataframe(pd.DataFrame([(s, df_, fmt(ss), fmt(ms), fmt(f, 4) if f else "", f"{pv:.4f}" if pv is not None else "")
                                   for s, df_, ss, ms, f, pv in anova],
                                  columns=["Source", "ddl", "SC", "CM", "F", "p-value"]), hide_index=True, width="stretch")
        st.caption("Interaction pièce × opérateur " + ("non significative (p > 0,25) : regroupée avec la répétabilité."
                                                      if pooled else "conservée dans le modèle (p ≤ 0,25)."))
    t1, t2, t3 = st.tabs(["Composantes", "Mesures par pièce", "Interaction"])
    with t1:
        labels = ["R&R total", "Répétabilité", "Reproductibilité", "Pièce à pièce"]
        vals = [var_grr, var_rep, var_repro, var_part]
        fig = go.Figure()
        fig.add_bar(x=labels, y=[v / var_tot * 100 for v in vals], name="% contribution", marker_color=ARDOISE)
        fig.add_bar(x=labels, y=[np.sqrt(v / var_tot) * 100 for v in vals], name="% variation d'étude", marker_color=ORANGE)
        st.plotly_chart(layout(fig, "", "", "%", height=340), width="stretch")
    colors = [ARDOISE, ORANGE, BLEU, VERT, GRIS]
    with t2:
        fig = go.Figure()
        for i, (oo, dd) in enumerate(d.groupby("O")):
            fig.add_scatter(x=dd["P"], y=dd["Y"], mode="markers", name=oo, marker=dict(color=colors[i % 5], size=8, opacity=.75))
        st.plotly_chart(layout(fig, "Mesures par pièce et par opérateur", "Pièce", meas, height=360), width="stretch")
    with t3:
        fig = go.Figure()
        m = mpo.unstack()
        for i, oo in enumerate(m.columns):
            fig.add_scatter(x=m.index, y=m[oo], mode="lines+markers", name=oo, line=dict(color=colors[i % 5]))
        st.plotly_chart(layout(fig, "Moyenne par pièce pour chaque opérateur (lignes parallèles = pas d'interaction)",
                               "Pièce", meas, height=360), width="stretch")

method(r"""
Plan croisé : $p$ pièces × $o$ opérateurs × $r$ répétitions. Les variances sont estimées à partir des carrés moyens de l'ANOVA :
$\sigma^2_{rép} = CM_E$, $\sigma^2_{op} = \dfrac{CM_O - CM_{PO}}{pr}$, $\sigma^2_{PO} = \dfrac{CM_{PO}-CM_E}{r}$, $\sigma^2_{pièce} = \dfrac{CM_P - CM_{PO}}{or}$
(valeurs négatives ramenées à 0 ; interaction regroupée avec l'erreur si p > 0,25, comme Minitab).

**Méthode des moyennes et étendues (AIAG)** : $\sigma_{rép} = \bar{\bar R}/d_2(r)$ ;
$\sigma_{op} = \sqrt{(\bar X_{diff}/d_2^*(o))^2 - \sigma^2_{rép}/(p\,r)}$ ; $\sigma_{pièce} = R_p/d_2^*(p)$, où
$\bar X_{diff}$ est l'étendue des moyennes des opérateurs et $R_p$ celle des moyennes des pièces. Elle ne sépare pas
l'interaction pièce × opérateur (ANOVA nécessaire pour cela).

Critères AIAG : % R&R < 10 % acceptable, 10 à 30 % selon l'usage, > 30 % à améliorer ; nombre de catégories distinctes
$= \lfloor 1{,}41\,\sigma_{pièce}/\sigma_{R\&R} \rfloor \ge 5$.
""")
