"""Écrans des calculateurs d'intervalles de confiance et de tests d'hypothèse.

Chaque fonction render_* affiche une page complète ; mode = "ic" ou "test".
"""
import math

import numpy as np
import pandas as pd
import streamlit as st
from scipy import stats

from lib import inference as inf
from lib.data import series_input, groups_input, table_input, numeric_columns, as_numeric
from lib.plots import density_plot, interval_plot, histogram
from lib.ui import (header, box, fmt, fmt_p, decision, method, alpha_input, conf_input,
                    ORANGE, BLEU, ARDOISE)

SIDES = {"Bilatéral": "two", "Borne inférieure seule": "lower", "Borne supérieure seule": "upper"}
ALTS = {"≠": "two", ">": "greater", "<": "less"}
SUMMARY, DATA = "Statistiques résumées", "Données"


# ───────────────────────────── Widgets communs ─────────────────────────────

def side_input(key):
    return SIDES[st.radio("Type d'intervalle", list(SIDES), horizontal=True, key=f"{key}_side")]


def alt_input(key, lhs: str, rhs: str):
    a = st.radio("Hypothèse alternative Hₐ", list(ALTS), horizontal=True, key=f"{key}_alt",
                 format_func=lambda s: f"{lhs} {s} {rhs}")
    return ALTS[a], a


def _interval_text(lo, hi, d=4):
    l = "−∞" if lo == -math.inf else fmt(lo, d)
    h = "+∞" if hi == math.inf else fmt(hi, d)
    return f"[ {l} ; {h} ]"


def _clip_for_plot(lo, hi, est, se):
    w = 4 * (se if se and se > 0 else max(abs(est), 1) * 0.1)
    return (est - w if lo == -math.inf else lo), (est + w if hi == math.inf else hi)


def mean_source(key, label, default_file, default_sheet=None, default_col=None, default_text="",
                summary_defaults=(25, 50.0, 2.0)):
    """Renvoie (n, x̄, s, données ou None)."""
    mode = st.segmented_control(f"Saisie {label}".strip(), [DATA, SUMMARY], default=DATA,
                                key=f"{key}_how") or DATA
    if mode == SUMMARY:
        c = st.columns(3)
        n = c[0].number_input("n", 2, 10**7, summary_defaults[0], key=f"{key}_n")
        m = c[1].number_input("Moyenne x̄", value=float(summary_defaults[1]), format="%.6g", key=f"{key}_m")
        s = c[2].number_input("Écart-type s", value=float(summary_defaults[2]), min_value=1e-12,
                              format="%.6g", key=f"{key}_s")
        return int(n), float(m), float(s), None
    x = series_input(key, "Source", default_file, default_sheet, default_col, default_text)
    if x is None or len(x) < 2:
        st.info("Au moins 2 valeurs sont nécessaires.")
        st.stop()
    n, m, s = inf.summarize(x)
    st.caption(f"n = {n} · x̄ = {fmt(m)} · s = {fmt(s)}")
    return n, m, s, x


def stat_plot(res: inf.TestResult, alpha: float, alt: str, title="Statistique de test sous H₀"):
    d = res.dist
    if d is None:
        return
    if res.stat_name in ("F", "χ²"):
        if alt == "two":
            regions = [(None, d.ppf(alpha / 2)), (d.ppf(1 - alpha / 2), None)]
        elif alt == "greater":
            regions = [(d.ppf(1 - alpha), None)]
        else:
            regions = [(None, d.ppf(alpha))]
    else:
        if alt == "two":
            regions = [(None, d.ppf(alpha / 2)), (d.ppf(1 - alpha / 2), None)]
        elif alt == "greater":
            regions = [(d.ppf(1 - alpha), None)]
        else:
            regions = [(None, d.ppf(alpha))]
    lo, hi = d.ppf(0.0005), d.ppf(0.9995)
    lo, hi = min(lo, res.stat - 0.5), max(hi, res.stat + 0.5)
    if res.stat_name in ("F", "χ²"):
        lo = max(lo, 0)
    fig = density_plot(d, False, regions, [(res.stat, f"{res.stat_name} = {fmt(res.stat, 3)}", BLEU)],
                       title=title + " — zone orange : rejet de H₀", xtitle=res.stat_name, xrange=(lo, hi))
    st.plotly_chart(fig, width="stretch")


