#!/usr/bin/env python3
"""Figures for the current paper/ experiment archive.

Reads paper/01_anchor, 05_opus_proxy, 06_llm, and 07_ga.
Writes PNG files under paper/manuscript/figs/.
The scripts copied from Proxy4Tun plot an earlier release and are kept for reference.
"""

from __future__ import annotations

import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

PAPER = Path(__file__).resolve().parents[2]
FIGS = Path(__file__).resolve().parents[1] / "figs"
FIGS.mkdir(parents=True, exist_ok=True)

STAG = "#2C73D2"
CONT = "#44BBA4"
COMP = "#E67E22"
REG = "#1F4E79"
GA = "#7F3C8D"


def read_csv(path: Path) -> list[dict]:
    with path.open() as handle:
        return list(csv.DictReader(handle))


def f(row: dict, key: str) -> float:
    return float(row[key])


def main() -> None:
    opus = [
        row
        for row in read_csv(PAPER / "05_opus_proxy" / "table.csv")
        if row["formula_key"] == "pq_reg"
    ]
    llm = read_csv(PAPER / "06_llm" / "self" / "table.csv")
    ga = read_csv(PAPER / "07_ga" / "table.csv")
    opus.sort(key=lambda row: (row["family"], row["subset"]))

    fig, ax = plt.subplots(figsize=(4.2, 3.2))
    names = ["SC-only", "PQ–SC\ninteraction", "PQ–SC\nregulation"]
    values = [0.101, 0.069, 0.061]
    colors = ["#B0B7C3", "#7F8C9B", REG]
    bars = ax.bar(names, values, color=colors, width=0.62)
    ax.set_ylabel("LOFO clipped MAE")
    ax.set_ylim(0, 0.13)
    for bar, value in zip(bars, values):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            value + 0.004,
            f"{value:.3f}",
            ha="center",
            va="bottom",
            fontsize=9,
        )
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.tight_layout()
    fig.savefig(FIGS / "proxy_lofo_mae.png", dpi=200)
    plt.close(fig)

    means = {
        "Expert\nconfiguration": sum(f(r, "anchor_mIoU") for r in opus) / len(opus),
        "SC-only": 0.7841851851851851,
        "PQ–SC\ninteraction": 0.7738888888888888,
        "PQ–SC\nregulation": sum(f(r, "mIoU") for r in opus) / len(opus),
        "GPT-5.6": sum(f(r, "mIoU") for r in llm if r["model"] == "gpt") / 27,
        "Gemini-3.5": sum(f(r, "mIoU") for r in llm if r["model"] == "gemini") / 27,
        "GA": sum(f(r, "mIoU") for r in ga) / len(ga),
    }
    fig, ax = plt.subplots(figsize=(7.2, 3.4))
    colors = ["#8D99AE", "#B0B7C3", "#7F8C9B", REG, "#2C73D2", CONT, GA]
    bars = ax.bar(list(means), list(means.values()), color=colors, width=0.72)
    ax.axhline(means["Expert\nconfiguration"], color="#8D99AE", lw=0.8, ls="--")
    ax.set_ylabel("Mean mIoU")
    ax.set_ylim(0.72, 0.84)
    for bar, value in zip(bars, means.values()):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            value + 0.002,
            f"{value:.3f}",
            ha="center",
            va="bottom",
            fontsize=8,
        )
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.tight_layout()
    fig.savefig(FIGS / "refinement_means.png", dpi=200)
    plt.close(fig)

    fam_color = {"staggered": STAG, "continuous": CONT, "complex": COMP}
    fig, ax = plt.subplots(figsize=(8.4, 3.6))
    xs = range(len(opus))
    ax.bar(
        list(xs),
        [f(r, "delta_anchor") for r in opus],
        color=[fam_color[r["family"]] for r in opus],
        width=0.8,
    )
    ax.axhline(0, color="black", lw=0.6)
    ax.set_xticks(list(xs))
    ax.set_xticklabels([r["subset"] for r in opus], rotation=90, fontsize=8)
    ax.set_ylabel("mIoU change from the expert configuration")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.tight_layout()
    fig.savefig(FIGS / "refinement_deltas.png", dpi=200)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(4.6, 4.0))
    for row in opus:
        ax.scatter(
            f(row, "baseline_proxy"),
            f(row, "deploy_mIoU"),
            c=fam_color[row["family"]],
            s=28,
            zorder=3,
        )
    ax.axvline(0.6, color="#C0392B", ls="--", lw=0.8)
    ax.axvline(0.9, color="#1E8449", ls="--", lw=0.8)
    ax.set_xlabel("PQ–SC regulation score of the starting output")
    ax.set_ylabel("mIoU of the starting output")
    ax.set_xlim(0.45, 1.02)
    ax.set_ylim(0.5, 1.0)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.tight_layout()
    fig.savefig(FIGS / "qc_gates.png", dpi=200)
    plt.close(fig)
    print("wrote figures to", FIGS)


if __name__ == "__main__":
    main()
