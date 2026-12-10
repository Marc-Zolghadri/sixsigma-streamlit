# titre: Khi-deux d'ajustement
# icone: :material/bar_chart:
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from scipy import stats

from lib.data import series_input
from lib.plots import layout
from lib.ui import header, box, fmt, fmt_p, method, alpha_input, ARDOISE, ORANGE

header("Test d'ajustement du khi-deux",
       "Comparer les effectifs observés par classes aux effectifs attendus sous une loi (normale, Poisson, exponentielle).")

left, right = st.columns([1, 1.7], gap="large")
with left:
    x = series_input("chi", "Données", "MSPR TD4 - Inference", "Khi-deux deodorant (2e echantillon)")
    if x is None or len(x) < 10:
        st.info("Au moins 10 valeurs sont nécessaires.")
        st.stop()
    x = np.asarray(x, float)
    n = len(x)
    law = st.selectbox("Loi testée (H₀)", ["Normale", "Poisson", "Exponentielle"], key="chi_law")
    est = st.radio("Paramètres", ["Estimés sur les données", "Donnés par H₀"], key="chi_est",
                   help="Chaque paramètre estimé sur les données retire un degré de liberté.")
    m, s = float(x.mean()), float(x.std(ddof=1))
    if law == "Normale":
        if est.startswith("Donnés"):
            c1, c2 = st.columns(2)
            mu = c1.number_input("μ", value=float(round(m)), format="%.6g", key="chi_mu")
            sg = c2.number_input("σ", 0.0, value=float(round(s)), format="%.6g", key="chi_sg")
        else:
            mu, sg = m, s
        dist, npar = stats.norm(mu, sg), 2
    elif law == "Poisson":
        lam = st.number_input("λ", 0.0, value=m, format="%.6g", key="chi_lam") if est.startswith("Donnés") else m
        dist, npar = stats.poisson(lam), 1
    else:
        mean_e = st.number_input("Moyenne 1/λ", 0.0, value=m, format="%.6g", key="chi_me") if est.startswith("Donnés") else m
        dist, npar = stats.expon(scale=mean_e), 1
    nest = npar if est.startswith("Estimés") else 0

    st.markdown("**Classes**")
    integer = np.allclose(x, np.round(x))
    if law == "Poisson":
        lo0, width, k = int(x.min()), 1, int(x.max() - x.min()) + 1
        st.caption("Loi discrète : une classe par valeur entière, les queues sont ajoutées aux classes extrêmes.")
        corr = True
        start = lo0
    else:
        k_def = int(np.ceil(1 + 3.3 * np.log10(n)))
        w_def = float(np.ceil((x.max() - x.min()) / k_def)) if integer else (x.max() - x.min()) / k_def
        c1, c2, c3 = st.columns(3)
        start = c1.number_input("Début de la 1re classe", value=float(np.floor(x.min())), format="%.6g", key="chi_start")
        width = c2.number_input("Largeur", 1e-9, value=float(w_def), format="%.6g", key="chi_w")
        k = int(c3.number_input("Nombre de classes", 2, 100, int(np.ceil((x.max() - start) / w_def)) or k_def, key="chi_k"))
        corr = st.checkbox("Données entières : bornes corrigées de ± 0,5", value=bool(integer), key="chi_corr",
                           help="Classe 161–180 → [160,5 ; 180,5].")
    tails = st.checkbox("Ajouter les queues de la loi aux classes extrêmes", value=True, key="chi_tails")
    emin = st.number_input("Effectif attendu minimal par classe (regroupement)", 1.0, 20.0, 5.0, key="chi_emin")
    alpha = alpha_input("chi_alpha")

# ── Classes, effectifs observés et attendus ──
if law == "Poisson":
    vals = np.arange(start, start + k)
    obs = np.array([(x == v).sum() for v in vals], float)
    P = dist.pmf(vals)
    if tails:
        P[0] += dist.cdf(start - 1)
        P[-1] += dist.sf(start + k - 1)
    lab = [str(int(v)) for v in vals]
    lows, highs = vals - 0.5, vals + 0.5
else:
    off = 0.5 if corr else 0.0
    edges = start - off + width * np.arange(k + 1)
    if corr:
        lab = [f"{fmt(edges[j] + .5)}–{fmt(edges[j + 1] - .5)}" for j in range(k)]
    else:
        lab = [f"]{fmt(edges[j])} ; {fmt(edges[j + 1])}]" for j in range(k)]
    obs = np.histogram(x, bins=edges)[0].astype(float)
    outside = int(((x < edges[0]) | (x > edges[-1])).sum())
    P = np.diff(dist.cdf(edges))
    if tails:
        P[0] += dist.cdf(edges[0])
        P[-1] += dist.sf(edges[-1])
        obs[0] += (x < edges[0]).sum()
        obs[-1] += (x > edges[-1]).sum()
    lows, highs = edges[:-1], edges[1:]
