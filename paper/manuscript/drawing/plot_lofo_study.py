#!/usr/bin/env python3
"""LOFO study diagram in the training-figure style.

The cloud and the four lines are training fits on all 120 runs.
The corner reports the compact model's leave-one-family-out score,
the value used to select it. The other three LOFO scores stay in the table.
Writes only paper/Proxy4Tun_release2/figs/lofo_study.pdf and .png.
"""

from __future__ import annotations

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D

REPO = Path(__file__).resolve().parents[2]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from bo.release2.plot_manuscript_figures import (  # noqa: E402
    FAMILY_COLORS,
    FAMILY_ORDER,
    _lato,
    _trend_line,
)
from bo.runtime.ridge import fit_ridge, predict  # noqa: E402
from bo.release2_unified.analyse_assume_proxy import (  # noqa: E402
    FOUR,
    PQ,
    SC,
    TEN,
    load_calibration,
    lofo,
)

OUT = REPO / "paper" / "Proxy4Tun_release2" / "figs"
SETS = (
    ("Compact P(pq+sc)", FOUR, {"color": "0.1", "ls": "-", "lw": 1.4}),
    ("P(pq)", PQ, {"color": "0.55", "ls": ":", "lw": 1.6}),
    ("P(sc)", SC, {"color": "#7F3C8D", "ls": ":", "lw": 1.6}),
    ("Full P(pq+sc)", TEN, {"color": "#2C73D2", "ls": ":", "lw": 1.6}),
)


def main() -> None:
    df = load_calibration()
    y = df["mIoU"].to_numpy(dtype=float)
    preds: dict[str, np.ndarray] = {}
    lofo_stats: dict[str, tuple[float, float]] = {}
    for name, feats, _style in SETS:
        model = fit_ridge(df, list(feats))
        preds[name] = np.clip(predict(model, df), 0.0, 1.0)
        _pooled, summary = lofo(df, list(feats))
        lofo_stats[name] = (float(summary["pooled_mae"]), float(summary["pooled_spearman"]))
        print(
            f"{name}: train fit stored; "
            f"LOFO MAE={lofo_stats[name][0]:.3f} Spearman={lofo_stats[name][1]:.3f}"
        )

    compact = "Compact P(pq+sc)"
    pred_c = preds[compact]
    mae, rho = lofo_stats[compact]

    fp12 = _lato(12)
    fp14 = _lato(14)
    fp15 = _lato(15)
    plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False})
    fig, ax = plt.subplots(figsize=(5.2, 5.2))
    grid = np.linspace(0.0, 1.0, 100)

    for fam in FAMILY_ORDER:
        mask = (df["family"] == fam).to_numpy()
        ax.scatter(
            y[mask],
            pred_c[mask],
            s=36,
            c=FAMILY_COLORS[fam],
            alpha=0.9,
            edgecolors="white",
            linewidths=0.35,
            label=fam.capitalize(),
            zorder=3,
        )

    proxy_handles: list[Line2D] = []
    for name, _feats, style_kw in SETS:
        ax.plot(grid, _trend_line(y, preds[name], grid), zorder=4, **style_kw)
        proxy_handles.append(
            Line2D([0], [0], color=style_kw["color"], ls=style_kw["ls"], lw=style_kw["lw"], label=name)
        )

    ax.set_xlim(-0.02, 1.02)
    ax.set_ylim(-0.02, 1.02)
    ax.set_xlabel("GT mIoU", fontproperties=fp14, labelpad=10)
    ax.set_ylabel(r"Proxy $\hat{y}$", fontproperties=fp14)
    ax.set_title("Proxy LOFO correlation", fontproperties=fp15, pad=8)
    for label in ax.get_xticklabels() + ax.get_yticklabels():
        label.set_fontproperties(fp12)

    ax.text(
        0.98,
        0.97,
        f"MAE={mae:.3f}\nSpearman={rho:.3f}",
        transform=ax.transAxes,
        ha="right",
        va="top",
        fontproperties=fp12,
        zorder=5,
    )
    fam_leg = ax.legend(
        loc="upper left",
        frameon=False,
        prop=fp12,
        handletextpad=0.4,
        borderaxespad=0.2,
    )
    ax.add_artist(fam_leg)
    ax.legend(
        handles=proxy_handles,
        loc="lower right",
        frameon=False,
        title="Proxy",
        prop=fp12,
        title_fontproperties=fp12,
        handletextpad=0.4,
        borderaxespad=0.2,
    )
    fig.tight_layout()
    fig.canvas.draw()
    pos = ax.get_position()
    fig.text(
        (pos.x0 + pos.x1) / 2,
        -0.008,
        "(a)",
        ha="center",
        va="top",
        fontproperties=fp12,
        transform=fig.transFigure,
    )
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / "lofo_study.pdf", bbox_inches="tight")
    fig.savefig(OUT / "lofo_study.png", dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"wrote {OUT / 'lofo_study.png'}")


def combined_panels() -> None:
    """Compact proxy and holdout side by side."""
    from PIL import Image

    left_path = OUT / "lofo_study.png"
    right_path = OUT / "holdout.png"
    if not left_path.is_file() or not right_path.is_file():
        raise FileNotFoundError("need lofo_study.png and holdout.png under figs/")
    left = Image.open(left_path).convert("RGBA")
    right = Image.open(right_path).convert("RGBA")
    gap = 90
    height = max(left.height, right.height)
    canvas = Image.new("RGB", (left.width + gap + right.width, height), "white")
    y_left = (height - left.height) // 2
    y_right = (height - right.height) // 2
    canvas.paste(left, (0, y_left), left)
    canvas.paste(right, (left.width + gap, y_right), right)
    OUT.mkdir(parents=True, exist_ok=True)
    out_png = OUT / "proxy_panels.png"
    out_pdf = OUT / "proxy_panels.pdf"
    canvas.save(out_png, dpi=(300.0, 300.0))
    canvas.save(out_pdf, "PDF", resolution=300.0)
    print(f"wrote {out_png}")


if __name__ == "__main__":
    main()
    combined_panels()
