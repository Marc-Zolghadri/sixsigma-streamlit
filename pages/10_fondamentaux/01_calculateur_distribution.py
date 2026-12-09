# titre: Calculateur de distribution
# icone: :material/calculate:
import numpy as np
import streamlit as st

from lib.distributions import loi_inputs
from lib.plots import density_plot
from lib.ui import header, box, fmt, method

header("Calculateur de distribution",
       "Calculer une probabilité ou un quantile pour une loi de probabilité, avec la zone correspondante sur le graphique.")

left, right = st.columns([1, 1.6], gap="large")
with left:
    loi, params, d = loi_inputs("calc")
    st.caption(loi.usage)
    mode = st.radio("Calcul", ["P(X ≤ x)", "P(X ≥ x)", "P(a ≤ X ≤ b)", "P(X ≤ a ou X ≥ b)",
                               "Quantile : x tel que P(X ≤ x) = p", "Intervalle central de probabilité p"],
                    key="calc_mode")
    disc = loi.discrete
    mean = d.mean()
    sd = d.std()
    center = float(np.round(mean, 4)) if np.isfinite(mean) else 0.0
    spread = float(sd) if np.isfinite(sd) and sd > 0 else 1.0

    if mode in ("P(X ≤ x)", "P(X ≥ x)"):
        x = st.number_input("x", value=float(np.round(center + spread, 2)) if not disc else float(round(center)),
                            step=1.0 if disc else 0.1, format="%.4g", key="calc_x")
        if disc:
            x = np.floor(x) if mode == "P(X ≤ x)" else np.ceil(x)
        if mode == "P(X ≤ x)":
            prob, regions, lab = d.cdf(x), [(None, x)], f"P(X ≤ {fmt(x)})"
        else:
            prob = d.sf(x - 1) if disc else d.sf(x)
            regions, lab = [(x, None)], f"P(X ≥ {fmt(x)})"
        vlines = [(x, f"x = {fmt(x)}", None)] if not disc else []
    elif mode in ("P(a ≤ X ≤ b)", "P(X ≤ a ou X ≥ b)"):
        c1, c2 = st.columns(2)
        a = c1.number_input("a", value=float(np.round(center - spread, 2)) if not disc else float(round(center - spread)),
                            step=1.0 if disc else 0.1, format="%.4g", key="calc_a")
        b = c2.number_input("b", value=float(np.round(center + spread, 2)) if not disc else float(round(center + spread)),
                            step=1.0 if disc else 0.1, format="%.4g", key="calc_b")
        if b < a:
            st.error("Il faut a ≤ b.")
            st.stop()
        if disc:
            a, b = np.ceil(a), np.floor(b)
        inside = d.cdf(b) - (d.cdf(a - 1) if disc else d.cdf(a))
        if mode == "P(a ≤ X ≤ b)":
            prob, regions, lab = inside, [(a, b)], f"P({fmt(a)} ≤ X ≤ {fmt(b)})"
        else:
            prob = d.cdf(a) + (d.sf(b - 1) if disc else d.sf(b))
            if disc:
                prob = d.cdf(a) + d.sf(b - 1) if b > a else 1.0
            regions, lab = [(None, a), (b, None)], f"P(X ≤ {fmt(a)} ou X ≥ {fmt(b)})"
        vlines = [(a, f"a = {fmt(a)}", None), (b, f"b = {fmt(b)}", None)] if not disc else []
    elif mode.startswith("Quantile"):
        p = st.number_input("Probabilité p", value=0.95, min_value=0.0001, max_value=0.9999, step=0.01,
                            format="%.4f", key="calc_p")
        x = d.ppf(p)
        prob, regions, lab = p, [(None, x)], f"x = {fmt(x)}"
        vlines = [(x, f"x = {fmt(x)}", None)] if not disc else []
    else:
        p = st.number_input("Probabilité centrale p", value=0.95, min_value=0.01, max_value=0.9999, step=0.01,
                            format="%.4f", key="calc_pc")
        a, b = d.ppf((1 - p) / 2), d.ppf((1 + p) / 2)
        prob, regions, lab = p, [(a, b)], f"[{fmt(a)} ; {fmt(b)}]"
        vlines = [(a, fmt(a), None), (b, fmt(b), None)] if not disc else []

with right:
    if mode.startswith("Quantile"):
        box(f"Quantile d'ordre <b>{fmt(prob)}</b> : <b style='font-size:1.3rem'>x = {fmt(d.ppf(prob))}</b>"
            + (" <br><small>(loi discrète : plus petit k tel que P(X ≤ k) ≥ p)</small>" if disc else ""))
    elif mode.startswith("Intervalle central"):
        box(f"{fmt(prob * 100, 2)} % des valeurs se trouvent entre <b style='font-size:1.3rem'>{lab}</b>")
    else:
        box(f"{lab} = <b style='font-size:1.3rem'>{fmt(prob, 6)}</b> &nbsp;({fmt(prob * 100, 4)} %)")
    lo, hi = d.ppf(0.0005), d.ppf(0.9995)
    xs = [v for v, *_ in vlines]
    if xs:
        lo, hi = min(lo, min(xs)), max(hi, max(xs))
        pad = 0.05 * (hi - lo)
        lo, hi = lo - pad, hi + pad
    fig = density_plot(d, disc, regions, vlines, title=f"Loi {loi.nom}", xrange=(lo, hi))
    st.plotly_chart(fig, width="stretch")
    m1, m2, m3 = st.columns(3)
    m1.metric("Espérance", fmt(mean) if np.isfinite(mean) else "∞")
    m2.metric("Écart-type", fmt(sd) if np.isfinite(sd) else "∞")
    m3.metric("Médiane", fmt(d.median()))

method(f"""
**Loi {loi.nom}** : ${loi.formule}$

- $P(X \\le x) = F(x)$ (fonction de répartition), $P(X \\ge x) = 1 - F(x)$ pour une loi continue.
- Pour une loi **discrète**, les bornes sont incluses : $P(X \\ge x) = 1 - F(x-1)$ et $P(a \\le X \\le b) = F(b) - F(a-1)$.
- Le **quantile** d'ordre $p$ est la valeur $x_p$ telle que $F(x_p) = p$.
""")
