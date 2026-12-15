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
from lib.ui import header, box, fmt, method, ARDOISE, ORANGE, ROUGE, VERT, GRIS, GRIS_CLAIR

header("Cartes de contrôle", "Surveiller la stabilité d'un procédé : cartes I-MR, X̄-R, X̄-S, p, np, u et c ; "
       "limites d'essai, points exclus et limites figées pour la surveillance.")

CHARTS = {
    "I-MR (valeurs individuelles)": ("ISAE-Supmeca-MZ-SPC - I-MR Chart", None),
    "X̄-R (moyennes et étendues)": ("ISAE-Supmeca-MZ-SPC-XBAR-R", "Toutes les donnees en une colonne"),
    "X̄-S (moyennes et écarts-types)": ("ISAE-Supmeca-MZ-SPC-XBAR-R", "Toutes les donnees en une colonne"),
    "p (proportion de défectueux)": ("ISAE-Supmeca-MZ-SPC - P Chart", None),
    "np (nombre de défectueux)": ("ISAE-Supmeca-MZ-Attribute Data", "Donnees resumees"),
    "u (défauts par unité)": ("ISAE-Supmeca-MZ-SPC - U Chart", None),
    "c (nombre de défauts)": ("ISAE-Supmeca-MZ-Count Data", "Factures - donnees brutes"),
}
RULE_SETS = {
    "Nelson / Minitab (site)": dict(which=[1, 2, 3, 4], run=9, trend=6),
    "Cours MSPR (Western Electric)": dict(which=[1, 2, 3], run=8, trend=8),
}

