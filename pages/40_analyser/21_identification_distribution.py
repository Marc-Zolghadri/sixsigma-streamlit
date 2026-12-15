# titre: Identifier la distribution
# icone: :material/insights:
"""Ajuste plusieurs lois de probabilité à une série de données, les classe et détaille la loi choisie."""
import warnings

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from scipy import stats

from lib.data import series_input
from lib.distfit import LOIS, ajuster_tout, ks_stat, ad_stat
from lib.plots import layout, _rgba
from lib.ui import header, box, fmt, method, ARDOISE, ORANGE, BLEU, VERT, ROUGE, GRIS

warnings.filterwarnings("ignore")

header("Identifier la distribution",
       "Ajuster plusieurs lois de probabilité à vos données, les classer selon la qualité de l'ajustement, "
       "puis examiner la loi retenue : paramètres, graphiques, probabilités et capabilité.")

COULEURS = [ORANGE, BLEU, VERT, ROUGE, GRIS, ARDOISE]
CONFIG = {"displaylogo": False, "toImageButtonOptions": {"format": "png", "scale": 2, "filename": "distribution"}}


@st.cache_resource(max_entries=30, show_spinner="Ajustement des lois…")
def calculer(valeurs: tuple, lois: tuple):
    return ajuster_tout(np.array(valeurs), list(lois))


# ---------------------------------------------------------------- Données et lois
left, right = st.columns([1, 1.3], gap="large")
with left:
    s = series_input("dist", default_file="ISAE-Supmeca-MZ-Capability-Queue Times", default_text="")
with right:
    lois = st.multiselect("Lois à ajuster", list(LOIS), default=list(LOIS), key="dist_lois")
    st.caption("Exponentielle, gamma, log-normale et Weibull demandent des valeurs strictement positives "
               "(l'exponentielle accepte 0). La loi SHASH avec zéros n'a de sens que si les données "
               "contiennent des valeurs exactement nulles.")

if s is None:
    st.info("Choisissez ou saisissez des données.")
    st.stop()
x = pd.to_numeric(s, errors="coerce").dropna().to_numpy(float)
n = len(x)
if n < 10:
    st.warning("Il faut au moins 10 valeurs pour comparer des lois de façon utile.")
    st.stop()
if not lois:
    st.stop()

ok, ko = calculer(tuple(np.round(x, 12)), tuple(lois))
n0 = int(np.sum(x == 0))
dist_val = len(np.unique(x))

c = st.columns(5)
c[0].metric("n", n)
c[1].metric("Moyenne", fmt(x.mean()))
c[2].metric("Écart-type", fmt(x.std(ddof=1)))
c[3].metric("Asymétrie", fmt(stats.skew(x), 3))
c[4].metric("Valeurs distinctes", dist_val)
if dist_val < 0.5 * n:
    box(f"Beaucoup de valeurs répétées ({dist_val} valeurs distinctes sur {n}) : données arrondies ou discrètes. "
        "Les lois continues s'ajustent alors moins bien, et certaines peuvent être écartées.")

if not ok:
    st.error("Aucune loi n'a pu être ajustée à ces données.")
    st.stop()

# ---------------------------------------------------------------- Classement
st.subheader("Classement des ajustements")
best = ok[0].aicc
w = np.exp(-0.5 * (np.array([a.aicc for a in ok]) - best))
w = w / w.sum()
rows = []
for i, a in enumerate(ok):
    rows.append({"Rang": i + 1, "Loi": a.nom + (f" — {a.note}" if a.note and a.nom == "Johnson" else ""),
                 "Paramètres": a.k, "−2 log-vraisemblance": round(-2 * a.loglik, 2), "AICc": round(a.aicc, 2),
                 "Δ AICc": round(a.aicc - best, 2), "Poids d'Akaike": f"{w[i]:.1%}", "BIC": round(a.bic, 2),
                 "KS (D)": round(ks_stat(a, x), 4),
                 "Anderson-Darling (A²)": round(ad_stat(a, x), 3) if a.masse_zero == 0 else None})
