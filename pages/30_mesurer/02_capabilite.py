# titre: Capabilité
# icone: :material/target:
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from scipy import stats

from lib.data import table_input, numeric_columns, as_numeric
from lib.plots import layout, _rgba
from lib.spc import D2, sigma_within
from lib.ui import header, box, fmt, method, ARDOISE, ORANGE, BLEU, ROUGE

header("Capabilité d'un procédé", "Comparer la variabilité du procédé aux spécifications : Cp, Cpk, Pp, Ppk, PPM, niveaux Z.")

left, right = st.columns([1, 1.7], gap="large")
with left:
    how = st.segmented_control("Saisie", ["Données", "Paramètres"], default="Données", key="cap_how") or "Données"
    x = None
    if how == "Données":
        df, _ = table_input("cap", "ISAE-Supmeca-MZ-Capability-RepairTimes", "Donnees en une colonne")
        if df is None:
            st.stop()
        nums = numeric_columns(df)
        col = st.selectbox("Mesure", nums, key="cap_col")
        sg = st.radio("Sous-groupes (pour σ intra)", ["Mesures individuelles (MR̄/d₂)", "Taille de sous-groupe constante",
                                                      "Colonne d'identifiant de sous-groupe"], key="cap_sg")
        x = as_numeric(df, col).to_numpy()
        groups = None
        if sg.startswith("Taille"):
            k = st.number_input("Taille des sous-groupes", 2, 25, 5, key="cap_k")
            m = len(x) // k
            groups = [x[i * k:(i + 1) * k] for i in range(m)]
        elif sg.startswith("Colonne"):
            gc = st.selectbox("Colonne des sous-groupes", [c for c in df.columns if c != col], key="cap_gc")
            t = pd.DataFrame({"v": pd.to_numeric(df[col], errors="coerce"), "g": df[gc]}).dropna()
            groups = [d["v"].to_numpy() for _, d in t.groupby("g", sort=False)]
        mean = x.mean()
        s_overall = x.std(ddof=1)
        s_within, how_within = sigma_within(x, groups)
    else:
        mean = st.number_input("Moyenne μ", value=5.0, format="%.6g", key="cap_mu")
        s_within = st.number_input("σ intra (court terme)", value=0.4, min_value=1e-12, format="%.6g", key="cap_sw")
        s_overall = st.number_input("σ global (long terme)", value=0.5, min_value=1e-12, format="%.6g", key="cap_so")
        how_within = "saisi"
    st.markdown("**Spécifications**")
    c = st.columns(3)
    use_lsl = c[0].checkbox("LSI", value=True, key="cap_ul")
    use_usl = c[1].checkbox("LSS", value=True, key="cap_uu")
    use_tgt = c[2].checkbox("Cible", value=False, key="cap_ut")
    c = st.columns(3)
    lsl = c[0].number_input("LSI", value=float(round(mean - 4 * s_overall, 2)), format="%.6g", key="cap_lsl",
                            disabled=not use_lsl)
    usl = c[1].number_input("LSS", value=float(round(mean + 4 * s_overall, 2)), format="%.6g", key="cap_usl",
                            disabled=not use_usl)
    tgt = c[2].number_input("Cible", value=float(round(mean, 2)), format="%.6g", key="cap_tgt", disabled=not use_tgt)
    lsl = lsl if use_lsl else None
    usl = usl if use_usl else None
    if lsl is None and usl is None:
        st.error("Indiquez au moins une limite de spécification.")
        st.stop()
    if lsl is not None and usl is not None and lsl >= usl:
        st.error("La LSI doit être inférieure à la LSS.")
        st.stop()


def indices(sig):
    out = {}
    if lsl is not None and usl is not None:
        out["C"] = (usl - lsl) / (6 * sig)
    cpl = (mean - lsl) / (3 * sig) if lsl is not None else None
    cpu = (usl - mean) / (3 * sig) if usl is not None else None
    out["CL"], out["CU"] = cpl, cpu
    out["Ck"] = min(v for v in (cpl, cpu) if v is not None)
    pl = stats.norm.cdf((lsl - mean) / sig) if lsl is not None else 0.0
    pu = stats.norm.sf((usl - mean) / sig) if usl is not None else 0.0
    out["ppm_l"], out["ppm_u"], out["ppm"] = pl * 1e6, pu * 1e6, (pl + pu) * 1e6
    out["Z"] = stats.norm.isf(pl + pu) if 0 < pl + pu < 1 else np.inf
    return out


w, o = indices(s_within), indices(s_overall)

