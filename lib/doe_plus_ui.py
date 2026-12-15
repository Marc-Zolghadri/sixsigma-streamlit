"""Éléments d'interface partagés par les pages : plans fractionnaires, Taguchi, surfaces de réponse."""
from __future__ import annotations

import io
import time

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from lib import doe, doe_plus
from lib.plots import layout
from lib.ui import box, ARDOISE, ORANGE, GRIS

SECTION = "pages/65_plans_experiences/"
PAGE_FRAC = SECTION + "20_fractionnaire.py"
PAGE_TAGUCHI = SECTION + "30_taguchi.py"
PAGE_RSM_BUILD = SECTION + "40_surface_construire.py"
PAGE_RSM_ANALYSE = SECTION + "41_surface_analyser.py"

QUANTI_HELP = ("Quantitatif : grandeur mesurable et ordonnée (température, vitesse, avance…). "
               "Qualitatif : modalités sans ordre ni valeur intermédiaire (fournisseur, outil, machine 1 / 2…).")


def factor_inputs(key: str, k: int, presets: list[tuple], allow_quali: bool = True) -> list[doe.Factor]:
    """Tableau de saisie des facteurs (nom, nature, niveaux bas / haut, unité), comme la page « Construire » du 2ᵏ.

    presets : liste de (nom, nature, bas, haut, unité)."""
    widths = [1.5, 1.3, 1, 1, 0.7] if allow_quali else [1.6, 1, 1, 0.7]
    h = st.columns(widths)
    heads = (["Facteur", "Nature"] if allow_quali else ["Facteur"]) + ["Niveau bas (−1)", "Niveau haut (+1)", "Unité"]
    for col, lab in zip(h, heads):
        col.markdown(f"**{lab}**")
    out = []
    for i in range(k):
        name0, nat0, lo0, hi0, u0 = presets[i] if i < len(presets) else \
            (f"Facteur {doe.LETTERS[i]}", doe.QUANTI, -1.0, 1.0, "")
        r = st.columns(widths)
        name = r[0].text_input("Facteur", name0, key=f"{key}_name_{i}", label_visibility="collapsed")
        c = 1
        nat = doe.QUANTI
        if allow_quali:
            nat = r[1].selectbox("Nature", [doe.QUANTI, doe.QUALI], index=0 if nat0 == doe.QUANTI else 1,
                                 key=f"{key}_nat_{i}", label_visibility="collapsed", help=QUANTI_HELP)
            c = 2
        if nat == doe.QUANTI:
            lo = r[c].number_input("Bas", value=float(lo0) if nat0 == doe.QUANTI else -1.0, format="%.6g",
                                   key=f"{key}_lo_{i}", label_visibility="collapsed")
            hi = r[c + 1].number_input("Haut", value=float(hi0) if nat0 == doe.QUANTI else 1.0, format="%.6g",
                                       key=f"{key}_hi_{i}", label_visibility="collapsed")
            unit = r[c + 2].text_input("Unité", u0, key=f"{key}_u_{i}", label_visibility="collapsed")
        else:
            lo = r[c].text_input("Modalité basse", str(lo0) if nat0 == doe.QUALI else "A", key=f"{key}_qlo_{i}",
                                 label_visibility="collapsed").strip()
            hi = r[c + 1].text_input("Modalité haute", str(hi0) if nat0 == doe.QUALI else "B", key=f"{key}_qhi_{i}",
                                     label_visibility="collapsed").strip()
            unit = ""
            r[c + 2].markdown("—")
        out.append(doe.Factor(name.strip(), lo, hi, unit.strip(), nature=nat))
    return out


def factor_errors(factors: list[doe.Factor], responses: list[str]) -> list[str]:
    k = len(factors)
    err = []
    if any(not f.name for f in factors):
        err.append("Chaque facteur doit avoir un nom.")
    if len({f.name for f in factors}) < k:
        err.append("Deux facteurs portent le même nom.")
    if any(f.numeric and float(f.low) >= float(f.high) for f in factors):
        err.append("Pour chaque facteur quantitatif, le niveau bas doit être inférieur au niveau haut.")
    if any((not f.numeric) and (not f.low or not f.high or doe._lev(f.low) == doe._lev(f.high)) for f in factors):
        err.append("Les deux modalités d'un facteur qualitatif doivent être renseignées et différentes.")
    if len({f.label() for f in factors} | set(responses)) < k + len(responses):
        err.append("Une réponse porte le même nom qu'un facteur.")
    if not responses:
        err.append("Indiquez au moins une réponse.")
    return err


