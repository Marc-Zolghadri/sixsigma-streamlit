# titre: Résolution, biais, linéarité
# icone: :material/straighten:
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st
from scipy import stats

from lib.data import table_input, numeric_columns, series_input
from lib.plots import layout, FONT
from lib.spc import D2, D3_
from lib.ui import header, box, fmt, fmt_p, method, ARDOISE, ORANGE, ROUGE, VERT, GRIS_CLAIR

header("Résolution, biais et linéarité d'un instrument",
       "Compléments à l'étude R&R : l'instrument voit-il assez finement ? Est-il juste ? Sa justesse dépend-elle "
       "de la taille mesurée ?")

DSET = "MSPR TD6 - Systeme de mesure"
t_res, t_bias, t_lin = st.tabs(["Résolution", "Biais (justesse)", "Linéarité"])

# ───────────────────────────── Résolution ─────────────────────────────
with t_res:
    left, right = st.columns([1, 2], gap="large")
    with left:
        df, _ = table_input("res", DSET, "Resolution pied a coulisse")
        if df is not None:
            cols = list(df.columns)
            nums = numeric_columns(df)
            part = st.selectbox("Colonne pièce", cols, index=cols.index("Pièce") if "Pièce" in cols else 0, key="res_p")
            mopts = [c for c in nums if c != part and c.lower() not in ("essai", "répétition", "trial")]
            mdef = next((i for i, c in enumerate(mopts) if c.lower().startswith(("mesure", "measure"))), 0)
            meas = st.selectbox("Colonne mesure", mopts, index=mdef, key="res_m")
    if df is not None:
        d = pd.DataFrame({"P": df[part], "Y": pd.to_numeric(df[meas], errors="coerce")}).dropna()
        g = d.groupby("P", sort=False)["Y"]
        n = g.size()
        if n.min() < 2 or n.nunique() != 1 or n.iloc[0] > 25:
            st.error("Chaque pièce doit être mesurée le même nombre de fois (2 à 25).")
        else:
            k = int(n.iloc[0])
            xb, rr = g.mean().to_numpy(), (g.max() - g.min()).to_numpy()
            rbar, xbb = rr.mean(), xb.mean()
            d2, d3 = D2[k], D3_[k]
            ucl_r, lcl_r = rbar * (1 + 3 * d3 / d2), max(0, rbar * (1 - 3 * d3 / d2))
            a2 = 3 / (d2 * np.sqrt(k))
            ucl_x, lcl_x = xbb + a2 * rbar, xbb - a2 * rbar
            vals = np.sort(d["Y"].unique())
            diffs = np.diff(vals)
            step = diffs[diffs > 1e-12].min() if (diffs > 1e-12).any() else float("nan")
            zero = int((rr < step / 2).sum()) if step == step else len(rr)
            nlev = int(np.floor(ucl_r / step)) + 1 if step == step else 1
            ok = zero / len(rr) <= 0.25 and nlev >= 5
            out_x = int(((xb > ucl_x) | (xb < lcl_x)).sum())
            with right:
                c = st.columns(4)
                c[0].metric("Plus petit écart lu (résolution apparente)", fmt(step))
                c[1].metric("Étendues nulles", f"{zero} / {len(rr)}")
                c[2].metric("Valeurs possibles de R sous la LCS", nlev)
                c[3].metric("Moyennes hors limites", f"{out_x} / {len(xb)}")
                if ok:
                    box(f"<b>Résolution suffisante</b> : {zero} étendue(s) nulle(s) sur {len(rr)} (≤ 25 %) et {nlev} valeurs "
                        f"possibles de R sous la limite. {out_x} pièce(s) sur {len(xb)} sortent de la carte X̄ : "
                        "l'instrument distingue les pièces (c'est ce que l'on souhaite ici).", "ok")
                else:
                    box(f"<b>Résolution insuffisante</b> : {zero} étendue(s) nulle(s) sur {len(rr)} et {nlev} valeur(s) "
                        "possible(s) de R sous la limite. L'instrument ne « voit » pas la variation : R̄ est sous-estimé "
                        "et les cartes de surveillance auraient des limites trop étroites.")
                fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.1,
                                    subplot_titles=("Moyennes par pièce X̄", "Étendues par pièce R"))
                xs = np.arange(1, len(xb) + 1)
                for row, y, u, l, cl in ((1, xb, ucl_x, lcl_x, xbb), (2, rr, ucl_r, lcl_r, rbar)):
                    fig.add_scatter(x=xs, y=y, mode="lines+markers", line=dict(color=ARDOISE), row=row, col=1,
                                    showlegend=False, marker=dict(color=[ROUGE if (v > u or v < l) else ARDOISE for v in y]))
                    for yy, col, dash in ((u, ROUGE, "dash"), (l, ROUGE, "dash"), (cl, VERT, "solid")):
                        fig.add_hline(y=yy, line=dict(color=col, dash=dash), row=row, col=1)
                fig.update_layout(height=520, font=FONT, plot_bgcolor="white", margin=dict(l=50, r=20, t=40, b=40))
                fig.update_xaxes(showgrid=True, gridcolor=GRIS_CLAIR, title="Pièce", row=2, col=1)
                fig.update_yaxes(showgrid=True, gridcolor=GRIS_CLAIR)
                st.plotly_chart(fig, width="stretch")
                st.caption(f"n = {k} mesures par pièce ; R̄ = {fmt(rbar)}, LCS(R) = {fmt(ucl_r)} ; "
                           f"X̄̄ = {fmt(xbb)}, limites X̄ = [{fmt(lcl_x)} ; {fmt(ucl_x)}].")