tab = pd.DataFrame(rows)
st.dataframe(tab, hide_index=True, width="stretch", height=(len(tab) + 1) * 35 + 3,
             column_config={"Rang": st.column_config.NumberColumn(width="small"),
                            "Paramètres": st.column_config.NumberColumn(width="small")})
proches = [a.nom for a in ok if a.aicc - best < 2]
box(f"<b>Meilleur ajustement selon l'AICc : {ok[0].nom}</b>. "
    + ("Les lois à moins de 2 points d'AICc sont pratiquement équivalentes : " + ", ".join(proches) + ". "
       if len(proches) > 1 else "")
    + "À qualité proche, préférez la loi la plus simple (moins de paramètres) et la plus plausible physiquement.", "ok")
if ko:
    st.caption("Non ajustées : " + " · ".join(f"{k} ({v})" for k, v in ko.items()) + ".")
if n0 and any(a.masse_zero > 0 for a in ok):
    st.caption("La loi SHASH avec zéros mélange une masse en 0 et une densité : sa comparaison par l'AICc avec les "
               "lois purement continues est indicative.")

# ---------------------------------------------------------------- Superposition
with st.container(border=True):
    st.markdown("**Comparer les densités sur l'histogramme**")
    sel = st.multiselect("Lois superposées", [a.nom for a in ok], default=[a.nom for a in ok[:3]], key="dist_over")
    nb = st.slider("Nombre de classes", 5, 80, min(40, max(10, int(np.sqrt(n) * 1.5))), key="dist_nb")
    lo, hi = x.min(), x.max()
    pad = 0.08 * (hi - lo or 1)
    xs = np.linspace(lo - pad, hi + pad, 500)
    fig = go.Figure()
    fig.add_histogram(x=x, histnorm="probability density", nbinsx=nb, name="Données",
                      marker=dict(color=_rgba(ARDOISE, .35), line=dict(color="white", width=1)))
    for i, nom in enumerate(sel):
        a = next(b for b in ok if b.nom == nom)
        with np.errstate(all="ignore"):
            y = a.pdf(xs)
        fig.add_scatter(x=xs, y=y, mode="lines", name=nom, line=dict(color=COULEURS[i % len(COULEURS)], width=2.5))
    st.plotly_chart(layout(fig, "", s.name or "Valeur", "Densité", height=400), width="stretch", config=CONFIG)

# ---------------------------------------------------------------- Loi choisie
st.subheader("Détail d'un ajustement")
nom = st.selectbox("Loi", [a.nom for a in ok], index=0, key="dist_sel")
a = next(b for b in ok if b.nom == nom)
rang = ok.index(a) + 1

g, d = st.columns([1, 1.25], gap="large")
with g:
    st.markdown(f"**{a.nom}**" + (f" · {a.note}" if a.note else "") + f" · rang {rang} sur {len(ok)}")
    z = stats.norm.ppf(0.975)
    prm = pd.DataFrame({
        "Paramètre": a.noms_param,
        "Estimation": [fmt(v) for v in a.valeurs],
        "Erreur type": [fmt(e) if np.isfinite(e) else "—" for e in a.erreurs],
        "IC 95 %": [f"[{fmt(v - z * e)} ; {fmt(v + z * e)}]" if np.isfinite(e) else "—"
                    for v, e in zip(a.valeurs, a.erreurs)],
    })
    st.dataframe(prm, hide_index=True, width="stretch")
    st.caption(f"−2 log-vraisemblance = {fmt(-2 * a.loglik)} · AICc = {fmt(a.aicc)} · BIC = {fmt(a.bic)} · "
               f"KS : D = {fmt(ks_stat(a, x), 4)}. Erreurs types asymptotiques (hessienne de la vraisemblance) ; "
               "« — » si elles ne sont pas calculables (paramètre en limite, modèle mal déterminé).")

    qs = [0.00135, 0.01, 0.05, 0.25, 0.5, 0.75, 0.95, 0.99, 0.99865]
    with np.errstate(all="ignore"):
        qv = a.ppf(np.array(qs))
    st.markdown("**Quantiles de la loi ajustée**")
    etiq = ["0,135 %", "1 %", "5 %", "25 %", "50 %", "75 %", "95 %", "99 %", "99,865 %"]
    st.dataframe(pd.DataFrame({"Probabilité cumulée": etiq, "Quantile": [fmt(v) for v in np.atleast_1d(qv)]}),
                 hide_index=True, width="stretch", height=(len(etiq) + 1) * 35 + 3)

