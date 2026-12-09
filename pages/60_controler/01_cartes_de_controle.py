# titre: Cartes de contrôle
# icone: :material/ssid_chart:
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

from lib import spc
from lib.data import table_input, numeric_columns, as_numeric
from lib.plots import FONT
from lib.ui import header, box, fmt, method, ARDOISE, ORANGE, ROUGE, VERT, GRIS_CLAIR

header("Cartes de contrôle", "Surveiller la stabilité d'un procédé : cartes I-MR, X̄-R, X̄-S, p, np, u et c.")

CHARTS = {
    "I-MR (valeurs individuelles)": ("SPC - I-MR Chart.XLS", None),
    "X̄-R (moyennes et étendues)": ("SPC-XBAR-R.XLS", "All data in one column"),
    "X̄-S (moyennes et écarts-types)": ("SPC-XBAR-R.XLS", "All data in one column"),
    "p (proportion de défectueux)": ("SPC - P Chart.XLS", None),
    "np (nombre de défectueux)": ("Attribute Data.XLS", None),
    "u (défauts par unité)": ("SPC - U Chart.XLS", None),
    "c (nombre de défauts)": ("Count Data.XLS", "Defects Data - Raw data"),
}
RULES = {1: "Point au-delà de 3σ", 2: "9 points du même côté", 3: "6 points croissants/décroissants",
         4: "2 points sur 3 au-delà de 2σ"}