def design_to_table(design: pd.DataFrame, factors: list[doe.Factor], responses: list[str]) -> pd.DataFrame:
    """Plan en unités réelles + colonnes de réponses vides. Conserve la colonne « Type » si elle existe."""
    keep = [c for c in ["Ordre std", "Ordre essai", "Type", "Point central", "Bloc"] if c in design]
    t = design[keep].copy()
    for i, f in enumerate(factors):
        v = f.to_real(design[f"x{i + 1}"])
        t[f.label()] = np.round(v.astype(float), 6) if f.numeric else v
    for r in responses:
        t[r] = np.nan
    return t


def results_editor(plan: dict, key: str, fname: str) -> pd.DataFrame:
    """Saisie des résultats dans l'ordre des essais, téléchargements CSV / Excel, rechargement d'un CSV."""
    responses = plan["responses"]
    st.caption("Réalisez les essais dans l'**ordre essai** et saisissez les résultats dans la (les) colonne(s) de réponse.")
    sort_run = st.toggle("Trier par ordre des essais", True, key=f"{key}_sortrun")
    tab = plan["table"].sort_values("Ordre essai" if sort_run else "Ordre std").reset_index(drop=True)
    locked = [c for c in tab.columns if c not in responses]
    edited = st.data_editor(tab, hide_index=True, width="stretch", disabled=locked,
                            key=f"{key}_ed_{plan['id']}_{sort_run}",
                            column_config={r: st.column_config.NumberColumn(r, format="%.4f") for r in responses})
    plan["table"] = edited.sort_values("Ordre std").reset_index(drop=True)
    filled = int(edited[responses].notna().all(axis=1).sum())
    st.progress(filled / len(edited), text=f"{filled} / {len(edited)} essais renseignés")
    c1, c2, c3 = st.columns(3)
    c1.download_button("Télécharger (CSV)", edited.to_csv(index=False).encode("utf-8"), f"{fname}.csv", "text/csv",
                       icon=":material/download:", key=f"{key}_dlc")
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as w:
        edited.to_excel(w, sheet_name="Plan", index=False)
        pd.DataFrame([dict(Facteur=f.name, Nature=f.kind, Bas=f.low, Haut=f.high, Unité=f.unit)
                      for f in plan["factors"]]).to_excel(w, sheet_name="Facteurs", index=False)
    c2.download_button("Télécharger (Excel)", buf.getvalue(), f"{fname}.xlsx", icon=":material/table_view:",
                       key=f"{key}_dlx")
    up = c3.file_uploader("Recharger des résultats (CSV)", type=["csv"], key=f"{key}_up_{plan['id']}",
                          label_visibility="collapsed")
    if up is not None:
        try:
            r = pd.read_csv(up, sep=None, engine="python", decimal=",") if b";" in up.getvalue()[:2000] \
                else pd.read_csv(up)
            if "Ordre std" in r.columns and all(x in r.columns for x in responses):
                base = plan["table"].set_index("Ordre std")
                base.update(r.set_index("Ordre std")[responses].apply(pd.to_numeric, errors="coerce"))
                plan["table"] = base.reset_index()
                st.success("Résultats importés.")
                st.rerun()
            else:
                st.error("Le fichier doit contenir la colonne « Ordre std » et la (les) colonne(s) de réponse.")
        except Exception as e:  # noqa: BLE001
            st.error(f"Lecture impossible : {e}")
    return edited


def format_anova(an: pd.DataFrame, rename: dict | None = None) -> pd.DataFrame:
    from lib.ui import fmt, fmt_p
    an = an.copy()
    if rename:
        an["Source"] = an["Source"].map(lambda s: rename.get(s, s))
    for c in ["SC", "CM", "F", "Contribution %"]:
        if c in an:
            an[c] = an[c].map(lambda v: "" if pd.isna(v) else fmt(v))
    if "p-value" in an:
        an["p-value"] = an["p-value"].map(lambda v: "" if pd.isna(v) else fmt_p(v))
    if "ddl" in an:
        an["ddl"] = an["ddl"].map(lambda v: "" if pd.isna(v) else f"{v:g}")
    return an