def data_hist(x, title, ref=None, ref_label=""):
    fig = histogram(x, title=title, xtitle=getattr(x, "name", "") or "")
    fig.update_layout(height=280)
    if ref is not None:
        fig.add_vline(x=ref, line=dict(color=ORANGE, dash="dash", width=2), annotation_text=ref_label)
    st.plotly_chart(fig, width="stretch")


def normality_note(x):
    if x is None or len(x) < 3:
        return
    p = stats.shapiro(x).pvalue if len(x) <= 5000 else stats.normaltest(x).pvalue
    if p < 0.05 and len(x) < 30:
        box(f"Attention : le test de Shapiro-Wilk suggère que les données ne sont pas normales "
            f"(p = {fmt_p(p)}) et n = {len(x)} < 30. Le résultat basé sur la loi t est à interpréter avec prudence ; "
            "envisagez un test non paramétrique.")
    else:
        st.caption(f"Normalité (Shapiro-Wilk) : p = {fmt_p(p)}"
                   + (" — n ≥ 30 : le théorème central limite rend la méthode robuste." if len(x) >= 30 else ""))


# ───────────────────────────── Une moyenne ─────────────────────────────

def render_one_mean(mode: str):
    ic = mode == "ic"
    header("Intervalle de confiance pour une moyenne" if ic else "Test d'hypothèse pour une moyenne",
           "Estimer la moyenne μ d'une population à partir d'un échantillon." if ic else
           "Comparer la moyenne μ d'une population à une valeur de référence μ₀.")
    left, right = st.columns([1, 1.5], gap="large")
    with left:
        n, m, s, x = mean_source(f"m1{mode}", "", "ISAE-Supmeca-MZ-Capability-RepairTimes", default_text="")
        known = st.checkbox("σ de la population connu (méthode z)", key=f"m1{mode}_known")
        sigma = st.number_input("σ connu", value=float(s) if s == s else 1.0, min_value=1e-12, format="%.6g",
                                key=f"m1{mode}_sig") if known else None
        if ic:
            conf = conf_input(f"m1{mode}_conf")
            side = side_input(f"m1{mode}")
        else:
            mu0 = st.number_input("Valeur de référence μ₀", value=float(round(m, 2)), format="%.6g", key=f"m1{mode}_mu0")
            alt, sym = alt_input(f"m1{mode}", "μ", "μ₀")
            alpha = alpha_input(f"m1{mode}_alpha")
    with right:
        if ic:
            r = inf.ci_mean(n, m, s, conf, side, sigma)
            box(f"Intervalle de confiance à {conf*100:g} % pour μ : <b style='font-size:1.25rem'>"
                f"{_interval_text(r['lo'], r['hi'])}</b><br>Estimation x̄ = {fmt(m)} · marge d'erreur ± {fmt(r['margin'])}")
            lo, hi = _clip_for_plot(r["lo"], r["hi"], m, r["se"])
            st.plotly_chart(interval_plot([("μ", m, lo, hi)], xtitle="Moyenne"), width="stretch")
            c = st.columns(4)
            c[0].metric("Erreur type", fmt(r["se"]))
            c[1].metric("Quantile " + ("z" if sigma else "t"), fmt(r["q"]))
            c[2].metric("Degrés de liberté", "—" if r["df"] is None else r["df"])
            c[3].metric("n", n)
            if not sigma:
                rs = inf.ci_sd(n, s, conf, side)
                st.caption(f"Intervalle de confiance à {conf*100:g} % pour l'écart-type σ : {_interval_text(rs['lo'], rs['hi'])}")
            st.caption(f"Interprétation : on a {conf*100:g} % de confiance que la moyenne de la population se trouve dans "
                       "cet intervalle (sur un grand nombre d'échantillons, environ "
                       f"{conf*100:g} % des intervalles ainsi construits contiennent μ).")
        else:
            r = inf.test_mean(n, m, s, mu0, alt, sigma)
            c = st.columns(4)
            c[0].metric(f"Statistique {r.stat_name}", fmt(r.stat, 4))
            c[1].metric("p-value", fmt_p(r.p))
            c[2].metric("ddl", "—" if r.df is None else r.df)
            c[3].metric("x̄ − μ₀", fmt(m - mu0))
            decision(r.p, alpha, f"μ = {fmt(mu0)}", f"la moyenne est {'différente de' if alt == 'two' else ('supérieure à' if alt == 'greater' else 'inférieure à')} {fmt(mu0)}")
            stat_plot(r, alpha, alt)
            rc = inf.ci_mean(n, m, s, 1 - alpha, "two" if alt == "two" else ("lower" if alt == "greater" else "upper"), sigma)
            st.caption(f"Intervalle de confiance associé ({(1 - alpha)*100:g} %) : {_interval_text(rc['lo'], rc['hi'])}")
        if x is not None:
            data_hist(x, "Distribution des données", m, "x̄")
            normality_note(x)
            if not ic:
                w = stats.wilcoxon(np.asarray(x) - mu0, alternative={"two": "two-sided"}.get(alt, alt))
                st.caption(f"Alternative non paramétrique — test des rangs signés de Wilcoxon (médiane = μ₀) : "
                           f"p = {fmt_p(w.pvalue)}")
    method(r"""
- Erreur type : $SE = s/\sqrt n$ ; statistique $t = \dfrac{\bar x - \mu_0}{s/\sqrt n}$ avec $n-1$ degrés de liberté.
- Intervalle bilatéral : $\bar x \pm t_{1-\alpha/2,\,n-1}\, s/\sqrt n$.
- Si σ est connu : on remplace $s$ par σ et la loi t par la loi normale (méthode z).
- IC de σ : $\left[\sqrt{\frac{(n-1)s^2}{\chi^2_{1-\alpha/2}}}\ ;\ \sqrt{\frac{(n-1)s^2}{\chi^2_{\alpha/2}}}\right]$.
- Conditions : observations indépendantes ; population normale ou $n$ assez grand (≈ 30).
""")


