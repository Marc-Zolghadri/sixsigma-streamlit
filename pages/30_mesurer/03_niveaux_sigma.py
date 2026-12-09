# titre: Niveaux sigma, Z ↔ PPM
# icone: :material/swap_horiz:
import numpy as np
import pandas as pd
import streamlit as st
from scipy import stats

from lib.plots import density_plot
from lib.ui import header, box, fmt, method

header("Niveaux sigma et conversion Z ↔ PPM",
       "Passer d'un taux de défauts (PPM, DPMO, rendement) à un niveau Z, et inversement.")

shift = st.toggle("Appliquer la convention du décalage de 1,5σ (niveau sigma court terme = Z long terme + 1,5)",
                  value=True, key="sig_shift")
s = 1.5 if shift else 0.0

t1, t2, t3 = st.tabs(["Depuis des défauts observés", "Depuis un niveau sigma", "Table de référence"])

with t1:
    c1, c2 = st.columns([1, 1.5], gap="large")
    with c1:
        how = st.radio("Données", ["Défauts, unités et opportunités", "PPM / DPMO", "Rendement (%)"], key="sig_how")
        if how.startswith("Défauts"):
            d = st.number_input("Nombre de défauts D", 0, 10**12, 25, key="sig_d")
            u = st.number_input("Nombre d'unités U", 1, 10**12, 500, key="sig_u")
            o = st.number_input("Opportunités de défaut par unité", 1, 10**6, 4, key="sig_o")
            dpmo = d / (u * o) * 1e6
            st.caption(f"DPU = {fmt(d / u)} · DPO = {fmt(d / (u * o))}")
        elif how == "PPM / DPMO":
            dpmo = st.number_input("PPM ou DPMO", 0.0, 1e6, 6210.0, format="%.4f", key="sig_ppm")
        else:
            y = st.number_input("Rendement (% conforme)", 0.0, 100.0, 99.379, format="%.5f", key="sig_y")
            dpmo = (100 - y) * 1e4
    frac = dpmo / 1e6
    with c2:
        if frac <= 0:
            box("Aucun défaut : niveau sigma infini (augmentez la taille de l'échantillon pour l'estimer).")
        elif frac >= 1:
            box("100 % de défauts : niveau sigma non défini.")
        else:
            z_lt = stats.norm.isf(frac)
            box(f"DPMO = <b>{fmt(dpmo, 2)}</b> · rendement = {fmt((1 - frac) * 100, 5)} %<br>"
                f"Z long terme = <b>{fmt(z_lt, 3)}</b> → niveau sigma = <b style='font-size:1.3rem'>{fmt(z_lt + s, 3)} σ</b>")
            st.plotly_chart(density_plot(stats.norm(), False, [(z_lt, None)],
                                         [(z_lt, f"Z = {z_lt:.2f}", None)], title="Proportion de défauts = aire au-delà de Z",
                                         xtitle="Z", xrange=(-4, max(4.5, z_lt + .5))), width="stretch")

with t2:
    c1, c2 = st.columns([1, 1.5], gap="large")
    with c1:
        lvl = st.number_input("Niveau sigma", 0.0, 8.0, 4.0, 0.1, key="sig_lvl")
        two = st.checkbox("Compter les deux queues (procédé centré, sans décalage)", value=False, key="sig_two")
    with c2:
        z = lvl - s
        p = stats.norm.sf(z) * (2 if two and not shift else 1)
        box(f"Z utilisé = {fmt(z, 3)} → <b style='font-size:1.3rem'>{fmt(p * 1e6, 3)} PPM</b> · rendement = "
            f"{fmt((1 - p) * 100, 6)} %")

with t3:
    rows = []
    for L in [1, 1.5, 2, 2.5, 3, 3.5, 4, 4.5, 5, 5.5, 6]:
        p = stats.norm.sf(L - s)
        rows.append({"Niveau sigma": L, "Z long terme": L - s, "DPMO": round(p * 1e6, 1), "Rendement (%)": round((1 - p) * 100, 5)})
    st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")

method("""
- **DPMO** = défauts / (unités × opportunités) × 10⁶. Pour des unités défectueuses (oui/non), **PPM** = défectueux / unités × 10⁶.
- **Z** est le quantile de la loi normale tel que la proportion de défauts soit l'aire au-delà de Z (une seule queue).
- **Convention 1,5σ** : on suppose qu'à long terme la moyenne dérive de 1,5σ. Un procédé « 6σ » court terme
  correspond à Z = 4,5 à long terme, soit 3,4 DPMO. Cette convention est une hypothèse de calcul, pas une loi physique.
""")