def design_space_plot(Xc: np.ndarray, factors: list[doe.Factor], types: list[str] | None = None):
    """Position des essais dans le domaine (2 facteurs : plan ; 3 et plus : 3 premiers facteurs en 3D)."""
    k = Xc.shape[1]
    types = types if types is not None else ["Essai"] * len(Xc)
    palette = {"Factoriel": ORANGE, "Axial": "#2F6DB5", "Centre": ARDOISE, "Arête": ORANGE, "Essai": ORANGE}
    fig = go.Figure()
    if k == 2:
        fig.add_scatter(x=[-1, 1, 1, -1, -1], y=[-1, -1, 1, 1, -1], mode="lines", line=dict(color=GRIS, dash="dot"),
                        hoverinfo="skip", showlegend=False)
        for t in dict.fromkeys(types):
            m = np.array([u == t for u in types])
            fig.add_scatter(x=Xc[m, 0], y=Xc[m, 1], mode="markers", name=t,
                            marker=dict(size=13, color=palette.get(t, ORANGE), line=dict(color="white", width=1.5)))
        layout(fig, "Position des essais (unités codées)", factors[0].label(), factors[1].label(), height=430)
        fig.update_yaxes(scaleanchor="x", scaleratio=1)
    else:
        for t in dict.fromkeys(types):
            m = np.array([u == t for u in types])
            fig.add_scatter3d(x=Xc[m, 0], y=Xc[m, 1], z=Xc[m, 2], mode="markers", name=t,
                              marker=dict(size=7, color=palette.get(t, ORANGE)))
        fig.update_layout(scene=dict(xaxis_title=factors[0].name, yaxis_title=factors[1].name,
                                     zaxis_title=factors[2].name), height=480, margin=dict(l=0, r=0, t=30, b=0),
                          legend=dict(orientation="h"))
    return fig


def contour_figure(g_a, g_b, Z, fa: doe.Factor, fb: doe.Factor, yname: str, pts=None, mark=None):
    fig = go.Figure(go.Contour(x=fa.to_real(g_a), y=fb.to_real(g_b), z=Z, colorscale=[[0, "#F3F3F6"], [1, ORANGE]],
                               contours=dict(showlabels=True, labelfont=dict(color=ARDOISE)),
                               colorbar=dict(title=yname),
                               hovertemplate=f"{fa.name} = %{{x:.4g}}<br>{fb.name} = %{{y:.4g}}<br>{yname} = %{{z:.4g}}<extra></extra>"))
    if pts is not None and len(pts):
        fig.add_scatter(x=fa.to_real(pts[:, 0]), y=fb.to_real(pts[:, 1]), mode="markers", name="Essais",
                        marker=dict(color=ARDOISE, size=9, symbol="circle-open", line=dict(width=2)))
    if mark is not None:
        fig.add_scatter(x=[fa.to_real(mark[0])], y=[fb.to_real(mark[1])], mode="markers", name=mark[2],
                        marker=dict(color=ARDOISE, size=16, symbol="x"))
    layout(fig, f"Courbes d'isoréponse : {yname} prédite", fa.label(), fb.label(), height=520)
    fig.update_layout(legend=dict(orientation="h", yanchor="top", y=-0.16, xanchor="left", x=0),
                      margin=dict(b=90))
    return fig


def note_simulated():
    box("Les exemples de cette page utilisent des <b>données simulées</b>, créées pour illustrer l'outil.", "info")


def catapult_rsm_example() -> dict:
    """Composite centré à 2 facteurs (isovariant par rotation, 4 points au centre) ; réponse simulée."""
    factors = [doe.Factor("Angle de butée", 150.0, 170.0, "°", nature=doe.QUANTI),
               doe.Factor("Hauteur du pivot", 16.0, 24.0, "cm", nature=doe.QUANTI)]
    alpha = doe_plus.ccd_alpha(2, "rotatable")
    d = doe_plus.central_composite(2, alpha, 4, True, 3)
    x = d[["x1", "x2"]].to_numpy(float)
    rng = np.random.default_rng(25)
    yv = 300 + 20 * x[:, 0] + 30 * x[:, 1] - 25 * x[:, 0] ** 2 - 12 * x[:, 1] ** 2 + 8 * x[:, 0] * x[:, 1] \
        + rng.normal(0, 2, len(x))
    t = design_to_table(d, factors, ["Distance"])
    t["Distance"] = np.round(yv, 1)
    return dict(factors=factors, responses=["Distance"], design=d, table=t, kind="Composite centré", alpha=alpha,
                id=int(time.time() * 1000), name="Catapulte, composite centré (résultats simulés)", simulated=True)