# ───────────────────────────── Une proportion ─────────────────────────────

def prop_source(key, label="", dflt=(8, 100), default_col="Result"):
    mode = st.segmented_control(f"Saisie {label}".strip(), [SUMMARY, DATA], default=SUMMARY, key=f"{key}_how") or SUMMARY
    if mode == SUMMARY:
        c = st.columns(2)
        n = c[0].number_input("Taille n", 1, 10**8, dflt[1], key=f"{key}_n")
        x = c[1].number_input("Nombre de « succès » x", 0, int(n), min(dflt[0], int(n)), key=f"{key}_x")
        return int(x), int(n)
    df, _ = table_input(key, "ISAE-Supmeca-MZ-Attribute Data", "Donnees empilees")
    if df is None:
        st.stop()
    cols = list(df.columns)
    col = st.selectbox("Colonne (catégories)", cols, index=cols.index(default_col) if default_col in cols else 0,
                       key=f"{key}_col")
    vals = df[col].dropna().astype(str)
    lev = sorted(vals.unique())
    succ = st.selectbox("Modalité comptée comme « succès »", lev, key=f"{key}_lev")
    x, n = int((vals == succ).sum()), int(len(vals))
    st.caption(f"x = {x} « {succ} » sur n = {n}")
    return x, n


def render_one_prop(mode: str):
    ic = mode == "ic"
    header("Intervalle de confiance pour une proportion" if ic else "Test d'hypothèse pour une proportion",
           "Estimer une proportion p (taux de défectueux, taux de satisfaction…)." if ic else
           "Comparer une proportion p à une valeur de référence p₀.")
    left, right = st.columns([1, 1.5], gap="large")
    with left:
        x, n = prop_source(f"p1{mode}")
        if ic:
            conf = conf_input(f"p1{mode}_conf")
            side = side_input(f"p1{mode}")
            meth = st.radio("Méthode", ["Wilson (recommandée)", "Exacte (Clopper-Pearson)", "Wald (approximation normale)"],
                            key=f"p1{mode}_meth")
        else:
            p0 = st.number_input("Proportion de référence p₀", 0.0001, 0.9999, 0.05, 0.01, format="%.4f", key=f"p1{mode}_p0")
            alt, sym = alt_input(f"p1{mode}", "p", "p₀")
            meth = st.radio("Méthode", ["Exacte (binomiale)", "Approximation normale (z)"], key=f"p1{mode}_meth")
            alpha = alpha_input(f"p1{mode}_alpha")
    with right:
        ph = x / n
        if ic:
            mk = "wilson" if meth.startswith("Wilson") else ("exact" if meth.startswith("Exacte") else "wald")
            r = inf.ci_prop(x, n, conf, side, mk)
            box(f"Intervalle de confiance à {conf*100:g} % pour p : <b style='font-size:1.25rem'>"
                f"{_interval_text(r['lo'], r['hi'])}</b><br>Estimation p̂ = {x}/{n} = {fmt(ph)} ({fmt(ph * 100, 2)} %)")
            st.plotly_chart(interval_plot([("p", ph, r["lo"], r["hi"])], xtitle="Proportion"), width="stretch")
            if mk == "wald" and (n * ph < 10 or n * (1 - ph) < 10):
                box("n·p̂ ou n·(1−p̂) < 10 : l'intervalle de Wald est peu fiable ici. Utilisez Wilson ou la méthode exacte.")
        else:
            mk = "exact" if meth.startswith("Exacte") else "z"
            r = inf.test_prop(x, n, p0, alt, mk)
            c = st.columns(3)
            c[0].metric("p̂", fmt(ph))
            c[1].metric("Statistique " + r.stat_name, fmt(r.stat, 4))
            c[2].metric("p-value", fmt_p(r.p))
            decision(r.p, alpha, f"p = {fmt(p0)}", f"la proportion est {'différente de' if alt == 'two' else ('supérieure à' if alt == 'greater' else 'inférieure à')} {fmt(p0)}")
            if mk == "z":
                stat_plot(r, alpha, alt)
                if n * p0 < 10 or n * (1 - p0) < 10:
                    box("n·p₀ ou n·(1−p₀) < 10 : l'approximation normale est peu fiable, préférez le test exact.")
            else:
                d = r.dist
                if alt == "two":
                    reg = [(x, None)] if x >= n * p0 else [(None, x)]
                elif alt == "greater":
                    reg = [(x, None)]
                else:
                    reg = [(None, x)]
                hi = max(int(d.ppf(0.9995)), x + 1)
                fig = density_plot(d, True, reg, title=f"Loi binomiale B({n}, {p0}) sous H₀ — en orange : "
                                   "valeurs au moins aussi extrêmes que x", xrange=(0, hi))
                st.plotly_chart(fig, width="stretch")
    method(r"""
- **Wald** : $\hat p \pm z\sqrt{\hat p(1-\hat p)/n}$ — simple mais mauvais pour $n$ petit ou $p$ proche de 0 ou 1.
- **Wilson** : intervalle « score », bonne couverture même pour de petits effectifs (recommandé).
- **Exacte (Clopper-Pearson)** : basée sur la loi binomiale (quantiles de la loi bêta), toujours valide, un peu large.
- **Test exact** : p-value calculée directement avec la loi binomiale $\mathcal B(n, p_0)$.
- **Test z** : $z = \dfrac{\hat p - p_0}{\sqrt{p_0(1-p_0)/n}}$, valable si $np_0 \ge 10$ et $n(1-p_0) \ge 10$.
""")