exp_ = n * P
detail = pd.DataFrame({"Classe": lab, "Borne inf.": lows, "Borne sup.": highs, "Observé aᵢ": obs.astype(int),
                       "P(classe)": np.round(P, 4), "Attendu eᵢ": np.round(exp_, 3)})

# regroupement des classes adjacentes pour que eᵢ ≥ emin
groups, cur = [], []
for j in range(len(obs)):
    cur.append(j)
    if exp_[cur].sum() >= emin:
        groups.append(cur)
        cur = []
if cur:
    if groups:
        groups[-1] += cur
    else:
        groups = [cur]
A = np.array([obs[g].sum() for g in groups])
E = np.array([exp_[g].sum() for g in groups])
contrib = (A - E) ** 2 / E
chi2_obs = float(contrib.sum())
K = len(groups)
nu = K - 1 - nest
with right:
    if nu < 1:
        st.error(f"Trop peu de classes après regroupement ({K}) pour {nest} paramètre(s) estimé(s) : élargissez les classes "
                 "ou diminuez l'effectif minimal.")
        st.stop()
    crit = stats.chi2.ppf(1 - alpha, nu)
    pv = stats.chi2.sf(chi2_obs, nu)
    c = st.columns(4)
    c[0].metric("χ² observé", fmt(chi2_obs, 4))
    c[1].metric("Degrés de liberté ν", nu)
    c[2].metric(f"χ² critique ({alpha:g})", fmt(crit, 4))
    c[3].metric("p-value", fmt_p(pv))
    pdesc = (f"N({fmt(dist.mean())} ; {fmt(dist.std())}²)" if law == "Normale" else
             f"Poisson(λ = {fmt(dist.mean())})" if law == "Poisson" else f"Exponentielle (moyenne {fmt(dist.mean())})")
    if pv <= alpha:
        box(f"χ² = {fmt(chi2_obs, 4)} > {fmt(crit, 4)} : on <b>rejette H₀</b>, les données ne suivent pas {pdesc}.")
    else:
        box(f"χ² = {fmt(chi2_obs, 4)} ≤ {fmt(crit, 4)} : on <b>ne rejette pas H₀</b> ; {pdesc} est compatible avec "
            "les données.", "ok")
    st.caption(f"ν = {K} classes après regroupement − 1 − {nest} paramètre(s) estimé(s). "
               + ("" if not est.startswith("Estimés") else
                  f"Si les paramètres étaient donnés par H₀, ν = {K - 1} et χ² critique = {fmt(stats.chi2.ppf(1 - alpha, K - 1), 4)}."))
    reg = pd.DataFrame({"Classes regroupées": [f"{lab[g[0]]} … {lab[g[-1]]}" if len(g) > 1 else lab[g[0]] for g in groups],
                        "aᵢ": A.astype(int), "eᵢ": np.round(E, 3), "(aᵢ − eᵢ)²/eᵢ": np.round(contrib, 4)})
    t1, t2 = st.tabs(["Après regroupement", "Détail par classe"])
    with t1:
        st.dataframe(reg, hide_index=True, width="stretch")
    with t2:
        st.dataframe(detail, hide_index=True, width="stretch")
        if law != "Poisson" and not tails and outside:
            st.warning(f"{outside} valeur(s) hors des classes ne sont pas comptées.")
    fig = go.Figure()
    fig.add_bar(x=lab, y=obs, name="Observé", marker_color=ARDOISE)
    fig.add_scatter(x=lab, y=exp_, mode="lines+markers", name="Attendu sous H₀", line=dict(color=ORANGE, width=2))
    st.plotly_chart(layout(fig, "Effectifs observés et attendus", "Classe", "Effectif", height=340), width="stretch")

method(r"""
1. On découpe les données en classes et l'on compte les effectifs observés $a_i$.
2. Sous $H_0$, on calcule la probabilité de chaque classe et l'effectif attendu $e_i = n\,P_i$. Les classes extrêmes
   absorbent les queues de la loi ($-\infty$ et $+\infty$), sinon la somme des $P_i$ n'atteint pas 1.
3. On regroupe les classes adjacentes jusqu'à avoir $e_i \ge 5$.
4. $\chi^2 = \sum (a_i - e_i)^2/e_i$ suit une loi du khi-deux à $\nu = k - 1 - m$ degrés de liberté, où $k$ est le nombre de
   classes après regroupement et $m$ le nombre de paramètres **estimés sur les données** (2 pour une normale).
5. On rejette $H_0$ si $\chi^2 > \chi^2_{\alpha;\nu}$.

Le résultat dépend du découpage (début, largeur, convention aux bornes) : avec une centaine de valeurs, quelques points
proches des bornes suffisent à changer la conclusion. Complétez avec la droite de Henry (page *Test de normalité*).
""")