with right:
    cc = st.columns(4)
    cc[0].metric("Cp", fmt(w.get("C"), 3) if "C" in w else "—")
    cc[1].metric("Cpk", fmt(w["Ck"], 3))
    cc[2].metric("Pp", fmt(o.get("C"), 3) if "C" in o else "—")
    cc[3].metric("Ppk", fmt(o["Ck"], 3))
    ck = o["Ck"]
    verdict = ("capable (Ppk ≥ 1,33)" if ck >= 1.33 else "juste capable (1 ≤ Ppk < 1,33)" if ck >= 1
               else "non capable (Ppk < 1)")
    box(f"Le procédé est <b>{verdict}</b>. Hors tolérance attendus (long terme) : <b>{fmt(o['ppm'], 1)} PPM</b>"
        f" ({fmt(o['ppm'] / 1e4, 4)} %). Z bench long terme = {fmt(o['Z'], 3)}, "
        f"niveau sigma ≈ {fmt(o['Z'] + 1.5, 3)} (convention du décalage de 1,5σ).",
        "ok" if ck >= 1.33 else "")

    lo = min([mean - 4.5 * s_overall] + [v for v in (lsl, usl) if v is not None])
    hi = max([mean + 4.5 * s_overall] + [v for v in (lsl, usl) if v is not None])
    xs = np.linspace(lo, hi, 500)
    fig = go.Figure()
    if x is not None:
        fig.add_histogram(x=x, histnorm="probability density", marker_color=_rgba(ARDOISE, .55),
                          marker_line=dict(color="white", width=1), name="Données")
    fig.add_scatter(x=xs, y=stats.norm(mean, s_within).pdf(xs), name="Normale σ intra", line=dict(color=BLEU, width=2.5))
    fig.add_scatter(x=xs, y=stats.norm(mean, s_overall).pdf(xs), name="Normale σ global",
                    line=dict(color=ORANGE, width=2.5, dash="dash"))
    for v, lab in ((lsl, "LSI"), (usl, "LSS")):
        if v is not None:
            fig.add_vline(x=v, line=dict(color=ROUGE, width=2.5), annotation_text=lab)
    if use_tgt:
        fig.add_vline(x=tgt, line=dict(color="#2E8B57", dash="dot"), annotation_text="Cible")
    st.plotly_chart(layout(fig, "Distribution et spécifications", "", "Densité", height=400), width="stretch")

    rows = [("Moyenne", fmt(mean), ""), ("Écart-type", fmt(s_within), fmt(s_overall)),
            ("Indice bilatéral (Cp / Pp)", fmt(w.get("C"), 3) if "C" in w else "—", fmt(o.get("C"), 3) if "C" in o else "—"),
            ("Indice côté LSI (Cpl / Ppl)", fmt(w["CL"], 3) if w["CL"] is not None else "—", fmt(o["CL"], 3) if o["CL"] is not None else "—"),
            ("Indice côté LSS (Cpu / Ppu)", fmt(w["CU"], 3) if w["CU"] is not None else "—", fmt(o["CU"], 3) if o["CU"] is not None else "—"),
            ("PPM < LSI (attendus)", fmt(w["ppm_l"], 1), fmt(o["ppm_l"], 1)),
            ("PPM > LSS (attendus)", fmt(w["ppm_u"], 1), fmt(o["ppm_u"], 1)),
            ("PPM total (attendus)", fmt(w["ppm"], 1), fmt(o["ppm"], 1)),
            ("Z bench", fmt(w["Z"], 3), fmt(o["Z"], 3))]
    if use_tgt:
        cpm = (usl - lsl) / (6 * np.sqrt(s_overall**2 + (mean - tgt) ** 2)) if lsl is not None and usl is not None else None
        rows.append(("Cpm (Taguchi)", "", fmt(cpm, 3) if cpm else "—"))
    st.dataframe(pd.DataFrame(rows, columns=["", "Intra (court terme)", "Global (long terme)"]), hide_index=True,
                 width="stretch")
    if x is not None:
        obs = ((x < lsl).sum() if lsl is not None else 0) + ((x > usl).sum() if usl is not None else 0)
        p_norm = stats.shapiro(x).pvalue if len(x) <= 5000 else np.nan
        st.caption(f"σ intra estimé par {how_within}. Observé hors tolérance : {obs} / {len(x)} "
                   f"({obs / len(x) * 1e6:.0f} PPM). Normalité (Shapiro-Wilk) : p = {p_norm:.4f}"
                   + (" → les données ne semblent pas normales : les PPM calculés sont peu fiables." if p_norm < 0.05 else "."))

method(r"""
- $C_p = \dfrac{LSS-LSI}{6\sigma_{intra}}$ (potentiel) ; $C_{pk} = \min\left(\dfrac{\mu-LSI}{3\sigma_{intra}},\ \dfrac{LSS-\mu}{3\sigma_{intra}}\right)$ (réel, tient compte du centrage).
- $P_p$, $P_{pk}$ : mêmes formules avec l'écart-type **global** $s$ (performance long terme).
- σ intra : $\overline{MR}/1{,}128$ pour des valeurs individuelles, $\bar R/d_2$ ou écart-type groupé pour des sous-groupes.
- Les PPM attendus supposent la **normalité** et un procédé **stable** (vérifier avec une carte de contrôle).
- Repères : ≥ 1,33 capable ; ≥ 1,67 très bon ; 2,0 correspond au « Six Sigma » court terme.
""")