left, right = st.columns([1, 2.2], gap="large")
with left:
    kind = st.selectbox("Type de carte", list(CHARTS), key="cc_kind")
    f, sh = CHARTS[kind]
    df, _ = table_input(f"cc_{kind[:3]}", f, sh)
    if df is None:
        st.stop()
    nums = numeric_columns(df, 1)
    cols = list(df.columns)

    def pick(label, default, options, key):
        return st.selectbox(label, options, index=options.index(default) if default in options else 0, key=key)

    try:
        if kind.startswith("I-MR"):
            x = as_numeric(df, pick("Mesure", "Bag Weight (kgs)", nums, "cc_x")).to_numpy()
            top, bot = spc.chart_imr(x)
            names = ("Valeurs individuelles", "Étendue mobile (MR)")
            sigma_hat = (top["ucl"][0] - top["cl"]) / 3
        elif kind.startswith("X̄"):
            lay = st.radio("Disposition", ["Mesures en colonne + identifiant de sous-groupe", "Taille de sous-groupe constante"],
                           key="cc_lay")
            v = pick("Mesure", "Time to trade", nums, "cc_v")
            if lay.startswith("Mesures"):
                g = pick("Sous-groupe", "Sub-Group", [c for c in cols if c != v], "cc_g")
                t = pd.DataFrame({"v": pd.to_numeric(df[v], errors="coerce"), "g": df[g]}).dropna()
                groups = [d["v"].to_numpy() for _, d in t.groupby("g", sort=False)]
            else:
                k = st.number_input("Taille des sous-groupes", 2, 25, 5, key="cc_k")
                xx = as_numeric(df, v).to_numpy()
                groups = [xx[i * k:(i + 1) * k] for i in range(len(xx) // k)]
            top, bot, sigma_hat = spc.chart_xbar(groups, "R" if "R (" in kind else "S")
            names = ("Moyennes des sous-groupes X̄", "Étendues R" if "R (" in kind else "Écarts-types S")
        elif kind.startswith("p") or kind.startswith("np"):
            if kind.startswith("np"):
                st.caption("Exemple : feuille « Summarised data » → Defectives et Sample Size.")
            d_ = pick("Nombre de défectueux", "Number without spare tyres" if kind.startswith("p") else "Defectives", nums, "cc_d")
            n_ = pick("Taille d'échantillon", "Number of drivers questioned" if kind.startswith("p") else "Sample Size",
                      nums, "cc_n")
            t = pd.DataFrame({"d": pd.to_numeric(df[d_], errors="coerce"), "n": pd.to_numeric(df[n_], errors="coerce")}).dropna()
            use_np = kind.startswith("np")
            if use_np and t["n"].nunique() > 1:
                st.warning("Les tailles d'échantillon varient : la carte np n'est pas applicable. "
                           "Affichage de la carte p (limites variables).")
                use_np = False
            top = spc.chart_p(t["d"], t["n"], "np" if use_np else "p")
            bot, names, sigma_hat = None, ("Nombre de défectueux" if use_np else "Proportion de défectueux",), None
        else:
            c_ = pick("Nombre de défauts", "Number of applications" if kind.startswith("u") else "No. of defects on invoice",
                      nums, "cc_c")
            if kind.startswith("u"):
                u_ = pick("Nombre d'unités inspectées", "Number of posts advertised", nums, "cc_u")
                t = pd.DataFrame({"c": pd.to_numeric(df[c_], errors="coerce"), "u": pd.to_numeric(df[u_], errors="coerce")}).dropna()
            else:
                t = pd.DataFrame({"c": pd.to_numeric(df[c_], errors="coerce")}).dropna()
                t["u"] = 1
            top = spc.chart_u(t["c"], t["u"], "c" if kind.startswith("c") else "u")
            bot, names, sigma_hat = None, ("Défauts par unité" if kind.startswith("u") else "Nombre de défauts",), None
    except ValueError as e:
        st.error(str(e))
        st.stop()
    which = st.multiselect("Règles de détection", list(RULES), default=[1, 2, 3, 4],
                           format_func=lambda r: f"{r}. {RULES[r]}", key="cc_rules")


def draw(fig, ch, row, title):
    y = np.asarray(ch["y"], float)
    xs = np.arange(1, len(y) + 1)
    flags = spc.rules(ch, tuple(which))
    flagged = sorted({i for v in flags.values() for i in v})
    fig.add_scatter(x=xs, y=y, mode="lines+markers", line=dict(color=ARDOISE, width=1.8),
                    marker=dict(color=[ROUGE if i in flagged else ARDOISE for i in range(len(y))],
                                size=[11 if i in flagged else 6 for i in range(len(y))]),
                    name=title, row=row, col=1, showlegend=False,
                    hovertemplate="Point %{x}<br>%{y:.4g}<extra></extra>")
    ucl, lcl = np.asarray(ch["ucl"], float), np.asarray(ch["lcl"], float)
    fig.add_scatter(x=xs, y=ucl, mode="lines", line=dict(color=ROUGE, dash="dash", shape="hvh"), name="LCS",
                    row=row, col=1, showlegend=False)
    fig.add_scatter(x=xs, y=lcl, mode="lines", line=dict(color=ROUGE, dash="dash", shape="hvh"), name="LCI",
                    row=row, col=1, showlegend=False)
    fig.add_hline(y=ch["cl"], line=dict(color=VERT, width=1.8), row=row, col=1)
    lab = f"LCS = {fmt(ucl[-1], 4)}<br>LC = {fmt(ch['cl'], 4)}<br>LCI = {fmt(lcl[-1], 4)}"
    fig.add_annotation(x=1.01, y=ch["cl"], xref="paper", yref=f"y{row if row > 1 else ''}", text=lab, showarrow=False,
                       xanchor="left", font=dict(size=11))
    return flags


with right:
    rows = 2 if bot is not None else 1
    fig = make_subplots(rows=rows, cols=1, shared_xaxes=True, vertical_spacing=0.08, subplot_titles=names)
    f1 = draw(fig, top, 1, names[0])
    f2 = draw(fig, bot, 2, names[1]) if bot is not None else {}
    fig.update_layout(height=330 * rows + 40, font=FONT, plot_bgcolor="white", margin=dict(l=50, r=120, t=40, b=40))
    fig.update_xaxes(showgrid=True, gridcolor=GRIS_CLAIR)
    fig.update_yaxes(showgrid=True, gridcolor=GRIS_CLAIR)
    fig.update_xaxes(title="Sous-groupe / observation", row=rows, col=1)
    st.plotly_chart(fig, width="stretch")
    msgs = []
    for lab, fl in (("Carte du haut", f1), ("Carte du bas", f2)):
        for r, idx in fl.items():
            if idx:
                msgs.append(f"<b>{lab}</b> — règle {r} ({RULES[r]}) : points {', '.join(str(i + 1) for i in idx)}")
    if msgs:
        box("Signaux de causes spéciales détectés :<br>" + "<br>".join(msgs))
    else:
        box("Aucun signal : le procédé paraît <b>sous contrôle statistique</b> pour les règles choisies.", "ok")
    if sigma_hat:
        st.caption(f"Écart-type intra estimé σ̂ = {fmt(sigma_hat)}. Ces limites décrivent le procédé ; elles ne sont pas des "
                   "limites de spécification.")

method("""
| Carte | Ligne centrale | Limites |
|---|---|---|
| I | $\\bar x$ | $\\bar x \\pm 3\\,\\overline{MR}/1{,}128$ |
| MR | $\\overline{MR}$ | $[0 ;\\ 3{,}267\\,\\overline{MR}]$ |
| X̄-R | $\\bar{\\bar x}$ ; $\\bar R$ | $\\bar{\\bar x} \\pm A_2\\bar R$ ; $[D_3\\bar R ;\\ D_4\\bar R]$ |
| X̄-S | $\\bar{\\bar x}$ ; $\\bar s$ | $\\bar{\\bar x} \\pm 3\\hat\\sigma/\\sqrt n$, $\\hat\\sigma = \\bar s/c_4$ |
| p | $\\bar p$ | $\\bar p \\pm 3\\sqrt{\\bar p(1-\\bar p)/n_i}$ (limites variables si $n_i$ varie) |
| np | $n\\bar p$ | $n\\bar p \\pm 3\\sqrt{n\\bar p(1-\\bar p)}$ |
| u | $\\bar u$ | $\\bar u \\pm 3\\sqrt{\\bar u/n_i}$ |
| c | $\\bar c$ | $\\bar c \\pm 3\\sqrt{\\bar c}$ |

Interpréter la carte de **dispersion** (MR, R, S) en premier : si elle n'est pas sous contrôle, les limites de la carte
des moyennes ne sont pas fiables.
""")