# ───────────────────────────── Biais ─────────────────────────────
with t_bias:
    left, right = st.columns([1, 2], gap="large")
    with left:
        x = series_input("bias", "Mesures répétées d'un étalon", DSET, "Biais cale etalon 1 mm", "Mesure (mm)")
        ref = st.number_input("Valeur de référence de l'étalon", value=1.0, format="%.6g", key="bias_ref")
        tolb = st.number_input("Tolérance de la caractéristique (facultatif)", 0.0, value=0.0, format="%.6g", key="bias_tol")
        alpha = st.select_slider("Niveau α", [0.01, 0.05, 0.10], 0.05, key="bias_a")
    if x is not None and len(x) >= 2:
        x = np.asarray(x, float)
        n, m, s = len(x), x.mean(), x.std(ddof=1)
        bias = m - ref
        se = s / np.sqrt(n)
        t = bias / se if se > 0 else float("inf")
        pv = 2 * stats.t.sf(abs(t), n - 1)
        q = stats.t.ppf(1 - alpha / 2, n - 1)
        with right:
            c = st.columns(4)
            c[0].metric("Moyenne des lectures", fmt(m))
            c[1].metric("Biais = moyenne − référence", fmt(bias))
            c[2].metric("t", fmt(t, 3))
            c[3].metric("p-value", fmt_p(pv))
            if pv <= alpha:
                box(f"<b>Biais significatif</b> (p = {fmt_p(pv)} ≤ {alpha}) : l'instrument lit en moyenne "
                    f"{fmt(abs(bias))} {'de trop' if bias > 0 else 'de moins'}. Il faut le recaler ou corriger les lectures.")
            else:
                box(f"<b>Biais non significatif</b> (p = {fmt_p(pv)} > {alpha}) : rien ne permet de dire que "
                    "l'instrument est faux sur cette plage.", "ok")
            st.markdown(f"IC à {100 * (1 - alpha):g} % du biais : [{fmt(bias - q * se)} ; {fmt(bias + q * se)}] ; "
                        f"répétabilité s = {fmt(s)} ({n} lectures)."
                        + (f" Biais = {abs(bias) / tolb * 100:.1f} % de la tolérance." if tolb > 0 else ""))
            fig = go.Figure()
            fig.add_histogram(x=x, marker_color=ARDOISE, opacity=.7, name="Lectures")
            fig.add_vline(x=ref, line=dict(color=VERT, width=3), annotation_text="Référence")
            fig.add_vline(x=m, line=dict(color=ORANGE, width=3, dash="dash"), annotation_text="Moyenne")
            st.plotly_chart(layout(fig, "Lectures de l'étalon", "Mesure", "Effectif", height=320, legend=False),
                            width="stretch")