# ───────────────────────────── Deux moyennes ─────────────────────────────

def render_two_means(mode: str):
    ic = mode == "ic"
    header("Intervalle de confiance pour deux moyennes" if ic else "Test d'hypothèse pour deux moyennes",
           "Estimer la différence μ₁ − μ₂ entre deux populations." if ic else
           "Comparer les moyennes de deux populations (échantillons indépendants ou appariés).")
    left, right = st.columns([1, 1.5], gap="large")
    with left:
        design = st.radio("Plan", ["Échantillons indépendants", "Données appariées (avant / après…)"], key=f"m2{mode}_design")
        paired = design.startswith("Données")
        how = st.segmented_control("Saisie", [DATA, SUMMARY], default=DATA, key=f"m2{mode}_how") or DATA
        g = None
        if how == SUMMARY:
            if paired:
                st.caption("Saisissez les statistiques des **différences** d = x₁ − x₂.")
                c = st.columns(3)
                n = c[0].number_input("n (paires)", 2, 10**7, 20, key=f"m2{mode}_pn")
                md = c[1].number_input("Moyenne des d", value=1.0, format="%.6g", key=f"m2{mode}_pm")
                sd = c[2].number_input("Écart-type des d", value=2.0, min_value=1e-12, format="%.6g", key=f"m2{mode}_ps")
            else:
                st.markdown("**Échantillon 1**")
                c = st.columns(3)
                n1 = c[0].number_input("n₁", 2, 10**7, 20, key=f"m2{mode}_n1")
                m1 = c[1].number_input("x̄₁", value=10.0, format="%.6g", key=f"m2{mode}_m1")
                s1 = c[2].number_input("s₁", value=2.0, min_value=1e-12, format="%.6g", key=f"m2{mode}_s1")
                st.markdown("**Échantillon 2**")
                c = st.columns(3)
                n2 = c[0].number_input("n₂", 2, 10**7, 20, key=f"m2{mode}_n2")
                m2 = c[1].number_input("x̄₂", value=9.0, format="%.6g", key=f"m2{mode}_m2")
                s2 = c[2].number_input("s₂", value=2.5, min_value=1e-12, format="%.6g", key=f"m2{mode}_s2")
        else:
            if paired:
                g = groups_input(f"m2{mode}p", "ISAE-Supmeca-MZ-Paired t-test-Training", defaults=("Avant", "Après"))
                if g is None:
                    st.stop()
                (a1, x1), (a2, x2) = list(g.items())
                if len(x1) != len(x2):
                    st.error("Les deux colonnes appariées doivent avoir le même nombre de valeurs.")
                    st.stop()
                dlt = np.asarray(x1) - np.asarray(x2)
                n, md, sd = inf.summarize(dlt)
                st.caption(f"Différences d = {a1} − {a2} : n = {n}, moyenne = {fmt(md)}, s = {fmt(sd)}")
            else:
                g = groups_input(f"m2{mode}i", "ISAE-Supmeca-MZ-Two-Sample-T-Shipping", "Donnees en colonnes", defaults=("Nouveau", "Ancien"))
                if g is None:
                    st.stop()
                (a1, x1), (a2, x2) = list(g.items())
                n1, m1, s1 = inf.summarize(x1)
                n2, m2, s2 = inf.summarize(x2)
                st.caption(f"1 = {a1} (n={n1}, x̄={fmt(m1)}, s={fmt(s1)}) · 2 = {a2} (n={n2}, x̄={fmt(m2)}, s={fmt(s2)})")
        if not paired:
            eq = st.radio("Variances", ["Inégales (Welch, recommandé)", "Supposées égales (Student)"],
                          key=f"m2{mode}_eq").startswith("Supposées")
        if ic:
            conf = conf_input(f"m2{mode}_conf")
            side = side_input(f"m2{mode}")
        else:
            d0 = st.number_input("Différence sous H₀ (Δ₀)", value=0.0, format="%.6g", key=f"m2{mode}_d0")
            alt, sym = alt_input(f"m2{mode}", "μ₁ − μ₂", "Δ₀")
            alpha = alpha_input(f"m2{mode}_alpha")
    with right:
        if paired:
            if ic:
                r = inf.ci_mean(n, md, sd, conf, side)
                box(f"IC à {conf*100:g} % pour la différence moyenne μ_d : <b style='font-size:1.25rem'>"
                    f"{_interval_text(r['lo'], r['hi'])}</b><br>Différence moyenne observée = {fmt(md)}")
                lo, hi = _clip_for_plot(r["lo"], r["hi"], md, r["se"])
                st.plotly_chart(interval_plot([("μ₁ − μ₂", md, lo, hi)], xtitle="Différence", ref=0, ref_label="0"),
                                width="stretch")
            else:
                r = inf.test_mean(n, md, sd, d0, alt)
                _test_metrics(r, md - d0, "d̄ − Δ₀")
                decision(r.p, alpha, "les moyennes sont égales", "les deux moyennes diffèrent" if alt == "two" else
                         ("μ₁ − μ₂ > Δ₀" if alt == "greater" else "μ₁ − μ₂ < Δ₀"))
                stat_plot(r, alpha, alt)
                if g is not None:
                    w = stats.wilcoxon(dlt - d0, alternative={"two": "two-sided"}.get(alt, alt))
                    st.caption(f"Alternative non paramétrique — Wilcoxon rangs signés sur les différences : p = {fmt_p(w.pvalue)}")
        else:
            if ic:
                r = inf.ci_two_means(n1, m1, s1, n2, m2, s2, conf, side, eq)
                box(f"IC à {conf*100:g} % pour μ₁ − μ₂ : <b style='font-size:1.25rem'>{_interval_text(r['lo'], r['hi'])}</b>"
                    f"<br>Différence observée x̄₁ − x̄₂ = {fmt(r['diff'])} · ddl = {fmt(r['df'], 2)}")
                lo, hi = _clip_for_plot(r["lo"], r["hi"], r["diff"], r["se"])
                st.plotly_chart(interval_plot([("μ₁ − μ₂", r["diff"], lo, hi)], xtitle="Différence", ref=0, ref_label="0"),
                                width="stretch")
                if r["lo"] > 0 or r["hi"] < 0:
                    st.caption("L'intervalle ne contient pas 0 : la différence est significative au niveau correspondant.")
                else:
                    st.caption("L'intervalle contient 0 : pas de différence significative au niveau correspondant.")
            else:
                r = inf.test_two_means(n1, m1, s1, n2, m2, s2, d0, alt, eq)
                _test_metrics(r, m1 - m2, "x̄₁ − x̄₂")
                decision(r.p, alpha, "les moyennes sont égales", "les deux moyennes diffèrent" if alt == "two" else
                         ("μ₁ − μ₂ > Δ₀" if alt == "greater" else "μ₁ − μ₂ < Δ₀"))
                stat_plot(r, alpha, alt)
                if g is not None:
                    mw = stats.mannwhitneyu(x1, x2, alternative={"two": "two-sided"}.get(alt, alt))
                    st.caption(f"Alternative non paramétrique — Mann-Whitney : p = {fmt_p(mw.pvalue)}")
        if g is not None:
            import plotly.graph_objects as go
            from lib.plots import layout
            fig = go.Figure()
            for (lab, v), col in zip(g.items(), [ARDOISE, ORANGE]):
                fig.add_box(y=v, name=str(lab), marker_color=col, boxmean=True)
            layout(fig, "Comparaison des deux échantillons", "", "", height=300, legend=False)
            st.plotly_chart(fig, width="stretch")
    method(r"""
- **Indépendants, Welch** : $t = \dfrac{(\bar x_1-\bar x_2)-\Delta_0}{\sqrt{s_1^2/n_1+s_2^2/n_2}}$, ddl de Welch-Satterthwaite.
  Recommandé par défaut : il reste valable si les variances diffèrent.
- **Variances égales** : écart-type commun $s_p^2=\frac{(n_1-1)s_1^2+(n_2-1)s_2^2}{n_1+n_2-2}$, ddl $=n_1+n_2-2$.
- **Apparié** : on travaille sur les différences $d_i = x_{1i}-x_{2i}$ → test t à un échantillon sur $d$.
- Conditions : indépendance, normalité de chaque population (ou des différences), ou échantillons assez grands.
""")


