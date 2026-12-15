#!/usr/bin/env python3
"""Redraw qc_gates.png from the current calibration table and degradation pairs."""

from __future__ import annotations

import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.font_manager import FontProperties
from matplotlib.lines import Line2D

PAPER = Path(__file__).resolve().parents[2]
ROOT = PAPER.parent
FIGS = PAPER / "manuscript" / "figs"
CAL = ROOT / "data" / "calibration" / "calibration_table.csv"
PAIRS = ROOT / "paper" / "09_degradation" / "pairs.csv"
LATO = Path("/usr/share/fonts/truetype/lato/Lato-Regular.ttf")

FAMILY_COLORS = {
    "staggered": "#2C73D2",
    "continuous": "#44BBA4",
    "complex": "#E67E22",
}
FAMILY_ORDER = ("staggered", "continuous", "complex")


def font(size: float) -> FontProperties:
    if LATO.is_file():
        return FontProperties(fname=str(LATO), size=size)
    return FontProperties(family="sans-serif", size=size)


def regulation(pq_ret: float, sc_fill: float, sc_edge: float) -> float:
    y = (0.026847 + 1.078327 * sc_fill + 0.031491 * sc_edge) + pq_ret * (
        -0.750483 + 0.084213 * sc_fill + 0.922933 * sc_edge
    )
    return float(np.clip(y, 0.0, 1.0))


def interaction(pq_ret: float, sc_fill: float, sc_edge: float) -> float:
    y = (
        0.040050
        - 0.775585 * pq_ret
        + 0.472952 * sc_fill
        + 0.017806 * sc_edge
        + 0.852193 * pq_ret * sc_fill
        + 0.974720 * pq_ret * sc_edge
    )
    return float(np.clip(y, 0.0, 1.0))


def sc_only(sc_fill: float, sc_edge: float, sc_dist: float) -> float:
    y = -0.070636 + 0.949728 * sc_fill + 0.157626 * sc_edge + 0.000514 * sc_dist
    return float(np.clip(y, 0.0, 1.0))


def trend(x: np.ndarray, y: np.ndarray, grid: np.ndarray, cap: float) -> np.ndarray:
    slope, intercept = np.polyfit(x, y, 1)
    out = slope * grid + intercept
    out = out.copy()
    out[grid > cap] = np.nan
    return out


def fit_to_proxy(x: np.ndarray, y: np.ndarray, y_end: float) -> tuple[np.ndarray, np.ndarray]:
    """Straight fit from the left edge until it reaches the highest proxy score."""
    slope, intercept = np.polyfit(x, y, 1)
    if slope <= 1e-9:
        x_end = 1.0
    else:
        x_end = (float(y_end) - float(intercept)) / float(slope)
    x_end = float(np.clip(x_end, 0.0, 1.0))
    xs = np.array([0.0, x_end], dtype=float)
    return xs, slope * xs + intercept


def plot_proxy_scatter(
    cal: list[dict],
    y_cal: np.ndarray,
    pred: np.ndarray,
    *,
    title: str,
    mae: float,
    line_label: str,
    outfile: str,
) -> None:
    fp12 = font(12)
    fp14 = font(14)
    fp15 = font(15)
    fig, ax = plt.subplots(figsize=(5.2, 5.2))
    grid = np.linspace(0.0, 1.0, 100)
    for fam in FAMILY_ORDER:
        idx = [i for i, r in enumerate(cal) if r["family"] == fam]
        ax.scatter(
            y_cal[idx],
            pred[idx],
            s=28,
            c=FAMILY_COLORS[fam],
            edgecolors="white",
            linewidths=0.35,
            label=fam.capitalize(),
            zorder=4,
        )
    ax.plot(
        grid,
        trend(y_cal, pred, grid, 0.8),
        color="0.1",
        ls="-",
        lw=1.5,
        label=line_label,
        zorder=6,
    )
    ax.set_xlim(-0.02, 1.02)
    ax.set_ylim(-0.02, 1.02)
    ax.set_xlabel("GT mIoU", fontproperties=fp14, labelpad=10)
    ax.set_ylabel(r"Proxy $\hat{y}$", fontproperties=fp14)
    ax.set_title(title, fontproperties=fp15, pad=8)
    ax.text(
        0.98,
        0.97,
        f"MAE={mae:.3f}",
        transform=ax.transAxes,
        ha="right",
        va="top",
        fontproperties=fp12,
    )
    ax.legend(loc="lower right", frameon=False, prop=fp12)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    for label in ax.get_xticklabels() + ax.get_yticklabels():
        label.set_fontproperties(fp12)
    fig.tight_layout()
    fig.savefig(FIGS / outfile, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"wrote {FIGS / outfile}")


