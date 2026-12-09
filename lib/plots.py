"""Graphiques Plotly aux couleurs ISAE-Supméca."""
import numpy as np
import plotly.graph_objects as go

from lib.ui import ARDOISE, ORANGE, GRIS, BLEU, GRIS_CLAIR

FONT = dict(family="Source Sans Pro, Arial, sans-serif", size=13, color="#2E303B")


def layout(fig: go.Figure, title: str = "", xtitle: str = "", ytitle: str = "", height: int = 380,
           legend: bool = True) -> go.Figure:
    fig.update_layout(
        title=dict(text=title, font=dict(size=15, color=ARDOISE)), height=height,
        margin=dict(l=50, r=20, t=50 if title else 20, b=45), font=FONT,
        plot_bgcolor="white", paper_bgcolor="white", showlegend=legend,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        hoverlabel=dict(bgcolor="white"),
    )
    fig.update_xaxes(title=xtitle, showgrid=True, gridcolor=GRIS_CLAIR, zeroline=False, linecolor=GRIS)
    fig.update_yaxes(title=ytitle, showgrid=True, gridcolor=GRIS_CLAIR, zeroline=False, linecolor=GRIS)
    return fig


def _rgba(hex_color: str, a: float) -> str:
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return f"rgba({r},{g},{b},{a})"


def density_plot(dist, discrete: bool = False, regions=(), vlines=(), title: str = "", xtitle: str = "x",
                 xrange=None, name: str = "Densité") -> go.Figure:
    """Densité (ou loi de probabilité) avec zones ombrées.

    regions : liste de (a, b) — bornes de zones à colorer (None = infini)
    vlines  : liste de (x, libellé, couleur)
    """
    fig = go.Figure()
    if discrete:
        lo, hi = xrange or (int(dist.ppf(0.0005)), int(dist.ppf(0.9995)))
        lo, hi = int(np.floor(lo)), int(np.ceil(hi))
        k = np.arange(min(lo, hi), max(lo, hi) + 1)
        pmf = dist.pmf(k)

        def inside(v):
            return any((a is None or v >= a) and (b is None or v <= b) for a, b in regions)
        colors = [ORANGE if inside(v) else "#B9BBC4" for v in k]
        fig.add_bar(x=k, y=pmf, marker_color=colors, name="P(X = k)",
                    hovertemplate="k = %{x}<br>P = %{y:.5f}<extra></extra>")
        ytitle = "P(X = k)"
    else:
        lo, hi = xrange or (dist.ppf(0.0005), dist.ppf(0.9995))
        x = np.linspace(lo, hi, 600)
        y = dist.pdf(x)
        fig.add_scatter(x=x, y=y, mode="lines", line=dict(color=ARDOISE, width=2.5), name=name,
                        hovertemplate="x = %{x:.4g}<br>f(x) = %{y:.4g}<extra></extra>")
        for a, b in regions:
            a2 = lo if a is None else max(a, lo)
            b2 = hi if b is None else min(b, hi)
            if b2 <= a2:
                continue
            xs = np.linspace(a2, b2, 200)
            fig.add_scatter(x=np.r_[a2, xs, b2], y=np.r_[0, dist.pdf(xs), 0], fill="toself",
                            fillcolor=_rgba(ORANGE, .55), line=dict(width=0), hoverinfo="skip",
                            showlegend=False)
        ytitle = "Densité f(x)"
    for xv, lab, col in vlines:
        fig.add_vline(x=xv, line=dict(color=col or ORANGE, width=2, dash="dash"),
                      annotation_text=lab, annotation_position="top")
    return layout(fig, title, xtitle, ytitle, legend=False)


def histogram(values, nbins=None, title: str = "", xtitle: str = "", color: str = ARDOISE,
              density: bool = False, name: str = "Données") -> go.Figure:
    fig = go.Figure()
    fig.add_histogram(x=np.asarray(values), nbinsx=nbins, marker_color=_rgba(color, .8),
                      marker_line=dict(color="white", width=1), name=name,
                      histnorm="probability density" if density else None)
    return layout(fig, title, xtitle, "Densité" if density else "Effectif", legend=False)


def add_curve(fig: go.Figure, x, y, name: str, color: str = ORANGE, dash: str = "solid"):
    fig.add_scatter(x=x, y=y, mode="lines", name=name, line=dict(color=color, width=2.5, dash=dash))
    fig.update_layout(showlegend=True)
    return fig


def interval_plot(rows, title: str = "", xtitle: str = "", ref: float | None = None,
                  ref_label: str = "") -> go.Figure:
    """rows : liste de (libellé, estimation, borne_inf, borne_sup)."""
    fig = go.Figure()
    for i, (lab, est, lo, hi) in enumerate(rows):
        fig.add_scatter(x=[lo, hi], y=[lab, lab], mode="lines+markers",
                        line=dict(color=ORANGE, width=5), marker=dict(symbol="line-ns", size=18,
                                                                     line=dict(width=3, color=ORANGE)),
                        showlegend=False, hovertemplate="%{x:.5g}<extra></extra>")
        fig.add_scatter(x=[est], y=[lab], mode="markers", marker=dict(color=ARDOISE, size=12),
                        showlegend=False, hovertemplate="Estimation : %{x:.5g}<extra></extra>")
    if ref is not None:
        fig.add_vline(x=ref, line=dict(color=BLEU, dash="dash", width=2), annotation_text=ref_label)
    return layout(fig, title, xtitle, "", height=120 + 60 * len(rows), legend=False)