def _test_metrics(r, diff, diff_label):
    c = st.columns(4)
    c[0].metric(diff_label, fmt(diff))
    c[1].metric(f"Statistique {r.stat_name}", fmt(r.stat, 4))
    c[2].metric("ddl", "—" if r.df is None else (fmt(r.df, 2) if not isinstance(r.df, tuple) else f"{r.df[0]} ; {r.df[1]}"))
    c[3].metric("p-value", fmt_p(r.p))


# ───────────────────────────── Deux proportions ─────────────────────────────

def render_two_props(mode: str):
    ic = mode == "ic"
    header("Intervalle de confiance pour deux proportions" if ic else "Test d'hypothèse pour deux proportions",
           "Estimer la différence p₁ − p₂." if ic else "Comparer deux proportions (ex. : taux de défauts avant / après).")
    left, right = st.columns([1, 1.5], gap="large")
    with left:
        st.markdown("**Échantillon 1**")
        x1, n1 = prop_source(f"p2{mode}a", "1", (30, 200))
        st.markdown("**Échantillon 2**")
        x2, n2 = prop_source(f"p2{mode}b", "2", (18, 200))
        if ic:
            conf = conf_input(f"p2{mode}_conf")
            side = side_input(f"p2{mode}")
            meth = st.radio("Méthode", ["Newcombe (score, recommandée)", "Wald (approximation normale)"], key=f"p2{mode}_m")
        else:
            alt, sym = alt_input(f"p2{mode}", "p₁", "p₂")
            meth = st.radio("Méthode", ["Test z (proportion commune)", "Test exact de Fisher"], key=f"p2{mode}_m")
            alpha = alpha_input(f"p2{mode}_alpha")
    with right:
        p1, p2 = x1 / n1, x2 / n2
        c = st.columns(3)
        c[0].metric("p̂₁", fmt(p1))
        c[1].metric("p̂₂", fmt(p2))
        c[2].metric("p̂₁ − p̂₂", fmt(p1 - p2))
        if ic:
            r = inf.ci_two_props(x1, n1, x2, n2, conf, side, "wald" if meth.startswith("Wald") else "newcombe")
            box(f"IC à {conf*100:g} % pour p₁ − p₂ : <b style='font-size:1.25rem'>{_interval_text(r['lo'], r['hi'])}</b>")
            st.plotly_chart(interval_plot([("p₁ − p₂", r["diff"], r["lo"], r["hi"])], xtitle="Différence de proportions",
                                          ref=0, ref_label="0"), width="stretch")
        else:
            r = inf.test_two_props(x1, n1, x2, n2, alt, "fisher" if "Fisher" in meth else "z")
            st.metric("p-value", fmt_p(r.p))
            decision(r.p, alpha, "p₁ = p₂", "les deux proportions diffèrent" if alt == "two" else
                     ("p₁ > p₂" if alt == "greater" else "p₁ < p₂"))
            if r.dist is not None:
                st.caption(f"z = {fmt(r.stat, 4)} · proportion commune sous H₀ = {fmt(r.extra['pooled'])}")
                stat_plot(r, alpha, alt)
            tab = pd.DataFrame({"Succès": [x1, x2], "Échecs": [n1 - x1, n2 - x2], "Total": [n1, n2]},
                               index=["Échantillon 1", "Échantillon 2"])
            st.dataframe(tab, width="stretch")
            chi = stats.chi2_contingency(tab[["Succès", "Échecs"]].values, correction=False)
            st.caption(f"Équivalent : test du khi-deux d'indépendance sur ce tableau 2×2, χ² = {fmt(chi.statistic, 4)}, "
                       f"p = {fmt_p(chi.pvalue)} (identique au test z bilatéral).")
    method(r"""
- **Test z** : $z = \dfrac{\hat p_1-\hat p_2}{\sqrt{\hat p(1-\hat p)(1/n_1+1/n_2)}}$ avec la proportion commune
  $\hat p = \dfrac{x_1+x_2}{n_1+n_2}$. Conditions : au moins 5 à 10 succès et échecs dans chaque groupe.
- **Fisher exact** : calcul exact sur le tableau 2×2, valable pour les petits effectifs.
- **IC de Wald** : $(\hat p_1-\hat p_2) \pm z\sqrt{\hat p_1(1-\hat p_1)/n_1 + \hat p_2(1-\hat p_2)/n_2}$.
- **IC de Newcombe** : combine les intervalles de Wilson de chaque proportion ; meilleure couverture.
""")