# ───────────────────────────── Linéarité ─────────────────────────────
with t_lin:
    left, right = st.columns([1, 2], gap="large")
    with left:
        df, _ = table_input("lin", DSET, "Biais cale etalon 1 mm")
        if df is not None:
            nums = numeric_columns(df, 2)
            refc = st.selectbox("Colonne valeur de référence", nums,
                                index=nums.index("Référence (mm)") if "Référence (mm)" in nums else 0, key="lin_ref")
            mc = st.selectbox("Colonne mesure", [c for c in nums if c != refc], key="lin_m")
            pv_proc = st.number_input("Variation du procédé 6σ (facultatif)", 0.0, value=0.0, format="%.6g", key="lin_pv")
    if df is not None:
        d = pd.DataFrame({"R": pd.to_numeric(df[refc], errors="coerce"), "Y": pd.to_numeric(df[mc], errors="coerce")}).dropna()
        d["B"] = d["Y"] - d["R"]
        with right:
            if d["R"].nunique() < 2:
                st.info("Une seule valeur de référence : la linéarité demande plusieurs étalons de tailles différentes "
                        "(5 étalons répartis sur la plage, mesurés 10 à 12 fois chacun). Utilisez l'onglet Biais.")
            else:
                res = stats.linregress(d["R"], d["B"])
                c = st.columns(4)
                c[0].metric("Pente (biais / référence)", fmt(res.slope))
                c[1].metric("p-value de la pente", fmt_p(res.pvalue))
                c[2].metric("Ordonnée à l'origine", fmt(res.intercept))
                c[3].metric("R²", fmt(res.rvalue**2, 3))
                if res.pvalue <= 0.05:
                    box("<b>Problème de linéarité</b> : le biais change significativement avec la taille mesurée. "
                        + (f"Linéarité = |pente| × 6σ = {fmt(abs(res.slope) * pv_proc)}, soit {abs(res.slope) * 100:.2f} % "
                           "de la variation du procédé." if pv_proc > 0 else ""))
                else:
                    box("<b>Pas de problème de linéarité</b> : le biais ne dépend pas significativement de la taille "
                        "mesurée. Vérifiez encore que le biais moyen est nul (onglet Biais).", "ok")
                fig = go.Figure()
                fig.add_scatter(x=d["R"], y=d["B"], mode="markers", marker=dict(color=ARDOISE, size=8), name="Biais")
                avg = d.groupby("R")["B"].mean()
                fig.add_scatter(x=avg.index, y=avg.values, mode="markers", marker=dict(color=ORANGE, size=12,
                                symbol="diamond"), name="Biais moyen")
                xx = np.linspace(d["R"].min(), d["R"].max(), 50)
                fig.add_scatter(x=xx, y=res.intercept + res.slope * xx, mode="lines", line=dict(color=ORANGE),
                                name="Droite de régression")
                fig.add_hline(y=0, line=dict(color=VERT, dash="dash"))
                st.plotly_chart(layout(fig, "Biais en fonction de la valeur de référence", "Référence", "Biais",
                                       height=360), width="stretch")

method(r"""
**Résolution.** On mesure plusieurs fois chaque pièce et on trace les cartes $\bar X$ et $R$ par pièce. La résolution est
insuffisante si plus d'un quart des étendues sont nulles, ou si moins de 5 valeurs différentes de $R$ sont possibles sous
la LCS (règle de Wheeler). Règle des 10 % : la résolution doit valoir au plus le dixième de la tolérance ou de la
variation du procédé. Ici, contrairement à la surveillance, il est **normal** que des moyennes sortent de la carte $\bar X$ :
les limites viennent de la répétabilité, et l'on veut que l'instrument distingue les pièces.

**Biais (justesse).** Un étalon de valeur connue est mesuré $n$ fois (10 au moins). Biais $= \bar x - $ référence ;
test de Student $t = \text{biais}/(s/\sqrt n)$ à $n-1$ degrés de liberté. Si la mesure est **destructive**, on compare
deux groupes d'éprouvettes issues du même lot, l'un mesuré par l'instrument de référence : test de Student à deux
échantillons (page *Test · deux moyennes*) et test F des variances (page *Test · deux variances*).

**Linéarité.** Plusieurs étalons couvrant la plage d'utilisation ; on régresse le biais sur la valeur de référence.
Une pente significative signifie que la justesse change avec la taille mesurée.
""")
