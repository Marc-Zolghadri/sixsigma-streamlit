# titre: Graphiques
# icone: :material/bar_chart:
"""Traceur de graphiques : histogramme, boîtes à moustaches, nuage de points avec ajustement.

Les données viennent d'un jeu du cours, d'un fichier importé (CSV, Excel) ou d'un tableau
collé / saisi directement dans la page.
"""
from io import StringIO

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from scipy import stats

from lib.data import SRC_COURS, SRC_FICHIER, _clean, _table_from_mode, numeric_columns
from lib.plots import layout, _rgba
from lib.ui import header, box, fmt, fmt_p, method, ARDOISE, ORANGE, BLEU, VERT, GRIS, ROUGE

header("Graphiques", "Histogramme, boîtes à moustaches et nuage de points avec droite d'ajustement, "
                     "sur les jeux du cours ou sur vos propres données.")

COULEURS = [ARDOISE, ORANGE, BLEU, VERT, ROUGE, GRIS]
SRC_TABLEAU = "Coller / saisir un tableau"
AUCUN = "(aucun)"
CONFIG = {"displaylogo": False,
          "toImageButtonOptions": {"format": "png", "scale": 2, "filename": "graphique"}}

EXEMPLE = "Diamètre\tÉquipe\n92.004\tMatin\n91.996\tMatin\n92.010\tMatin\n92.001\tAprès-midi\n92.019\tAprès-midi\n92.008\tAprès-midi\n"


def lire_tableau(texte: str) -> pd.DataFrame | None:
    """Tableau collé depuis Excel (tabulations) ou CSV (; ou ,), première ligne = noms de colonnes."""
    texte = texte.strip("\n")
    if not texte.strip():
        return None
    first = texte.splitlines()[0]
    if "\t" in first:
        sep = "\t"
    elif first.count(";") > 0:
        sep = ";"
    else:
        sep = ","
    df = pd.read_csv(StringIO(texte), sep=sep, dtype=str)
    # Virgule décimale (format français) -> point, colonne par colonne quand c'est possible
    for c in df.columns:
        conv = pd.to_numeric(df[c].str.strip().str.replace(",", ".", regex=False), errors="coerce")
        if conv.notna().sum() >= max(1, int(0.8 * df[c].notna().sum())):
            df[c] = conv
    return _clean(df)


# ---------------------------------------------------------------- Données
with st.container(border=True):
    src = st.radio("Source des données", [SRC_COURS, SRC_FICHIER, SRC_TABLEAU], horizontal=True, key="gr_src")
    if src == SRC_TABLEAU:
        st.caption("Copiez un tableau depuis Excel (ou un CSV) et collez-le ci-dessous. "
                   "La première ligne contient les noms de colonnes. La virgule décimale est acceptée.")
        txt = st.text_area("Tableau", value=EXEMPLE, height=170, key="gr_txt")
        try:
            df = lire_tableau(txt)
        except Exception as e:  # noqa: BLE001
            st.error(f"Lecture impossible : {e}")
            st.stop()
        if df is not None:
            df = st.data_editor(df, num_rows="dynamic", width="stretch", height=230, key="gr_edit")
            st.caption(f"{len(df)} lignes, {len(df.columns)} colonnes. Vous pouvez corriger ou ajouter des lignes ici.")
    else:
        df, _ = _table_from_mode("gr", src, "ISAE-Supmeca-MZ-Correlation", None)

if df is None or df.empty:
    st.stop()
nums = numeric_columns(df)
if not nums:
    st.warning("Aucune colonne numérique dans ces données.")
    st.stop()
cats = [AUCUN] + [c for c in df.columns if df[c].nunique(dropna=True) <= 20 and df[c].nunique(dropna=True) >= 1]

t_hist, t_box, t_nuage = st.tabs([":material/bar_chart: Histogramme", ":material/candlestick_chart: Boîtes à moustaches",
                                  ":material/scatter_plot: Nuage de points"])