LAY_LONG = "Mesures en colonne + identifiant de sous-groupe"
LAY_K = "Taille de sous-groupe constante"
LAY_WIDE = "Un sous-groupe par ligne (colonnes de mesures)"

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

    # ── Lecture des données ──────────────────────────────────────────
    try:
        if kind.startswith("I-MR"):
            x = as_numeric(df, pick("Mesure", "Masse du sac (kg)", nums, "cc_x")).to_numpy()
            npts = len(x)
        elif kind.startswith("X̄"):
            lay = st.radio("Disposition", [LAY_LONG, LAY_K, LAY_WIDE], key="cc_lay")
            if lay == LAY_WIDE:
                dflt = [c for c in nums if c.lower().startswith(("x", "mesure"))] or nums[:5]
                mcols = st.multiselect("Colonnes de mesures (cellules vides admises)", nums, default=dflt, key="cc_wide")
                if len(mcols) < 2:
                    st.warning("Choisissez au moins 2 colonnes de mesures.")
                    st.stop()
                M = df[mcols].apply(pd.to_numeric, errors="coerce").to_numpy(float)
                groups = [r[~np.isnan(r)] for r in M if (~np.isnan(r)).sum() > 0]
            else:
                v = pick("Mesure", "Délai de traitement (min)", nums, "cc_v")
                if lay == LAY_LONG:
                    g = pick("Sous-groupe", "Sous-groupe", [c for c in cols if c != v], "cc_g")
                    if g is None or v is None:
                        st.warning("Il faut une colonne de mesures et une colonne d'identifiant de sous-groupe.")
                        st.stop()
                    t = pd.DataFrame({"v": pd.to_numeric(df[v], errors="coerce"), "g": df[g]}).dropna()
                    groups = [d["v"].to_numpy() for _, d in t.groupby("g", sort=False)]
                else:
                    k = st.number_input("Taille des sous-groupes", 2, 25, 5, key="cc_k")
                    xx = as_numeric(df, v).to_numpy()
                    groups = [xx[i * k:(i + 1) * k] for i in range(len(xx) // k)]
            npts = len(groups)
            sizes = sorted({len(gg) for gg in groups})
            if len(sizes) > 1:
                st.caption(f"Tailles de sous-groupes variables ({', '.join(map(str, sizes))}) : "
                           "limites propres à chaque sous-groupe.")
        elif kind.startswith("p") or kind.startswith("np"):
            if kind.startswith("np"):
                st.caption("Exemple : feuille « Donnees resumees » → Défectueux et Taille de l'échantillon.")
            d_ = pick("Nombre de défectueux", "Conducteurs sans roue de secours" if kind.startswith("p") else "Défectueux", nums, "cc_d")
            n_ = pick("Taille d'échantillon", "Conducteurs interrogés" if kind.startswith("p") else "Taille de l'échantillon",
                      nums, "cc_n")
            t = pd.DataFrame({"d": pd.to_numeric(df[d_], errors="coerce"), "n": pd.to_numeric(df[n_], errors="coerce")}).dropna()
            npts = len(t)
        else:
            c_ = pick("Nombre de défauts", "Nombre de candidatures" if kind.startswith("u") else "Nombre de défauts sur la facture",
                      nums, "cc_c")
            if kind.startswith("u"):
                u_ = pick("Nombre d'unités inspectées", "Nombre de postes publiés", nums, "cc_u")
                t = pd.DataFrame({"c": pd.to_numeric(df[c_], errors="coerce"), "u": pd.to_numeric(df[u_], errors="coerce")}).dropna()
            else:
                t = pd.DataFrame({"c": pd.to_numeric(df[c_], errors="coerce")}).dropna()
                t["u"] = 1
            npts = len(t)
    except ValueError as e:
        st.error(str(e))
        st.stop()

    # ── Calcul des limites : phase 1 et points exclus ───────────────
    with st.expander("Calcul des limites", icon=":material/tune:", expanded=False):
        phase1 = st.number_input("Limites calculées sur les N premiers points (0 = tous)", 0, npts, 0,
                                 help="Phase 1 : on calcule les limites sur une période de référence, puis on les "
                                      "applique aux points suivants (surveillance, ou évaluation d'une amélioration).",
                                 key=f"cc_ph1_{kind[:3]}")
        excl = st.multiselect("Points exclus du calcul (cause identifiée et éliminée)", list(range(1, npts + 1)),
                              help="Les points restent affichés (en gris) mais ne servent plus au calcul : "
                                   "on recalcule les limites étape par étape.", key=f"cc_excl_{kind[:3]}")
        nbar = False
        if kind.startswith(("p", "u")):
            nbar = st.checkbox("Limites constantes calculées avec n̄", key="cc_nbar",
                               help="Acceptable si toutes les tailles restent à ± 25 % de n̄.")
    base = np.ones(npts, bool)
    if phase1:
        base[phase1:] = False
    for i in excl:
        base[i - 1] = False

    rs = st.radio("Règles de détection", list(RULE_SETS), key="cc_rset")
    preset = RULE_SETS[rs]
    run = st.select_slider("Suite du même côté de la ligne centrale : nombre de points", [7, 8, 9],
                           value=preset["run"], key=f"cc_run_{rs}")
    trend = st.select_slider("Suite croissante ou décroissante : nombre de points", [6, 7, 8],
                             value=preset["trend"], key=f"cc_trend_{rs}")
    RULES = {1: "Point au-delà de 3σ", 2: f"{run} points du même côté", 3: f"{trend} points croissants/décroissants",
             4: "2 points sur 3 au-delà de 2σ", 5: "4 points sur 5 au-delà de 1σ"}
    which = st.multiselect("Règles actives", list(RULES), default=preset["which"],
                           format_func=lambda r: f"{r}. {RULES[r]}", key=f"cc_rules_{rs}")

    # ── Calcul ───────────────────────────────────────────────────────
    try:
        if kind.startswith("I-MR"):
            top, bot = spc.chart_imr(x, base)
            names = ("Valeurs individuelles", "Étendue mobile (MR)")
            sigma_hat = (top["ucl"][0] - top["cl"]) / 3
        elif kind.startswith("X̄"):
            top, bot, sigma_hat = spc.chart_xbar(groups, "R" if "R (" in kind else "S", base)
            names = ("Moyennes des sous-groupes X̄", "Étendues R" if "R (" in kind else "Écarts-types S")
        elif kind.startswith("p") or kind.startswith("np"):
            use_np = kind.startswith("np")
            if use_np and t["n"].nunique() > 1:
                st.warning("Les tailles d'échantillon varient : la carte np n'est pas applicable. "
                           "Affichage de la carte p (limites variables).")
                use_np = False
            top = spc.chart_p(t["d"], t["n"], "np" if use_np else "p", base, nbar)
            bot, names, sigma_hat = None, ("Nombre de défectueux" if use_np else "Proportion de défectueux",), None
            if not use_np:
                nm = t["n"].to_numpy(float)[base].mean()
                far = int((np.abs(t["n"].to_numpy(float) - nm) > 0.25 * nm).sum())
                if far and nbar:
                    st.warning(f"{far} échantillon(s) à plus de ± 25 % de n̄ : utilisez des limites variables "
                               "pour les points proches des limites.")
        else:
            top = spc.chart_u(t["c"], t["u"], "c" if kind.startswith("c") else "u", base, nbar)
            bot, names, sigma_hat = None, ("Défauts par unité" if kind.startswith("u") else "Nombre de défauts",), None
    except ValueError as e:
        st.error(str(e))
        st.stop()


def draw(fig, ch, row, title):
    y = np.asarray(ch["y"], float)
    xs = np.arange(1, len(y) + 1)
    flags = spc.rules(ch, tuple(which), run=run, trend=trend)
    flagged = sorted({i for v in flags.values() for i in v})
    colors = [ROUGE if i in flagged else (GRIS if (i + 1) in excl else ARDOISE) for i in range(len(y))]
    symbols = ["circle-open" if (i + 1) in excl else "circle" for i in range(len(y))]
    fig.add_scatter(x=xs, y=y, mode="lines+markers", line=dict(color=ARDOISE, width=1.8),
                    marker=dict(color=colors, symbol=symbols, size=[11 if i in flagged else 7 for i in range(len(y))],
                                line=dict(width=2, color=colors)),
                    name=title, row=row, col=1, showlegend=False,
                    customdata=np.where(base, "retenu pour les limites", "non retenu pour les limites"),
                    hovertemplate="Point %{x}<br>%{y:.4g}<br>%{customdata}<extra></extra>")
    ucl, lcl = np.asarray(ch["ucl"], float), np.asarray(ch["lcl"], float)
    cl = np.asarray(ch["cl"], float) * np.ones(len(y))
    for yy, nm, col, dash in ((ucl, "LCS", ROUGE, "dash"), (lcl, "LCI", ROUGE, "dash"), (cl, "LC", VERT, "solid")):
        fig.add_scatter(x=xs, y=yy, mode="lines", line=dict(color=col, dash=dash, shape="hvh", width=1.8), name=nm,
                        row=row, col=1, showlegend=False, hoverinfo="skip")
    if phase1 and phase1 < len(y):
        fig.add_vline(x=phase1 + 0.5, line=dict(color=ORANGE, dash="dot", width=2), row=row, col=1)
    lab = f"LCS = {fmt(ucl[-1], 4)}<br>LC = {fmt(cl[-1], 4)}<br>LCI = {fmt(lcl[-1], 4)}"
    fig.add_annotation(x=1.01, y=cl[-1], xref="paper", yref=f"y{row if row > 1 else ''}", text=lab, showarrow=False,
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
    nb = int(base.sum())
    if nb < npts:
        parts = []
        if phase1:
            parts.append(f"phase 1 = points 1 à {phase1}, ligne pointillée orange")
        if excl:
            parts.append(f"points exclus : {', '.join(map(str, sorted(excl)))} (cercles vides)")
        st.caption(f"Limites calculées sur {nb} points sur {npts} ({' ; '.join(parts)}).")
    msgs = []
    for lab, fl in (("Carte du haut", f1), ("Carte du bas", f2)):
        for r, idx in fl.items():
            if idx:
                msgs.append(f"<b>{lab}</b> — règle {r} ({RULES[r]}) : points "
                            + ", ".join(f"{i + 1}{' (exclu)' if (i + 1) in excl else ''}" for i in idx))
    if msgs:
        box("Signaux de causes spéciales détectés :<br>" + "<br>".join(msgs))
    else:
        box("Aucun signal : le procédé paraît <b>sous contrôle statistique</b> pour les règles choisies.", "ok")
    if sigma_hat:
        st.caption(f"Écart-type intra estimé σ̂ = {fmt(sigma_hat)}. Ces limites décrivent le procédé ; elles ne sont pas des "
                   "limites de spécification.")
    with st.expander("Valeurs et limites point par point", icon=":material/table:"):
        tab = pd.DataFrame({"Point": np.arange(1, npts + 1), names[0]: top["y"],
                            "LCI": top["lcl"], "LC": np.asarray(top["cl"], float) * np.ones(npts), "LCS": top["ucl"],
                            "Retenu pour les limites": np.where(base, "oui", "non")})
        if bot is not None:
            tab[names[1]] = bot["y"]
            tab[f"LCS ({names[1].split()[0]})"] = bot["ucl"]
        st.dataframe(tab.round(5), hide_index=True, width="stretch", height=260)

method("""
| Carte | Ligne centrale | Limites |
|---|---|---|
| I | $\\bar x$ | $\\bar x \\pm 3\\,\\overline{MR}/1{,}128$ |
| MR | $\\overline{MR}$ | $[0 ;\\ 3{,}267\\,\\overline{MR}]$ |
| X̄-R | $\\bar{\\bar x}$ ; $\\bar R$ | $\\bar{\\bar x} \\pm A_2\\bar R$ ; $[D_3\\bar R ;\\ D_4\\bar R]$ |
| X̄-S | $\\bar{\\bar x}$ ; $\\bar s$ | $\\bar{\\bar x} \\pm 3\\hat\\sigma/\\sqrt n$, $\\hat\\sigma = \\bar s/c_4$ |
| p | $\\bar p$ | $\\bar p \\pm 3\\sqrt{\\bar p(1-\\bar p)/n_i}$ (limites variables si $n_i$ varie, ou $\\bar n$) |
| np | $n\\bar p$ | $n\\bar p \\pm 3\\sqrt{n\\bar p(1-\\bar p)}$ |
| u | $\\bar u$ | $\\bar u \\pm 3\\sqrt{\\bar u/n_i}$ |
| c | $\\bar c$ | $\\bar c \\pm 3\\sqrt{\\bar c}$ |

**Sous-groupes de tailles différentes (X̄-R)** : $\\hat\\sigma$ = moyenne des $R_i/d_2(n_i)$ ; pour chaque sous-groupe,
$\\bar{\\bar x} \\pm 3\\hat\\sigma/\\sqrt{n_i}$, $LC(R)_i = d_2(n_i)\\,\\hat\\sigma$, $LCS(R)_i = D_4(n_i)\\,d_2(n_i)\\,\\hat\\sigma$.
Avec des tailles égales, on retrouve exactement $A_2\\bar R$ et $D_4\\bar R$.

**Limites d'essai et points exclus.** On calcule d'abord les limites sur toutes les données (limites d'essai).
Si un point sort et que sa **cause est identifiée et éliminée**, on l'exclut du calcul et on recalcule ; un point
qui était dans les limites peut alors en sortir (recalcul par étapes). On n'exclut jamais un point sans cause
connue, ni un point sous la LCI qui signale une amélioration. Si plus de la moitié des points doivent être
exclus, il faut un nouveau jeu de données.

**Phase 1 / phase 2.** Les limites calculées sur une période de référence (phase 1) sont figées et appliquées aux
points suivants : surveillance du procédé, ou preuve d'une amélioration (suite de points sous la ligne centrale).

**Règles du cours MSPR (Western Electric)** : point au-delà de 3σ ; suite de plus de 7 points du même côté ;
suite de plus de 7 points ascendante ou descendante ; 2 points sur 3 au-delà de 2σ ; 4 points sur 5 au-delà de 1σ.
N'activez pas toutes les règles à la fois : les fausses alarmes augmentent.

Interpréter la carte de **dispersion** (MR, R, S) en premier : si elle n'est pas sous contrôle, les limites de la carte
des moyennes ne sont pas fiables.
""")