with d:
    t1, t2, t3 = st.tabs(["Densité", "Diagramme de probabilité (Q-Q)", "Fonction de répartition"])
    with t1:
        fig = go.Figure()
        fig.add_histogram(x=x, histnorm="probability density", nbinsx=nb, name="Données",
                          marker=dict(color=_rgba(ARDOISE, .35), line=dict(color="white", width=1)))
        with np.errstate(all="ignore"):
            fig.add_scatter(x=xs, y=a.pdf(xs), mode="lines", name=a.nom, line=dict(color=ORANGE, width=3))
        if a.masse_zero > 0:
            fig.add_annotation(x=0, y=0, ax=0, ay=-80, text=f"Dirac en 0 : π = {a.masse_zero:.1%}", arrowcolor=ROUGE,
                               font=dict(color=ROUGE), arrowwidth=2)
        st.plotly_chart(layout(fig, "", s.name or "Valeur", "Densité", height=380), width="stretch", config=CONFIG)
    with t2:
        xs_sorted = np.sort(x)
        pp = (np.arange(1, n + 1) - 0.5) / n
        with np.errstate(all="ignore"):
            th = a.ppf(pp)
        fig = go.Figure()
        fig.add_scatter(x=th, y=xs_sorted, mode="markers", name="Données",
                        marker=dict(color=ARDOISE, size=6, opacity=.75))
        m = np.isfinite(th)
        if m.any():
            lo_, hi_ = np.nanmin(np.r_[th[m], xs_sorted]), np.nanmax(np.r_[th[m], xs_sorted])
            fig.add_scatter(x=[lo_, hi_], y=[lo_, hi_], mode="lines", name="y = x", line=dict(color=ORANGE, dash="dash"))
        st.plotly_chart(layout(fig, "Les points doivent suivre la diagonale", "Quantile théorique de la loi ajustée",
                               "Valeur observée", height=380, legend=False), width="stretch", config=CONFIG)
    with t3:
        xs_sorted = np.sort(x)
        fig = go.Figure()
        fig.add_scatter(x=np.r_[xs_sorted[0], xs_sorted], y=np.r_[0, np.arange(1, n + 1) / n], mode="lines",
                        line=dict(shape="hv", color=ARDOISE), name="Empirique")
        with np.errstate(all="ignore"):
            fig.add_scatter(x=xs, y=a.cdf(xs), mode="lines", line=dict(color=ORANGE, width=3), name=a.nom)
        st.plotly_chart(layout(fig, "", s.name or "Valeur", "Probabilité cumulée", height=380), width="stretch",
                        config=CONFIG)