# ───────────────────────────── Deux variances ─────────────────────────────

def render_two_vars(mode: str):
    ic = mode == "ic"
    header("Intervalle de confiance pour deux variances" if ic else "Test d'hypothèse pour deux variances",
           "Estimer le rapport σ₁²/σ₂² (et σ₁/σ₂)." if ic else
           "Comparer la dispersion de deux populations (test F, Levene, Brown-Forsythe).")
    left, right = st.columns([1, 1.5], gap="large")
    with left:
        how = st.segmented_control("Saisie", [DATA, SUMMARY], default=DATA, key=f"v2{mode}_how") or DATA
        g = None
        if how == SUMMARY:
            c = st.columns(2)
            n1 = c[0].number_input("n₁", 2, 10**7, 25, key=f"v2{mode}_n1")
            s1 = c[1].number_input("s₁", value=2.0, min_value=1e-12, format="%.6g", key=f"v2{mode}_s1")
            c = st.columns(2)
            n2 = c[0].number_input("n₂", 2, 10**7, 25, key=f"v2{mode}_n2")
            s2 = c[1].number_input("s₂", value=1.5, min_value=1e-12, format="%.6g", key=f"v2{mode}_s2")
        else:
            g = groups_input(f"v2{mode}g", "ISAE-Supmeca-MZ-Test for Equal Variances", defaults=("Temps de réponse (min)", "Centre d'assistance"), stacked=True)
            if g is None:
                st.stop()
            (a1, x1), (a2, x2) = list(g.items())
            n1, _, s1 = inf.summarize(x1)
            n2, _, s2 = inf.summarize(x2)
            st.caption(f"1 = {a1} (n={n1}, s={fmt(s1)}) · 2 = {a2} (n={n2}, s={fmt(s2)})")
        if ic:
            conf = conf_input(f"v2{mode}_conf")
            side = side_input(f"v2{mode}")
        else:
            alt, sym = alt_input(f"v2{mode}", "σ₁²", "σ₂²")
            alpha = alpha_input(f"v2{mode}_alpha")
    with right:
        c = st.columns(3)
        c[0].metric("s₁", fmt(s1))
        c[1].metric("s₂", fmt(s2))
        c[2].metric("s₁² / s₂²", fmt(s1**2 / s2**2))
        if ic:
            r = inf.ci_var_ratio(n1, s1, n2, s2, conf, side)
            box(f"IC à {conf*100:g} % pour σ₁²/σ₂² : <b style='font-size:1.25rem'>{_interval_text(r['lo'], r['hi'])}</b><br>"
                f"IC pour σ₁/σ₂ : {_interval_text(math.sqrt(r['lo']), math.sqrt(r['hi']) if r['hi'] != math.inf else math.inf)}")
            hi = r["hi"] if r["hi"] != math.inf else r["ratio"] * 3
            st.plotly_chart(interval_plot([("σ₁²/σ₂²", r["ratio"], r["lo"], hi)], xtitle="Rapport des variances",
                                          ref=1, ref_label="1"), width="stretch")
            st.caption("Si l'intervalle contient 1, on ne peut pas conclure que les variances diffèrent.")
        else:
            r = inf.test_two_vars(n1, s1, n2, s2, alt)
            _test_metrics(r, s1**2 / s2**2, "Rapport s₁²/s₂²")
            decision(r.p, alpha, "σ₁² = σ₂²", "les variances diffèrent" if alt == "two" else
                     ("σ₁² > σ₂²" if alt == "greater" else "σ₁² < σ₂²"))
            stat_plot(r, alpha, alt)
            if g is not None:
                lev = stats.levene(x1, x2, center="mean")
                bf = stats.levene(x1, x2, center="median")
                st.dataframe(pd.DataFrame({
                    "Test": ["F (suppose la normalité)", "Levene", "Brown-Forsythe (médiane)"],
                    "Statistique": [fmt(r.stat, 4), fmt(lev.statistic, 4), fmt(bf.statistic, 4)],
                    "p-value": [fmt_p(r.p), fmt_p(lev.pvalue), fmt_p(bf.pvalue)],
                }), hide_index=True, width="stretch")
                st.caption("Le test F est très sensible à la non-normalité : en cas de doute, fiez-vous à Brown-Forsythe. "
                           "Levene et Brown-Forsythe sont bilatéraux.")
    method(r"""
- Statistique $F = s_1^2/s_2^2$ qui suit une loi de Fisher à $(n_1-1,\ n_2-1)$ ddl sous H₀ (populations normales).
- IC du rapport : $\left[\dfrac{s_1^2/s_2^2}{F_{1-\alpha/2}}\ ;\ \dfrac{s_1^2/s_2^2}{F_{\alpha/2}}\right]$.
- **Levene / Brown-Forsythe** : ANOVA sur les écarts absolus à la moyenne (Levene) ou à la médiane (Brown-Forsythe) ;
  robustes à la non-normalité.
""")