# ---------------------------------------------------------------- Histogramme
with t_hist:
    c1, c2, c3 = st.columns([1.2, 1.2, 1])
    var = c1.selectbox("Variable", nums, key="gr_h_var")
    grp = c2.selectbox("Couleur par groupe (facultatif)", [c for c in cats if c != var], key="gr_h_grp")
    nb = c3.slider("Nombre de classes", 4, 80, 20, key="gr_h_nb")
    o1, o2, o3 = st.columns(3)
    courbe = o1.checkbox("Superposer la loi normale", value=True, key="gr_h_norm")
    afficher_moy = o2.checkbox("Afficher la moyenne", value=True, key="gr_h_moy")
    specs = o3.checkbox("Limites de spécification", key="gr_h_spec")
    lsi = lss = None
    if specs:
        s1, s2 = st.columns(2)
        v = pd.to_numeric(df[var], errors="coerce").dropna()
        lsi = s1.number_input("LSI (vide = aucune)", value=None, format="%.6g", key="gr_h_lsi",
                              placeholder=fmt(v.min()))
        lss = s2.number_input("LSS (vide = aucune)", value=None, format="%.6g", key="gr_h_lss",
                              placeholder=fmt(v.max()))

    d = pd.DataFrame({"v": pd.to_numeric(df[var], errors="coerce")})
    d["g"] = df[grp].astype(str) if grp != AUCUN else "Tous"
    d = d.dropna(subset=["v"])
    if len(d) < 2:
        st.warning("Il faut au moins 2 valeurs.")
    else:
        lo, hi = d["v"].min(), d["v"].max()
        largeur = (hi - lo) / nb if hi > lo else 1.0
        fig = go.Figure()
        groupes = list(d.groupby("g"))
        for i, (g, dd) in enumerate(groupes):
            col = COULEURS[i % len(COULEURS)]
            fig.add_histogram(x=dd["v"], xbins=dict(start=lo, end=hi + largeur * 1e-6, size=largeur), name=g,
                              marker=dict(color=_rgba(col, .65 if len(groupes) > 1 else .85),
                                          line=dict(color="white", width=1)))
            x = dd["v"].to_numpy()
            if courbe and len(x) > 2 and x.std(ddof=1) > 0:
                xs = np.linspace(lo - 3 * largeur, hi + 3 * largeur, 200)
                ys = stats.norm.pdf(xs, x.mean(), x.std(ddof=1)) * len(x) * largeur
                fig.add_scatter(x=xs, y=ys, mode="lines", line=dict(color=col if len(groupes) > 1 else ORANGE, width=2.5),
                                name=f"Normale {g}" if len(groupes) > 1 else "Loi normale ajustée")
            if afficher_moy:
                fig.add_vline(x=x.mean(), line=dict(color=col if len(groupes) > 1 else ORANGE, dash="dot"))
        for val, lab in ((lsi, "LSI"), (lss, "LSS")):
            if val is not None:
                fig.add_vline(x=val, line=dict(color=ROUGE, width=2.5), annotation_text=lab,
                              annotation_font_color=ROUGE)
        fig.update_layout(barmode="overlay", bargap=0)
        st.plotly_chart(layout(fig, "", var, "Effectif", height=430), width="stretch", config=CONFIG)

        rows = []
        for g, dd in groupes:
            x = dd["v"].to_numpy()
            r = {"Groupe": g, "n": len(x), "Moyenne": fmt(x.mean()), "Écart-type": fmt(x.std(ddof=1)),
                 "Min": fmt(x.min()), "Médiane": fmt(np.median(x)), "Max": fmt(x.max())}
            if 8 <= len(x) <= 5000:
                r["Normalité p (Shapiro-Wilk)"] = fmt_p(stats.shapiro(x).pvalue)
            if lsi is not None or lss is not None:
                hors = ((x < lsi) if lsi is not None else False) | ((x > lss) if lss is not None else False)
                r["Hors spécification"] = f"{np.sum(hors)} ({np.mean(hors):.1%})"
            rows.append(r)
        st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")

# ---------------------------------------------------------------- Boîtes à moustaches
with t_box:
    c1, c2 = st.columns([1.6, 1])
    mode = c1.radio("Comparer", ["Une variable par groupe", "Plusieurs colonnes"], horizontal=True, key="gr_b_mode")
    if mode == "Une variable par groupe":
        b1, b2 = st.columns(2)
        var_b = b1.selectbox("Variable", nums, key="gr_b_var")
        grp_b = b2.selectbox("Groupe (facultatif)", [c for c in cats if c != var_b], key="gr_b_grp")
        d = pd.DataFrame({"v": pd.to_numeric(df[var_b], errors="coerce")})
        d["g"] = df[grp_b].astype(str) if grp_b != AUCUN else var_b
        d = d.dropna(subset=["v"])
        series = [(g, dd["v"].to_numpy()) for g, dd in d.groupby("g", sort=False)]
        ytitle = var_b
    else:
        choix = st.multiselect("Colonnes à comparer", nums, default=nums[:min(4, len(nums))], key="gr_b_cols")
        series = [(c, pd.to_numeric(df[c], errors="coerce").dropna().to_numpy()) for c in choix]
        ytitle = ""
    points = st.radio("Points affichés", ["Valeurs atypiques", "Toutes les valeurs", "Aucun"],
                      horizontal=True, key="gr_b_pts")
    horiz = st.checkbox("Boîtes horizontales", key="gr_b_h")
    series = [(n, v) for n, v in series if len(v) > 0]
    if not series:
        st.info("Choisissez au moins une variable.")
    else:
        bp = {"Valeurs atypiques": "outliers", "Toutes les valeurs": "all", "Aucun": False}[points]
        fig = go.Figure()
        for i, (nom, v) in enumerate(series):
            col = COULEURS[i % len(COULEURS)]
            kw = dict(x=v, name=str(nom)) if horiz else dict(y=v, name=str(nom))
            fig.add_box(**kw, marker_color=col, boxmean=True, boxpoints=bp, jitter=.35, pointpos=0 if bp == "all" else None)
        st.plotly_chart(layout(fig, "Losange et pointillés : moyenne · points isolés : valeurs au-delà de 1,5 × IQR",
                               ytitle if horiz else "", "" if horiz else ytitle, height=440, legend=False),
                        width="stretch", config=CONFIG)
        rows = []
        for nom, v in series:
            q1, med, q3 = np.percentile(v, [25, 50, 75])
            iqr = q3 - q1
            atyp = int(np.sum((v < q1 - 1.5 * iqr) | (v > q3 + 1.5 * iqr)))
            rows.append({"Série": nom, "n": len(v), "Min": fmt(v.min()), "Q1": fmt(q1), "Médiane": fmt(med),
                         "Q3": fmt(q3), "Max": fmt(v.max()), "Moyenne": fmt(v.mean()), "Atypiques": atyp})
        st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")