# ---------------------------------------------------------------- Probabilités et capabilité
with st.container(border=True):
    st.markdown(f"**Utiliser la loi ajustée ({a.nom})** : probabilités et capabilité pour données non normales")
    c1, c2 = st.columns(2)
    lsi = c1.number_input("Limite inférieure LSI (vide = aucune)", value=None, format="%.6g", key="dist_lsi")
    lss = c2.number_input("Limite supérieure LSS (vide = aucune)", value=None, format="%.6g", key="dist_lss")
    if lsi is None and lss is None:
        st.caption("Saisissez au moins une limite pour obtenir la proportion hors limites (PPM) et les indices "
                   "de capabilité calculés par la méthode des percentiles.")
    else:
        with np.errstate(all="ignore"):
            p_bas = float(a.cdf(np.array([lsi]))[0]) if lsi is not None else 0.0
            p_haut = float(1 - a.cdf(np.array([lss]))[0]) if lss is not None else 0.0
            p_lo, med, p_hi = np.atleast_1d(a.ppf(np.array([0.00135, 0.5, 0.99865])))
        obs = np.mean(((x < lsi) if lsi is not None else False) | ((x > lss) if lss is not None else False))
        k = st.columns(4)
        k[0].metric("Prévu sous LSI", f"{p_bas:.3%}" if lsi is not None else "—")
        k[1].metric("Prévu au-dessus de LSS", f"{p_haut:.3%}" if lss is not None else "—")
        k[2].metric("PPM prévus (total)", f"{(p_bas + p_haut) * 1e6:,.0f}".replace(",", " "))
        k[3].metric("Observé hors limites", f"{obs:.2%}")
        ind = []
        if lsi is not None and lss is not None:
            ind.append(("Pp", (lss - lsi) / (p_hi - p_lo)))
        if lss is not None:
            ind.append(("Ppu", (lss - med) / (p_hi - med)))
        if lsi is not None:
            ind.append(("Ppl", (med - lsi) / (med - p_lo)))
        ind.append(("Ppk", min(v for nm, v in ind if nm in ("Ppu", "Ppl"))))
        st.dataframe(pd.DataFrame({nm: [fmt(v, 3)] for nm, v in ind}), hide_index=True, width="stretch")
        st.caption(f"Méthode des percentiles : médiane M = {fmt(med)}, P0,135 % = {fmt(p_lo)}, P99,865 % = {fmt(p_hi)}. "
                   "Pp = (LSS − LSI)/(P99,865 − P0,135) ; Ppu = (LSS − M)/(P99,865 − M) ; Ppl = (M − LSI)/(M − P0,135). "
                   "Pour une loi normale, ces indices coïncident avec Pp et Ppk usuels.")

method(r"""
- **Ajustement** : chaque loi est ajustée par le **maximum de vraisemblance** (les paramètres qui rendent les données
  observées les plus probables).
- **Classement par l'AICc** : $\mathrm{AICc} = -2\ln L + 2k + \dfrac{2k(k+1)}{n-k-1}$, où $k$ est le nombre de paramètres.
  Le terme $2k$ pénalise la complexité : une loi à 8 paramètres (mélange de 3 normales) doit vraiment mieux décrire les
  données pour passer devant une loi à 2 paramètres. **Plus l'AICc est petit, meilleur est l'ajustement.** Un écart
  inférieur à 2 n'est pas significatif ; au-delà de 10, la loi moins bien classée est nettement moins plausible. Le
  **poids d'Akaike** donne la probabilité relative de chaque loi parmi celles testées.
- **BIC** : même principe, pénalité plus forte ($k\ln n$). **KS** (Kolmogorov-Smirnov) : plus grand écart entre la
  répartition empirique et la loi ajustée. **A²** (Anderson-Darling) : écart pondéré, plus sensible aux queues.
- **Les lois** : normale ; Cauchy (queues très épaisses) ; Student t (queues épaisses, ν degrés de liberté) ;
  **SHASH** (sinus-arcsinus hyperbolique : $Z = \sinh(\delta\,\mathrm{arcsinh}((x-\theta)/\sigma) - \gamma)$ suit une
  loi normale ; γ règle l'asymétrie, δ l'épaisseur des queues) ; SHASH avec **Dirac en 0** (une proportion π de zéros
  exacts, le reste suit une SHASH) ; exponentielle ; **ex-gaussienne** (somme d'une normale et d'une exponentielle,
  fréquente pour des temps) ; gamma, log-normale et Weibull (seuil 0) ; **mélanges de 2 ou 3 normales** (populations
  mélangées : deux machines, deux équipes), ajustés par l'algorithme EM ; **Johnson** : la meilleure des familles SU
  (non bornée), SB (bornée) et SL (log-normale à seuil), avec $Z = \gamma + \delta\,g\big((x-\theta)/\sigma\big)$ normale.
- **Erreurs types** : inverse de la hessienne de la log-vraisemblance (approximation asymptotique, d'autant meilleure
  que n est grand) ; IC 95 % = estimation ± 1,96 erreur type.
- La meilleure loi au sens de l'AICc n'est pas forcément la « vraie » : vérifiez le diagramme Q-Q, la cohérence
  physique (un temps ne peut pas être négatif) et préférez une loi simple à qualité égale.
""")
