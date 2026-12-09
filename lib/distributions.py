"""Catalogue des lois de probabilité utilisées par les calculateurs."""
from dataclasses import dataclass, field
from typing import Callable

import streamlit as st
from scipy import stats


@dataclass
class Param:
    name: str
    label: str
    default: float
    min: float | None = None
    max: float | None = None
    step: float = 0.1
    integer: bool = False


@dataclass
class Loi:
    nom: str
    params: list[Param]
    make: Callable
    discrete: bool = False
    formule: str = ""
    usage: str = ""
    extra: dict = field(default_factory=dict)


LOIS: dict[str, Loi] = {
    "Normale": Loi(
        "Normale", [Param("mu", "Moyenne μ", 0.0, step=0.1), Param("sigma", "Écart-type σ", 1.0, min=1e-9, step=0.1)],
        lambda p: stats.norm(p["mu"], p["sigma"]),
        formule=r"f(x)=\frac{1}{\sigma\sqrt{2\pi}}\,e^{-\frac{(x-\mu)^2}{2\sigma^2}}, \quad E[X]=\mu,\ V[X]=\sigma^2",
        usage="Mesures continues issues de nombreuses petites causes indépendantes (dimensions, masses, temps de cycle stables)."),
    "t de Student": Loi(
        "t de Student", [Param("df", "Degrés de liberté ν", 10, min=1, step=1, integer=True)],
        lambda p: stats.t(p["df"]),
        formule=r"E[X]=0\ (\nu>1),\quad V[X]=\frac{\nu}{\nu-2}\ (\nu>2)",
        usage="Statistique de test et intervalles de confiance sur une moyenne quand σ est estimé par s."),
    "Khi-deux χ²": Loi(
        "Khi-deux χ²", [Param("df", "Degrés de liberté ν", 5, min=1, step=1, integer=True)],
        lambda p: stats.chi2(p["df"]),
        formule=r"E[X]=\nu,\quad V[X]=2\nu",
        usage="Intervalle de confiance d'une variance, tests d'indépendance et d'ajustement."),
    "F de Fisher": Loi(
        "F de Fisher", [Param("dfn", "ν₁ (numérateur)", 5, min=1, step=1, integer=True),
                        Param("dfd", "ν₂ (dénominateur)", 10, min=1, step=1, integer=True)],
        lambda p: stats.f(p["dfn"], p["dfd"]),
        formule=r"E[X]=\frac{\nu_2}{\nu_2-2}\ (\nu_2>2)",
        usage="Comparaison de deux variances, ANOVA."),
    "Exponentielle": Loi(
        "Exponentielle", [Param("lam", "Taux λ", 1.0, min=1e-9, step=0.1)],
        lambda p: stats.expon(scale=1 / p["lam"]),
        formule=r"f(x)=\lambda e^{-\lambda x}\ (x\ge0),\quad E[X]=1/\lambda,\ V[X]=1/\lambda^2",
        usage="Durées entre événements aléatoires (temps entre pannes à taux constant, files d'attente)."),
    "Uniforme": Loi(
        "Uniforme", [Param("a", "Borne inférieure a", 0.0, step=0.1), Param("b", "Borne supérieure b", 1.0, step=0.1)],
        lambda p: stats.uniform(p["a"], max(p["b"] - p["a"], 1e-9)),
        formule=r"E[X]=\frac{a+b}{2},\quad V[X]=\frac{(b-a)^2}{12}",
        usage="Toutes les valeurs d'un intervalle sont également probables (erreur d'arrondi, position aléatoire)."),
    "Weibull": Loi(
        "Weibull", [Param("k", "Forme β", 1.5, min=1e-3, step=0.1), Param("scale", "Échelle η", 1.0, min=1e-9, step=0.1)],
        lambda p: stats.weibull_min(p["k"], scale=p["scale"]),
        formule=r"F(x)=1-e^{-(x/\eta)^\beta}",
        usage="Fiabilité, durées de vie ; données positives et asymétriques (capabilité non normale)."),
    "Log-normale": Loi(
        "Log-normale", [Param("mu", "μ (de ln X)", 0.0, step=0.1), Param("sigma", "σ (de ln X)", 0.5, min=1e-9, step=0.05)],
        lambda p: stats.lognorm(p["sigma"], scale=__import__("math").exp(p["mu"])),
        formule=r"\ln X \sim \mathcal{N}(\mu,\sigma^2),\quad E[X]=e^{\mu+\sigma^2/2}",
        usage="Grandeurs positives résultant de causes multiplicatives (temps de réparation, concentrations)."),
    "Binomiale": Loi(
        "Binomiale", [Param("n", "Nombre d'essais n", 20, min=1, step=1, integer=True),
                      Param("p", "Probabilité de succès p", 0.1, min=0.0, max=1.0, step=0.01)],
        lambda p: stats.binom(int(p["n"]), p["p"]), discrete=True,
        formule=r"P(X=k)=\binom{n}{k}p^k(1-p)^{n-k},\quad E[X]=np,\ V[X]=np(1-p)",
        usage="Nombre de pièces défectueuses dans un échantillon de n pièces."),
    "Poisson": Loi(
        "Poisson", [Param("lam", "Moyenne λ", 3.0, min=1e-9, step=0.1)],
        lambda p: stats.poisson(p["lam"]), discrete=True,
        formule=r"P(X=k)=e^{-\lambda}\frac{\lambda^k}{k!},\quad E[X]=V[X]=\lambda",
        usage="Nombre de défauts par unité (rayures par panneau, erreurs par facture)."),
}


def loi_inputs(key: str, default: str = "Normale") -> tuple[Loi, dict, object]:
    """Widgets de choix d'une loi et de ses paramètres. Renvoie (loi, paramètres, loi scipy figée)."""
    names = list(LOIS)
    nom = st.selectbox("Loi", names, index=names.index(default), key=f"{key}_loi")
    loi = LOIS[nom]
    vals = {}
    cols = st.columns(len(loi.params))
    for c, p in zip(cols, loi.params):
        if p.integer:
            vals[p.name] = c.number_input(p.label, value=int(p.default), min_value=int(p.min) if p.min is not None else None,
                                          step=1, key=f"{key}_{nom}_{p.name}")
        else:
            vals[p.name] = c.number_input(p.label, value=float(p.default), min_value=p.min, max_value=p.max,
                                          step=p.step, format="%.4g", key=f"{key}_{nom}_{p.name}")
    if nom == "Uniforme" and vals["b"] <= vals["a"]:
        st.error("La borne supérieure b doit être strictement supérieure à a.")
        st.stop()
    return loi, vals, loi.make(vals)