def main() -> None:
    cal = list(csv.DictReader(CAL.open(encoding="utf-8")))
    pairs = list(csv.DictReader(PAIRS.open(encoding="utf-8")))
    if len(pairs) != 54:
        raise SystemExit(f"expected 54 pair rows, found {len(pairs)}")

    y_cal = np.array([float(r["mIoU"]) for r in cal], dtype=float)
    pred_reg = np.array(
        [
            regulation(float(r["pq_ret"]), float(r["sc_fill"]), float(r["sc_edge"]))
            for r in cal
        ],
        dtype=float,
    )
    pred_int = np.array(
        [
            interaction(float(r["pq_ret"]), float(r["sc_fill"]), float(r["sc_edge"]))
            for r in cal
        ],
        dtype=float,
    )
    pred_sc = np.array(
        [
            sc_only(float(r["sc_fill"]), float(r["sc_edge"]), float(r["sc_dist"]))
            for r in cal
        ],
        dtype=float,
    )
    # Corner text uses the published LOFO MAE of the frozen proxy, not the
    # in-sample fit error on the same 120 rows.
    mae_left = 0.061

    y_hold = np.array([float(r["gt_miou"]) for r in pairs], dtype=float)
    p_hold = np.array([float(r["proxy"]) for r in pairs], dtype=float)
    mae_right = float(np.mean(np.abs(p_hold - y_hold)))

    fp12 = font(12)
    fp14 = font(14)
    fp15 = font(15)
    fig, (ax_a, ax_b) = plt.subplots(1, 2, figsize=(10.8, 5.2))

    family_handles = []
    for fam in FAMILY_ORDER:
        idx = [i for i, r in enumerate(cal) if r["family"] == fam]
        family_handles.append(
            ax_a.scatter(
                y_cal[idx],
                pred_reg[idx],
                s=28,
                c=FAMILY_COLORS[fam],
                edgecolors="white",
                linewidths=0.35,
                label=fam.capitalize(),
                zorder=4,
            )
        )
    y_top_a = float(np.max(pred_reg))
    line_handles = [
        ax_a.plot(
            *fit_to_proxy(y_cal, pred_sc, y_top_a),
            color="#7F3C8D",
            ls=":",
            lw=1.4,
            label="SC-only",
            zorder=5,
        )[0],
        ax_a.plot(
            *fit_to_proxy(y_cal, pred_int, y_top_a),
            color="#2C73D2",
            ls=":",
            lw=1.4,
            label="PQ–SC interaction",
            zorder=5,
        )[0],
        ax_a.plot(
            *fit_to_proxy(y_cal, pred_reg, y_top_a),
            color="0.1",
            ls="-",
            lw=1.5,
            label="PQ–SC regulation",
            zorder=6,
        )[0],
    ]
    ax_a.set_xlim(-0.02, 1.02)
    ax_a.set_ylim(-0.02, 1.02)
    ax_a.set_xlabel("GT mIoU", fontproperties=fp14, labelpad=10)
    ax_a.set_ylabel(r"Proxy $\hat{y}$", fontproperties=fp14)
    ax_a.set_title("Proxy LOFO comparison", fontproperties=fp15, pad=8)
    ax_a.text(
        0.98,
        0.97,
        f"MAE={mae_left:.3f}",
        transform=ax_a.transAxes,
        ha="right",
        va="top",
        fontproperties=fp12,
    )
    family_legend = ax_a.legend(
        handles=family_handles,
        loc="upper left",
        frameon=False,
        prop=fp12,
    )
    ax_a.add_artist(family_legend)
    ax_a.legend(
        handles=line_handles,
        loc="lower right",
        frameon=False,
        prop=fp12,
    )
    ax_a.spines["top"].set_visible(False)
    ax_a.spines["right"].set_visible(False)

    ax_b.axhline(0.6, color="#C0392B", ls="--", lw=1.4, zorder=2)
    ax_b.axhline(0.9, color="#1E8449", ls="--", lw=1.4, zorder=2)
    for fam in FAMILY_ORDER:
        sub = [r for r in pairs if r["family"] == fam]
        ax_b.scatter(
            [float(r["gt_miou"]) for r in sub],
            [float(r["proxy"]) for r in sub],
            s=40,
            c=FAMILY_COLORS[fam],
            marker="o",
            edgecolors="white",
            linewidths=0.35,
            label=fam.capitalize(),
            zorder=4,
        )
    y_top_b = 0.9
    ax_b.plot(
        *fit_to_proxy(y_cal, pred_reg, y_top_b),
        color="0.1",
        ls="-",
        lw=1.5,
        zorder=5,
    )
    ax_b.set_xlim(-0.02, 1.02)
    ax_b.set_ylim(-0.02, 1.02)
    ax_b.set_xlabel("GT mIoU", fontproperties=fp14, labelpad=10)
    ax_b.set_ylabel(r"Proxy $\hat{y}$", fontproperties=fp14)
    ax_b.set_title("Held-out expert–degraded separation", fontproperties=fp15, pad=8)
    ax_b.text(
        0.98,
        0.97,
        f"MAE={mae_right:.3f}",
        transform=ax_b.transAxes,
        ha="right",
        va="top",
        fontproperties=fp12,
        zorder=6,
    )
    ax_b.text(
        0.12, 0.58, "Flag", ha="left", va="top", color="#C0392B", fontproperties=fp12
    )
    ax_b.text(
        0.12,
        0.75,
        "Refine [0.6, 0.9]",
        ha="left",
        va="center",
        color="#2C73D2",
        fontproperties=fp12,
    )
    ax_b.text(
        0.12, 0.92, "Accept", ha="left", va="bottom", color="#1E8449", fontproperties=fp12
    )
    ax_b.legend(
        handles=[
            Line2D([0], [0], color="0.1", ls="-", lw=1.5, label="PQ–SC regulation"),
        ],
        loc="lower right",
        frameon=False,
        prop=fp12,
    )
    ax_b.spines["top"].set_visible(False)
    ax_b.spines["right"].set_visible(False)

    for ax in (ax_a, ax_b):
        for label in ax.get_xticklabels() + ax.get_yticklabels():
            label.set_fontproperties(fp12)

    fig.tight_layout(w_pad=2.0)
    FIGS.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIGS / "qc_gates.png", dpi=300, bbox_inches="tight")
    fig.savefig(FIGS / "qc_gates.pdf", bbox_inches="tight")
    plt.close(fig)
    print(f"wrote {FIGS / 'qc_gates.png'} mae_left={mae_left:.3f} mae_right={mae_right:.3f}")
    plot_proxy_scatter(
        cal,
        y_cal,
        pred_sc,
        title="SC-only",
        mae=0.101,
        line_label="SC-only",
        outfile="lofo_sc_only.png",
    )
    plot_proxy_scatter(
        cal,
        y_cal,
        pred_int,
        title="PQ–SC interaction",
        mae=0.069,
        line_label="PQ–SC interaction",
        outfile="lofo_pq_sc_interaction.png",
    )


if __name__ == "__main__":
    main()
