#!/usr/bin/env python3
"""Subset 2-5: a K-block shift of about one block, and the scores that follow.

Reads the reference cloud and the Gemini-3.8 round-1 labels. Writes only
paper/Proxy4Tun_release2/figs/error_k_position.pdf and .png.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.font_manager import FontProperties
from matplotlib.lines import Line2D

REPO = Path(__file__).resolve().parents[2]
REF = REPO / "data" / "release2" / "references" / "2-5" / "final.csv"
GEM = REPO / "data" / "release2.1" / "refinement" / "gemini38" / "2-5" / "round1" / "only_label.csv"
OUT = REPO / "paper" / "Proxy4Tun_release2" / "figs"
LATO = Path("/usr/share/fonts/truetype/lato/Lato-Regular.ttf")

MIOU = (0.893, 0.708)
PROXY = (0.710, 0.729)


def _lato(size: float) -> FontProperties:
    if LATO.is_file():
        return FontProperties(fname=str(LATO), size=size)
    return FontProperties(family="sans-serif", size=size)


def _k_handles() -> list[Line2D]:
    return [
        Line2D(
            [0], [0],
            marker="o", color="none",
            markerfacecolor="white", markeredgecolor="#1E8449", markeredgewidth=1.2,
            markersize=7, label="Reference K-block",
        ),
        Line2D(
            [0], [0],
            marker="o", color="none",
            markerfacecolor="white", markeredgecolor="#C0392B", markeredgewidth=1.2,
            markersize=7, label="Gemini-3.8 K-block",
        ),
        Line2D(
            [0], [0],
            marker="o", color="none",
            markerfacecolor="#C0392B", markeredgecolor="#C0392B", markeredgewidth=0,
            markersize=5, label="Mis-labeled block",
        ),
    ]


def draw_mislocation(ax, rings, ring, theta, sel, colors, mislabeled, *, title: str) -> list[Line2D]:
    fp12, fp14, fp15 = _lato(12), _lato(14), _lato(15)
    order = np.argsort(mislabeled.astype(np.int8))
    ax.scatter(
        ring[sel][order] + 1,
        theta[sel][order],
        c=colors[order],
        s=4,
        alpha=0.55,
        linewidths=0,
        edgecolors="none",
        rasterized=True,
    )
    xs = [r[0] for r in rings]
    y_ref = [r[1] for r in rings]
    moved = [i for i, r in enumerate(rings) if abs(r[3]) >= 0.2]
    ax.scatter(
        xs, y_ref, s=36, facecolor="white", edgecolor="#1E8449", linewidths=1.4, zorder=4
    )
    ax.scatter(
        [xs[i] for i in moved],
        [rings[i][2] for i in moved],
        s=36,
        facecolor="white",
        edgecolor="#C0392B",
        linewidths=1.4,
        zorder=5,
    )
    for r, a, b, d in rings:
        if abs(d) < 0.2:
            continue
        ax.annotate(
            f"{abs(d):.2f}m",
            (r, (a + b) / 2),
            textcoords="offset points",
            xytext=(8, 0),
            fontproperties=fp12,
            color="#922B21",
            ha="left",
            va="center",
        )
    ax.set_xlabel("Ring index", fontproperties=fp14, labelpad=10)
    ax.set_ylabel("Circumferential position (m)", fontproperties=fp14)
    ax.set_xticks(xs)
    ax.set_xlim(0.4, 10.6)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    for label in ax.get_xticklabels() + ax.get_yticklabels():
        label.set_fontproperties(fp12)
    ax.set_title(title, fontproperties=fp15, pad=8)
    return _k_handles()


def draw_scores(ax, *, title: str) -> list[Line2D]:
    fp12, fp14, fp15 = _lato(12), _lato(14), _lato(15)
    gt_color = "#60C4B0"
    proxy_color = "#9B1B2E"
    ax.plot([0, 1], MIOU, "-o", color=gt_color, lw=2.2, ms=8, label="GT mIoU")
    ax.plot([0, 1], PROXY, "-o", color=proxy_color, lw=2.2, ms=8, label="Proxy score")
    ax.set_xlim(-0.25, 1.45)
    ax.set_ylim(0.64, 0.98)
    ax.set_xticks([0, 1], ["Reference", "Gemini-3.8"])
    ax.set_ylabel("Score", fontproperties=fp14)
    ax.set_title(title, fontproperties=fp15, pad=8)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    for label in ax.get_xticklabels() + ax.get_yticklabels():
        label.set_fontproperties(fp12)
    ax.annotate(
        "0.893", (0, MIOU[0]), textcoords="offset points", xytext=(-10, 6),
        ha="right", fontproperties=fp12, color=gt_color,
    )
    ax.annotate(
        "0.708", (1, MIOU[1]), textcoords="offset points", xytext=(8, -12),
        ha="left", fontproperties=fp12, color=gt_color,
    )
    ax.annotate(
        "0.710", (0, PROXY[0]), textcoords="offset points", xytext=(-10, -14),
        ha="right", fontproperties=fp12, color=proxy_color,
    )
    ax.annotate(
        "0.729", (1, PROXY[1]), textcoords="offset points", xytext=(8, 6),
        ha="left", fontproperties=fp12, color=proxy_color,
    )
    return [
        Line2D([0], [0], color=gt_color, marker="o", lw=2.2, ms=8, label="GT mIoU"),
        Line2D([0], [0], color=proxy_color, marker="o", lw=2.2, ms=8, label="Proxy score"),
    ]


def main() -> None:
    ref = pd.read_csv(REF, usecols=["theta", "pred", "pred_ring"])
    gem = pd.read_csv(GEM, usecols=["pred_labels"])
    theta = ref["theta"].to_numpy()
    ring = ref["pred_ring"].to_numpy()
    pa = ref["pred"].to_numpy()
    pb = gem["pred_labels"].to_numpy()
    if len(theta) != len(pb):
        raise SystemExit(f"row mismatch: reference {len(theta)} vs Gemini {len(pb)}")

    rings = []
    for r in range(int(ring.max()) + 1):
        m = ring == r
        if int(m.sum()) < 50:
            continue
        ma = m & (pa == 1)
        # Background painted as K pulls the median without moving the block.
        mb = m & (pb == 1) & (pa > 0)
        if ma.sum() < 30 or mb.sum() < 30:
            continue
        k_ref = float(np.median(theta[ma]))
        k_gem = float(np.median(theta[mb]))
        rings.append((r + 1, k_ref, k_gem, k_gem - k_ref))

    rng = np.random.default_rng(0)
    keep = []
    for r, *_ in rings:
        idx = np.flatnonzero(ring == (r - 1))
        take = min(900, len(idx))
        keep.append(rng.choice(idx, size=take, replace=False))
    sel = np.concatenate(keep)

    g = pa[sel]
    q = pb[sel]
    mislabeled = (g > 0) & (q > 0) & (g != q)
    colors = np.where(mislabeled, "#C0392B", "#D5D8DC")

    plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False})
    combined_panels(rings, ring, theta, sel, colors, mislabeled)
    moved = [(r, round(d, 3)) for r, _, _, d in rings if abs(d) >= 0.2]
    print("shifted rings", moved)


def combined_panels(rings, ring, theta, sel, colors, mislabeled) -> None:
    """Equal plot boxes; K-block legend sits below both charts."""
    fp12 = _lato(12)
    fig_w, fig_h = 11.2, 6.02
    left_m, gap, right_m = 0.98, 0.78, 0.18
    top_m = 0.42
    pad_ticks, pad_leg, pad_abc, pad_bot = 0.58, 0.34, 0.26, 0.06
    bottom_m = pad_ticks + pad_leg + pad_abc + pad_bot
    ax_h = fig_h - top_m - bottom_m
    ax_w = (fig_w - left_m - gap - right_m) / 2
    fig = plt.figure(figsize=(fig_w, fig_h))
    y0 = bottom_m / fig_h
    h = ax_h / fig_h
    ax_a = fig.add_axes([left_m / fig_w, y0, ax_w / fig_w, h])
    ax_b = fig.add_axes([(left_m + ax_w + gap) / fig_w, y0, ax_w / fig_w, h])
    handles_a = draw_mislocation(
        ax_a, rings, ring, theta, sel, colors, mislabeled, title="K-block mislocation"
    )
    handles_b = draw_scores(ax_b, title="Higher-proxy/Lower mIoU error")
    leg_y = (pad_bot + pad_abc + pad_leg) / fig_h
    legends = []
    for ax, handles, ncol, hpad in (
        (ax_a, handles_a, 3, 0.15),
        (ax_b, handles_b, 2, 0.4),
    ):
        pos = ax.get_position()
        legends.append(
            fig.legend(
                handles=handles,
                loc="upper center",
                ncol=ncol,
                frameon=False,
                prop=fp12,
                handlelength=1.0 if ncol == 3 else 1.5,
                handletextpad=hpad,
                columnspacing=1.2,
                bbox_to_anchor=((pos.x0 + pos.x1) / 2, leg_y),
            )
        )
    fig.add_artist(legends[0])
    for ax, tag in zip((ax_a, ax_b), ("(a)", "(b)")):
        pos = ax.get_position()
        fig.text(
            (pos.x0 + pos.x1) / 2,
            pad_bot / fig_h,
            tag,
            ha="center",
            va="bottom",
            fontproperties=fp12,
        )
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / "error_panels.pdf")
    fig.savefig(OUT / "error_panels.png", dpi=600)
    plt.close(fig)
    print(f"wrote {OUT / 'error_panels.png'}")


if __name__ == "__main__":
    main()