# ---------------------------------------------------------------- Nuage de points
with t_nuage:
    if len(nums) < 2:
        st.warning("Il faut au moins deux colonnes numériques.")
    else:
        c1, c2, c3 = st.columns(3)
        x_col = c1.selectbox("Variable X (horizontale)", nums, index=min(1, len(nums) - 1), key="gr_n_x")
        y_col = c2.selectbox("Variable Y (verticale)", [c for c in nums if c != x_col], key="gr_n_y")
        grp_n = c3.selectbox("Couleur par groupe (facultatif)", [c for c in cats if c not in (x_col, y_col)], key="gr_n_grp")
        o1, o2, o3 = st.columns(3)
        modele = o1.selectbox("Ajustement", ["Linéaire", "Quadratique", "Cubique", "Aucun"], key="gr_n_mod")
        bandes = o2.multiselect("Bandes à 95 %", ["Intervalle de confiance", "Intervalle de prédiction"],
                                default=["Intervalle de confiance"], key="gr_n_band")
        par_groupe = o3.checkbox("Un ajustement par groupe", value=False, key="gr_n_pg",
                                 disabled=grp_n == AUCUN)

        d = pd.DataFrame({"x": pd.to_numeric(df[x_col], errors="coerce"), "y": pd.to_numeric(df[y_col], errors="coerce")})
        d["g"] = df[grp_n].astype(str) if grp_n != AUCUN else "Tous"
        d = d.dropna(subset=["x", "y"])
        deg = {"Linéaire": 1, "Quadratique": 2, "Cubique": 3, "Aucun": 0}[modele]

        def ajuster(x, y, deg):
            """Moindres carrés polynomiaux ; renvoie coefficients, R², R² ajusté, s, fonction de bande."""
            X = np.vander(x, deg + 1, increasing=True)
            beta, *_ = np.linalg.lstsq(X, y, rcond=None)
            res = y - X @ beta
            n, p = X.shape
            ddl = n - p
            sse = float(res @ res)
            sst = float(((y - y.mean()) ** 2).sum())
            r2 = 1 - sse / sst if sst > 0 else np.nan
            r2a = 1 - (1 - r2) * (n - 1) / ddl if ddl > 0 else np.nan
            s = np.sqrt(sse / ddl) if ddl > 0 else np.nan
            xtx_inv = np.linalg.pinv(X.T @ X)
            t = stats.t.ppf(.975, ddl) if ddl > 0 else np.nan

            def bande(xs, pred=False):
                Xs = np.vander(xs, deg + 1, increasing=True)
                fit = Xs @ beta
                h = np.einsum("ij,jk,ik->i", Xs, xtx_inv, Xs)
                se = s * np.sqrt(h + (1 if pred else 0))
                return fit, fit - t * se, fit + t * se
            return beta, r2, r2a, s, bande

        def equation(beta):
            termes = [fmt(beta[0])]
            for k, b in enumerate(beta[1:], start=1):
                xk = "X" if k == 1 else f"X{'²' if k == 2 else '³'}"
                termes.append(f"{'+' if b >= 0 else '−'} {fmt(abs(b))}·{xk}")
            return "Y = " + " ".join(termes)

        if len(d) < 3:
            st.warning("Il faut au moins 3 couples (X, Y) complets.")
        else:
            fig = go.Figure()
            lignes = []
            groupes = list(d.groupby("g", sort=False))
            fits = groupes if (par_groupe and grp_n != AUCUN) else [("Tous", d)]
            for i, (g, dd) in enumerate(groupes):
                col = COULEURS[i % len(COULEURS)]
                fig.add_scatter(x=dd["x"], y=dd["y"], mode="markers", name=g if grp_n != AUCUN else "Observations",
                                marker=dict(color=col, size=8, opacity=.8, line=dict(color="white", width=.5)))
            if deg:
                for i, (g, dd) in enumerate(fits):
                    x, y = dd["x"].to_numpy(float), dd["y"].to_numpy(float)
                    if len(x) <= deg + 1 or np.ptp(x) == 0:
                        st.caption(f"Groupe {g} : trop peu de points distincts pour un ajustement de degré {deg}.")
                        continue
                    beta, r2, r2a, s, bande = ajuster(x, y, deg)
                    col = COULEURS[i % len(COULEURS)] if len(fits) > 1 else ORANGE
                    xs = np.linspace(x.min(), x.max(), 200)
                    fit, lo_c, hi_c = bande(xs)
                    if "Intervalle de prédiction" in bandes:
                        _, lo_p, hi_p = bande(xs, pred=True)
                        fig.add_scatter(x=np.r_[xs, xs[::-1]], y=np.r_[hi_p, lo_p[::-1]], fill="toself",
                                        fillcolor=_rgba(ARDOISE if len(fits) == 1 else col, .07), line=dict(width=0),
                                        name=f"Prédiction 95 %{'' if len(fits) == 1 else ' ' + g}", hoverinfo="skip")
                    if "Intervalle de confiance" in bandes:
                        fig.add_scatter(x=np.r_[xs, xs[::-1]], y=np.r_[hi_c, lo_c[::-1]], fill="toself",
                                        fillcolor=_rgba(col, .2), line=dict(width=0),
                                        name=f"IC 95 % de l'ajustement{'' if len(fits) == 1 else ' ' + g}", hoverinfo="skip")
                    fig.add_scatter(x=xs, y=fit, mode="lines", line=dict(color=col, width=3),
                                    name=f"Ajustement{'' if len(fits) == 1 else ' ' + g}")
                    r, p_r = stats.pearsonr(x, y) if len(x) > 2 and np.ptp(y) > 0 else (np.nan, np.nan)
                    lignes.append({"Groupe": g, "n": len(x), "Équation": equation(beta), "R²": f"{r2:.1%}",
                                   "R² ajusté": f"{r2a:.1%}" if np.isfinite(r2a) else "—", "s résiduel": fmt(s),
                                   "Pearson r": fmt(r, 4), "p-value (r = 0)": fmt_p(p_r)})
            st.plotly_chart(layout(fig, "", x_col, y_col, height=470), width="stretch", config=CONFIG)
            if lignes:
                st.dataframe(pd.DataFrame(lignes), hide_index=True, width="stretch")
                if deg == 1 and len(lignes) == 1:
                    l0 = lignes[0]
                    box(f"<b>{l0['Équation']}</b> (X = {x_col}, Y = {y_col}) · R² = {l0['R²']}. "
                        "Pour l'analyse complète (tests sur les coefficients, résidus, prédiction), "
                        "utilisez la page <i>Corrélation et régression</i>.")
            else:
                r, p_r = stats.pearsonr(d["x"], d["y"])
                st.caption(f"Corrélation de Pearson : r = {fmt(r, 4)}, p = {fmt_p(p_r)}.")

st.caption("Pour enregistrer un graphique : icône appareil photo en haut à droite du graphique (PNG). "
           "Survolez les points pour lire les valeurs ; un double-clic réinitialise le zoom.")

method(r"""
- **Histogramme** : les classes ont toutes la même largeur ; la courbe superposée est la loi normale de même
  moyenne et même écart-type que les données, mise à l'échelle des effectifs. Le test de normalité (Shapiro-Wilk) donne une p-value :
  p < 0,05 → les données ne sont pas normales.
- **Boîte à moustaches** : la boîte va du 1ᵉʳ au 3ᵉ quartile (Q1–Q3), le trait est la médiane, le losange la moyenne.
  Les moustaches s'arrêtent à la dernière valeur située à moins de 1,5 × IQR (IQR = Q3 − Q1) de la boîte ; au-delà, les
  points sont des valeurs atypiques à examiner.
- **Ajustement** : moindres carrés, polynôme de degré 1, 2 ou 3. **R²** = part de la variation de Y expliquée ; le
  **R² ajusté** pénalise les termes inutiles (à comparer entre degrés). L'**IC à 95 %** encadre la courbe moyenne,
  l'**intervalle de prédiction** une valeur individuelle. Une corrélation ne prouve pas une causalité.
""")
