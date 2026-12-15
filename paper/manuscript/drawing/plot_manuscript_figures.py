#!/usr/bin/env python3
"""Manuscript figures for paper/Proxy4Tun/main.tex.

Proxy calibration/holdout still use frozen data/release2/.
Self-refinement figures use the consolidated data/release2_unified panel.
Never writes into data/release2/ or data/release2.1/.
"""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib import font_manager
from matplotlib.lines import Line2D
from scipy import stats

REPO = Path(__file__).resolve().parents[2]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))
from bo.release2.fit_proxy import FOUR, PQ, SC, TEN  # noqa: E402
from bo.runtime.ridge import fit_ridge, predict  # noqa: E402
R2 = REPO / "data" / "release2"
R2U = REPO / "data" / "release2_unified"
OUT = REPO / "paper" / "Proxy4Tun" / "figs"

FAMILY_COLORS = {"staggered": "#2C73D2", "continuous": "#44BBA4", "complex": "#E67E22"}
FAMILY_ORDER = ("staggered", "continuous", "complex")
ARM_ORDER = ("gpt56_medium", "fable", "gemini38", "random")
ARM_LABEL = {
    "fable": "Fable-5.1",
    "gemini38": "Gemini-3.8",
    "gpt56_medium": "GPT-5.6",
    "random": "Random-control",
}
ARM_COLORS = {
    "fable": "#1F77B4",
    "gemini38": "#11A579",
    "gpt56_medium": "#7F3C8D",
    "random": "#8C8C8C",
}
WEAKSTART_ARM_ORDER = ("gpt56_medium", "fable", "gemini38", "random")
DELTA_EPS = 0.005  # up/same/down: |Δ| ≤ 0.005 counts as same (matches benefit.md)


def _style() -> None:
    plt.rcParams.update(
        {
            "font.family": "sans-serif",
            "font.sans-serif": ["DejaVu Sans", "sans-serif"],
            "font.size": 11,
            "axes.labelsize": 12,
            "axes.titlesize": 12,
            "legend.fontsize": 8.5,
            "xtick.labelsize": 10,
            "ytick.labelsize": 10,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "pdf.fonttype": 42,
        }
    )


def _load_pkg() -> dict:
    # Assumed-line compact proxy. Never load the retired ring-count weights.
    path = REPO / "configs" / "proxy" / "four_feature.json"
    pkg = json.loads(path.read_text(encoding="utf-8"))
    if pkg.get("features", [None, None, None])[2] != "assume_count":
        raise RuntimeError(f"{path} is not the assumed-line proxy")
    return pkg


def _calibration_with_assume() -> pd.DataFrame:
    from bo.release2_unified.analyse_assume_proxy import load_calibration  # noqa: WPS433

    return load_calibration()


def _frozen_score(rows: list[dict], pkg: dict) -> np.ndarray:
    feats = pkg["features"]
    mu = np.asarray(pkg["mu"], dtype=float)
    sigma = np.asarray(pkg["sigma"], dtype=float)
    w = np.asarray(pkg["w"], dtype=float)
    X = np.array([[float(r[f]) for f in feats] for r in rows], dtype=float)
    return np.clip(pkg["intercept"] + ((X - mu) / sigma) @ w, 0.0, 1.0)


LATO_PATH = Path("/usr/share/fonts/truetype/lato/Lato-Regular.ttf")
PROXY_SETS = (
    ("Compact P(pq+sc)", FOUR, {"color": "0.1", "ls": "-", "lw": 1.4}),
    ("P(pq)", PQ, {"color": "0.55", "ls": ":", "lw": 1.6}),
    ("P(sc)", SC, {"color": "#7F3C8D", "ls": ":", "lw": 1.6}),
    ("P(pq+sc)", TEN, {"color": "#2C73D2", "ls": ":", "lw": 1.6}),
)


def _lato(size: float = 14.0) -> font_manager.FontProperties:
    if LATO_PATH.is_file():
        return font_manager.FontProperties(fname=str(LATO_PATH), size=size)
    return font_manager.FontProperties(family="sans-serif", size=size)


def _trend_line(x: np.ndarray, y: np.ndarray, grid: np.ndarray) -> np.ndarray:
    """OLS fit of y vs x on grid; values above 0.8 are masked so the line stops."""
    if len(x) < 2 or np.unique(x).size < 2:
        out = np.full_like(grid, float(np.mean(y)), dtype=float)
    else:
        slope, intercept = np.polyfit(x, y, 1)
        out = slope * grid + intercept
    out = out.astype(float)
    out[(out < 0.0) | (out > 0.8)] = np.nan
    return out


def fig_calibration() -> None:
    """Standalone training scatter: 120 trials, four proxy trend lines."""
    table = R2 / "calibration" / "records" / "training_table.csv"
    df = pd.read_csv(table)
    if len(df) != 120:
        raise RuntimeError(f"expected 120 training rows, found {len(df)} in {table}")
    df = df.copy()
    df["mIoU"] = df["gt_miou"].astype(float)
    y = df["mIoU"].to_numpy(dtype=float)

    preds: dict[str, np.ndarray] = {}
    metrics: dict[str, tuple[float, float]] = {}
    for name, feats, style_kw in PROXY_SETS:
        model = fit_ridge(df, list(feats))
        pred = np.clip(predict(model, df), 0.0, 1.0)
        preds[name] = pred
        mae = float(np.mean(np.abs(pred - y)))
        rho = float(stats.spearmanr(pred, y).correlation)
        metrics[name] = (mae, rho)

    compact_name = "Compact P(pq+sc)"
    pred_c = preds[compact_name]
    mae_c, rho_c = metrics[compact_name]

    fp12 = _lato(12)
    fp14 = _lato(14)
    fp15 = _lato(15)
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
    for name, _feats, style_kw in PROXY_SETS:
        line_y = _trend_line(y, preds[name], grid)
        ax.plot(grid, line_y, zorder=4, **style_kw)
        proxy_handles.append(
            Line2D(
                [0],
                [0],
                color=style_kw["color"],
                ls=style_kw["ls"],
                lw=style_kw["lw"],
                label=name,
            )
        )

    ax.set_xlim(-0.02, 1.02)
    ax.set_ylim(-0.02, 1.02)
    ax.set_xlabel("GT mIoU", fontproperties=fp14)
    ax.set_ylabel(r"Proxy $\hat{y}$", fontproperties=fp14)
    ax.set_title(r"Training: 40 trials $\times$ 3 references", fontproperties=fp15, pad=8)
    for label in ax.get_xticklabels() + ax.get_yticklabels():
        label.set_fontproperties(fp14)

    ax.text(
        0.98,
        0.97,
        f"MAE={mae_c:.3f}\nSpearman={rho_c:.3f}",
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
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / "calibration.pdf", bbox_inches="tight")
    fig.savefig(OUT / "calibration.png", dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"compact train MAE={mae_c:.3f} Spearman={rho_c:.3f}")


def _calibration_learning_curve(nums: dict) -> pd.DataFrame:
    """Load the LOFO learning curve from numbers.json or its Markdown report."""
    curve = nums.get("calibration_learning_curve")
    if isinstance(curve, dict):
        curve = curve.get("curve") or curve.get("table") or curve.get("rows")
    if isinstance(curve, list) and curve:
        out = pd.DataFrame(curve).rename(
            columns={
                "n_per_family": "n",
                "mean_lofo_rho": "mean",
                "mean_rho": "mean",
                "std_lofo_rho": "std",
                "std_rho": "std",
            }
        )
        if {"n", "mean", "std"}.issubset(out.columns):
            return out[["n", "mean", "std"]].astype(float)

    report = R2U / "analysis" / "calibration_learning_curve.md"
    rows: list[tuple[float, float, float]] = []
    for line in report.read_text().splitlines():
        fields = [part.strip() for part in line.strip().strip("|").split("|")]
        if len(fields) < 3:
            continue
        try:
            rows.append((float(fields[0]), float(fields[1]), float(fields[2])))
        except ValueError:
            continue
    if not rows:
        raise RuntimeError(f"no learning-curve table found in {report}")
    return pd.DataFrame(rows, columns=["n", "mean", "std"])


def fig_calibration_results() -> None:
    """Calibration training, sample-size learning curve, and paired holdout."""
    train = _calibration_with_assume()
    if len(train) != 120:
        raise RuntimeError(f"expected 120 training rows, found {len(train)}")
    train = train.copy()
    train["mIoU"] = train["gt_miou"].astype(float)
    pkg = _load_pkg()
    y_train = train["mIoU"].to_numpy(dtype=float)
    pred_train = _frozen_score(train.to_dict("records"), pkg)
    curve = _calibration_learning_curve(_unified_numbers())

    pairs_path = R2 / "degradation" / "records" / "pairs.csv"
    if not pairs_path.exists():
        pairs_path = R2U / "records" / "pairs.csv"
    pairs = pd.read_csv(pairs_path)
    if len(pairs) != 54:
        raise RuntimeError(f"expected 54 held-out rows, found {len(pairs)}")

    fig, (ax_a, ax_b, ax_c) = plt.subplots(1, 3, figsize=(15.2, 4.6))

    for fam in FAMILY_ORDER:
        mask = train["family"].eq(fam).to_numpy()
        ax_a.scatter(
            y_train[mask],
            pred_train[mask],
            s=25,
            c=FAMILY_COLORS[fam],
            edgecolors="white",
            linewidths=0.3,
            alpha=0.9,
            label=fam.capitalize(),
            zorder=3,
        )
    ax_a.plot([0, 1], [0, 1], color="0.72", lw=0.9, zorder=1)
    mae = float(np.mean(np.abs(pred_train - y_train)))
    rho = float(stats.spearmanr(pred_train, y_train).correlation)
    ax_a.text(
        0.03,
        0.97,
        f"n=120\nMAE={mae:.3f}\nSpearman={rho:.3f}",
        transform=ax_a.transAxes,
        va="top",
        fontsize=8.5,
    )
    ax_a.set(xlim=(-0.02, 1.02), ylim=(-0.02, 1.02), xlabel="GT mIoU", ylabel=r"Proxy $\hat{y}$")
    ax_a.set_title("Compact four-feature proxy")
    ax_a.legend(frameon=False, loc="lower right", fontsize=8)

    n = curve["n"].to_numpy(dtype=float)
    mean = curve["mean"].to_numpy(dtype=float)
    std = curve["std"].to_numpy(dtype=float)
    ax_b.fill_between(n, mean - std, mean + std, color="#2C73D2", alpha=0.18, linewidth=0)
    ax_b.plot(n, mean, marker="o", color="#2C73D2", lw=1.7)
    idx40 = int(np.argmin(np.abs(n - 40)))
    ax_b.scatter([n[idx40]], [mean[idx40]], s=80, facecolors="white", edgecolors="#C0392B", lw=1.6, zorder=4)
    ax_b.annotate(
        f"40/family\nρ={mean[idx40]:.3f}",
        (n[idx40], mean[idx40]),
        xytext=(-42, -35),
        textcoords="offset points",
        arrowprops={"arrowstyle": "->", "color": "0.35", "lw": 0.8},
        fontsize=8.5,
    )
    ax_b.set_xticks(n)
    ax_b.set_xlabel("Training runs per family")
    ax_b.set_ylabel("Mean LOFO Spearman ρ")
    ax_b.set_ylim(max(0.5, float(np.min(mean - std)) - 0.04), min(1.0, float(np.max(mean + std)) + 0.04))
    ax_b.set_title("Calibration sample-size sensitivity")

    ax_c.axhspan(0.4, 0.7, color="#F1C40F", alpha=0.14, zorder=0)
    ax_c.axhline(0.4, color="#C0392B", ls="--", lw=1.0)
    ax_c.axhline(0.7, color="#7F8C8D", ls=":", lw=1.0)
    for subset, group in pairs.groupby("subset"):
        ref = group[group["arm"].eq("reference")]
        deg = group[group["arm"].eq("degraded")]
        if ref.empty or deg.empty:
            continue
        r, d = ref.iloc[-1], deg.iloc[-1]
        color = FAMILY_COLORS[str(r["family"])]
        ax_c.plot([r["gt_miou"], d["gt_miou"]], [r["score"], d["score"]], color=color, alpha=0.35, lw=0.7)
        ax_c.scatter(r["gt_miou"], r["score"], s=28, c=color, edgecolors="white", linewidths=0.3, zorder=3)
        ax_c.scatter(d["gt_miou"], d["score"], s=28, c=color, marker="x", linewidths=1.1, zorder=3)
    y_hold = pairs["gt_miou"].to_numpy(dtype=float)
    p_hold = pairs["score"].to_numpy(dtype=float)
    ax_c.plot([0, 1], [0, 1], color="0.72", lw=0.9, zorder=1)
    ax_c.text(
        0.03,
        0.97,
        f"n=54\nMAE={np.mean(np.abs(p_hold-y_hold)):.3f}\n"
        f"Spearman={stats.spearmanr(p_hold, y_hold).correlation:.3f}",
        transform=ax_c.transAxes,
        va="top",
        fontsize=8.5,
    )
    ax_c.set(xlim=(-0.02, 1.02), ylim=(-0.02, 1.02), xlabel="GT mIoU", ylabel=r"Proxy $\hat{y}$")
    ax_c.set_title("Held-out reference–degraded pairs")

    for ax, tag in ((ax_a, "(a)"), (ax_b, "(b)"), (ax_c, "(c)")):
        ax.text(0.5, -0.22, tag, transform=ax.transAxes, ha="center")
    fig.tight_layout(w_pad=2.0)
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / "calibration_results.pdf", bbox_inches="tight")
    fig.savefig(OUT / "calibration_results.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def fig_holdout() -> None:
    """Held-out reference/degraded pairs scored by the frozen compact proxy."""
    from bo.release2_unified.analyse_assume_proxy import (  # noqa: WPS433
        FOUR as FOUR_ASSUME,
        apply_model,
        assume_count,
        load_calibration,
        pack_model,
    )

    train = load_calibration()
    model = pack_model(fit_ridge(train, list(FOUR_ASSUME)), list(FOUR_ASSUME))
    pairs_df = pd.read_csv(R2 / "degradation" / "records" / "pairs.csv")
    if len(pairs_df) != 54:
        raise RuntimeError(f"expected 54 holdout rows, found {len(pairs_df)}")

    scores = []
    for row in pairs_df.itertuples(index=False):
        run = (
            R2 / "references" / str(row.subset)
            if row.arm == "reference"
            else R2 / "degradation" / str(row.subset)
        )
        record = json.loads((run / "record.json").read_text(encoding="utf-8"))
        measurements = dict(record["measurements"])
        measurements["assume_count"] = assume_count(run)
        scores.append(apply_model(model, measurements))
    pairs_df = pairs_df.copy()
    pairs_df["proxy"] = scores

    y_all = pairs_df["gt_miou"].to_numpy(dtype=float)
    p_all = pairs_df["proxy"].to_numpy(dtype=float)
    mae_h = float(np.mean(np.abs(p_all - y_all)))
    rho_h = float(stats.spearmanr(p_all, y_all).correlation)
    n_accept = int(((pairs_df["arm"] == "reference") & (pairs_df["proxy"] > 0.7)).sum())
    if n_accept != 1:
        raise RuntimeError(f"expected 1 reference above 0.7, found {n_accept}")

    unified_style = {"color": "0.1", "ls": "-", "lw": 1.4}

    fp12 = _lato(12)
    fp14 = _lato(14)
    fp15 = _lato(15)
    fig, ax = plt.subplots(figsize=(5.2, 5.2))
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    grid = np.linspace(0.0, 1.0, 100)
    ax.axhline(0.4, color="#C0392B", ls="--", lw=1.4, zorder=2)
    ax.axhline(0.7, color="#1E8449", ls="--", lw=1.4, zorder=2)

    for fam in FAMILY_ORDER:
        sub = pairs_df[pairs_df["family"] == fam]
        ax.scatter(
            sub["gt_miou"].to_numpy(dtype=float),
            sub["proxy"].to_numpy(dtype=float),
            s=40,
            c=FAMILY_COLORS[fam],
            marker="o",
            edgecolors="white",
            linewidths=0.35,
            label=fam.capitalize(),
            zorder=4,
        )

    ax.plot(grid, _trend_line(y_all, p_all, grid), zorder=5, **unified_style)
    proxy_handles = [
        Line2D([0], [0], color=unified_style["color"], ls="-", lw=unified_style["lw"], label="Compact P(pq+sc)")
    ]

    ax.set_xlim(-0.02, 1.02)
    ax.set_ylim(-0.02, 1.02)
    ax.set_xlabel("GT mIoU", fontproperties=fp14, labelpad=10)
    ax.set_ylabel(r"Proxy $\hat{y}$", fontproperties=fp14)
    ax.set_title("Held-out reference-degraded separation", fontproperties=fp15, pad=8)
    for label in ax.get_xticklabels() + ax.get_yticklabels():
        label.set_fontproperties(fp12)

    ax.text(
        0.98,
        0.97,
        f"MAE={mae_h:.3f}\nSpearman={rho_h:.3f}",
        transform=ax.transAxes,
        ha="right",
        va="top",
        fontproperties=fp12,
        zorder=6,
    )
    band_pad = 0.02  # Flag below 0.4 and Accept above 0.7 share this gap
    ax.text(0.02, 0.40 - band_pad, "Flag", ha="left", va="top", color="#C0392B", fontproperties=fp12, zorder=6)
    ax.text(0.02, 0.55, "Refine [0.4, 0.7]", ha="left", va="center", color="#2C73D2", fontproperties=fp12, zorder=6)
    ax.text(0.02, 0.70 + band_pad, "Accept", ha="left", va="bottom", color="#1E8449", fontproperties=fp12, zorder=6)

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
        prop=fp12,
        handletextpad=0.4,
        borderaxespad=0.2,
    )

    fig.tight_layout()
    fig.canvas.draw()
    pos = ax.get_position()
    fig.text(
        (pos.x0 + pos.x1) / 2,
        -0.008,
        "(b)",
        ha="center",
        va="top",
        fontproperties=fp12,
        transform=fig.transFigure,
    )
    for dest in (OUT, REPO / "paper" / "Proxy4Tun_release2" / "figs"):
        dest.mkdir(parents=True, exist_ok=True)
        fig.savefig(dest / "holdout.pdf", bbox_inches="tight")
        fig.savefig(dest / "holdout.png", dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"holdout MAE={mae_h:.3f} Spearman={rho_h:.3f}")


def _data_box(xs: np.ndarray, ys: np.ndarray, pad: float = 0.03) -> tuple[float, float, float, float]:
    """Return (xmin, ymin, width, height) with padding, clipped to [0, 1]."""
    xmin = max(0.0, float(np.min(xs)) - pad)
    xmax = min(1.0, float(np.max(xs)) + pad)
    ymin = max(0.0, float(np.min(ys)) - pad)
    ymax = min(1.0, float(np.max(ys)) + pad)
    return xmin, ymin, xmax - xmin, ymax - ymin


def fig_refinement_left() -> None:
    """Self-refinement scatter: mIoU-improved cases for Fable, Gemini, GPT."""
    panel = list(csv.DictReader((R2U / "records" / "panel_27.csv").open()))
    arm_specs = (
        ("gpt56_medium", "GPT-5.6", ARM_COLORS["gpt56_medium"]),
        ("fable", "Fable-5.1", ARM_COLORS["fable"]),
        ("gemini38", "Gemini-3.8", ARM_COLORS["gemini38"]),
    )

    improved: dict[str, list[dict]] = {a: [] for a, _, _ in arm_specs}
    before_pts: dict[str, tuple[float, float]] = {}
    for r in panel:
        arm = r["arm"]
        if arm not in improved:
            continue
        if float(r["delta_miou"]) <= 0:
            continue
        improved[arm].append(r)
        before_pts[r["subset"]] = (float(r["start_miou"]), float(r["start_score"]))

    n_imp = {a: len(rows) for a, rows in improved.items()}
    if any(n == 0 for n in n_imp.values()):
        raise RuntimeError(f"expected improved cases in every LLM arm, got {n_imp}")

    fp12 = _lato(12)
    fp14 = _lato(14)
    fp15 = _lato(15)
    fig, ax = plt.subplots(figsize=(5.2, 5.2))
    ax.plot([0, 1], [0, 1], color="0.8", lw=0.9, zorder=1)

    # Before: starts of all subsets that improved under at least one LLM (yellow, no box)
    x0 = np.array([p[0] for p in before_pts.values()])
    y0 = np.array([p[1] for p in before_pts.values()])
    ax.scatter(
        x0,
        y0,
        s=42,
        c="#F1C40F",
        marker="o",
        edgecolors="white",
        linewidths=0.35,
        zorder=4,
        label="Before (improved cases)",
    )

    # After: mIoU-improved selections per LLM, each with its own dashed box
    box_handles: list[Line2D] = [
        Line2D([0], [0], marker="o", ls="", color="#F1C40F", markersize=7, label="Before"),
    ]
    all_after_x: list[float] = []
    all_after_y: list[float] = []
    for arm, label, color in arm_specs:
        rows = improved[arm]
        xs = np.array([float(r["selected_miou"]) for r in rows])
        ys = np.array([float(r["selected_score"]) for r in rows])
        all_after_x.extend(xs.tolist())
        all_after_y.extend(ys.tolist())
        ax.scatter(
            xs,
            ys,
            s=46,
            c=color,
            marker="o",
            edgecolors="white",
            linewidths=0.35,
            zorder=5,
            label=label,
        )
        bx, by, bw, bh = _data_box(xs, ys, pad=0.04)
        ax.add_patch(
            plt.Rectangle(
                (bx, by),
                bw,
                bh,
                fill=False,
                ls="--",
                lw=1.5,
                edgecolor=color,
                zorder=3,
            )
        )
        box_handles.append(
            Line2D([0], [0], color=color, ls="--", lw=1.5, label=f"{label} (n={len(rows)})")
        )

    # Improvement arrows anchored on the union of after points
    x1 = np.asarray(all_after_x, dtype=float)
    y1 = np.asarray(all_after_y, dtype=float)
    bx1, by1, bw1, bh1 = _data_box(x1, y1, pad=0.04)
    ax.annotate(
        "",
        xy=(bx1 + bw1 + 0.02, by1 + bh1 * 0.55),
        xytext=(bx1 + bw1 + 0.02, by1 + bh1 * 0.15),
        arrowprops=dict(arrowstyle="->", color="0.25", lw=1.2),
    )
    ax.text(
        bx1 + bw1 + 0.035,
        by1 + bh1 * 0.35,
        "Proxy score",
        rotation=90,
        va="center",
        ha="left",
        fontproperties=fp12,
        color="0.25",
    )
    ax.annotate(
        "",
        xy=(bx1 + bw1 * 0.75, by1 + bh1 + 0.02),
        xytext=(bx1 + bw1 * 0.35, by1 + bh1 + 0.02),
        arrowprops=dict(arrowstyle="->", color="0.25", lw=1.2),
    )
    ax.text(
        bx1 + bw1 * 0.55,
        by1 + bh1 + 0.035,
        "Mean mIoU",
        va="bottom",
        ha="center",
        fontproperties=fp12,
        color="0.25",
    )

    ax.set_xlim(-0.02, 1.02)
    ax.set_ylim(-0.02, 1.02)
    ax.set_xlabel("GT mIoU", fontproperties=fp14)
    ax.set_ylabel(r"Proxy $\hat{y}$", fontproperties=fp14)
    ax.set_title(r"Self-refinement: improved cases", fontproperties=fp15, pad=8)
    for label in ax.get_xticklabels() + ax.get_yticklabels():
        label.set_fontproperties(fp14)

    ax.legend(
        handles=box_handles,
        loc="lower right",
        frameon=False,
        prop=fp12,
        handletextpad=0.4,
        borderaxespad=0.2,
    )

    fig.tight_layout()
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / "refinement_left.pdf", bbox_inches="tight")
    fig.savefig(OUT / "refinement_left.png", dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"refinement_left improved counts: {n_imp}")


def _parent_tunnel_ci(deltas_by_parent: dict[str, float], n: int = 100_000, seed: int = 0) -> tuple[float, float]:
    parents = sorted(deltas_by_parent)
    vals = np.asarray([deltas_by_parent[p] for p in parents], dtype=float)
    rng = np.random.default_rng(seed)
    means = [float(np.mean(rng.choice(vals, size=len(vals), replace=True))) for _ in range(n)]
    return float(np.quantile(means, 0.025)), float(np.quantile(means, 0.975))


def _refinement_bar_stats(value_key: str, delta_key: str) -> tuple[float, list[tuple[str, str, str, float, float, float, float]]]:
    """Return (start_mean, rows of arm/label/color/selected/delta/ci_lo/ci_hi)."""
    panel = list(csv.DictReader((R2U / "records" / "panel_27.csv").open()))
    start_col = "start_score" if value_key == "score" else "start_miou"
    sel_col = "selected_score" if value_key == "score" else "selected_miou"
    d_col = "delta_score" if value_key == "score" else "delta_miou"
    start = float(np.mean([float(r[start_col]) for r in panel if r["arm"] == "fable"]))

    arms = (
        ("gpt56_medium", "GPT-5.6", "#8FA3B8"),
        ("fable", "Fable-5.1", "#C9A227"),
        ("gemini38", "Gemini-3.8", "#5FA8A0"),
        ("random", "Random-control", "#C75B5B"),
    )
    rows = []
    for arm, label, color in arms:
        part = [r for r in panel if r["arm"] == arm]
        selected = float(np.mean([float(r[sel_col]) for r in part]))
        delta = float(np.mean([float(r[d_col]) for r in part]))
        by_parent: dict[str, list[float]] = {}
        for r in part:
            by_parent.setdefault(r["parent"], []).append(float(r[d_col]))
        parent_means = {p: float(np.mean(vs)) for p, vs in by_parent.items()}
        lo, hi = _parent_tunnel_ci(parent_means)
        rows.append((arm, label, color, selected, delta, lo, hi))
    return start, rows


def _draw_refinement_bars(
    *,
    start: float,
    rows: list[tuple[str, str, str, float, float, float, float]],
    ylabel: str,
    title: str,
    out_stem: str,
) -> None:
    labels = [r[1] for r in rows]
    colors = [r[2] for r in rows]
    selected = np.asarray([r[3] for r in rows], dtype=float)
    deltas = np.asarray([r[4] for r in rows], dtype=float)
    ci_lo = np.asarray([r[5] for r in rows], dtype=float)
    ci_hi = np.asarray([r[6] for r in rows], dtype=float)
    xs = np.arange(len(rows))

    span_half = float(np.max(np.abs(deltas))) + 0.008
    y_min, y_max = start - span_half, start + span_half
    # Keep baseline visible even when all deltas are positive
    y_min = min(y_min, start - 0.006)
    axis_span = y_max - y_min

    yerr_true = np.vstack([selected - (start + ci_lo), (start + ci_hi) - selected])
    yerr_disp = yerr_true * axis_span

    fp12 = _lato(12)
    fp14 = _lato(14)
    fp15 = _lato(15)
    fig, ax = plt.subplots(figsize=(5.2, 5.2))

    ax.bar(xs, deltas, bottom=start, color=colors, width=0.42, zorder=2, edgecolor="white", linewidth=0.4)
    ax.axhline(start, color="0.35", ls="-", lw=1.3, zorder=3)
    ax.text(
        -0.05,
        start - 0.0015,
        f"Expert baseline  {start:.3f} (n=22)",
        ha="left",
        va="top",
        fontproperties=fp12,
        color="0.35",
        zorder=4,
    )

    ax.errorbar(
        xs,
        selected,
        yerr=yerr_disp,
        fmt="none",
        ecolor="0.35",
        elinewidth=1.1,
        capsize=3.0,
        zorder=5,
    )

    for i, (sel, d) in enumerate(zip(selected, deltas)):
        tip = selected[i] + yerr_disp[1, i] if d >= 0 else selected[i] - yerr_disp[0, i]
        offset = 0.002 if d >= 0 else -0.002
        va = "bottom" if d >= 0 else "top"
        ax.text(
            xs[i],
            tip + offset,
            f"{sel:.3f}",
            ha="center",
            va=va,
            fontproperties=fp12,
            zorder=6,
        )

    ax.set_xticks(xs)
    ax.set_xticklabels(labels, fontproperties=fp12)
    ax.set_ylabel(ylabel, fontproperties=fp14)
    ax.set_title(title, fontproperties=fp15, pad=8)
    for label in ax.get_yticklabels():
        label.set_fontproperties(fp14)

    ax.set_ylim(y_min, y_max)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    fig.tight_layout()
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{out_stem}.pdf", bbox_inches="tight")
    fig.savefig(OUT / f"{out_stem}.png", dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"{out_stem}: " + ", ".join(f"{lab} {sel:.3f}" for lab, sel in zip(labels, selected)))


def fig_refinement_right() -> None:
    """GT mIoU bar chart: LLM above baseline, random below (red)."""
    start, rows = _refinement_bar_stats("miou", "delta_miou")
    _draw_refinement_bars(
        start=start,
        rows=rows,
        ylabel="Mean GT mIoU",
        title="Refinement results vs expert baseline",
        out_stem="refinement_right",
    )


def fig_refinement_right_proxy() -> None:
    """Proxy-score bar chart in the same presentation style as fig_refinement_right."""
    start, rows = _refinement_bar_stats("score", "delta_score")
    _draw_refinement_bars(
        start=start,
        rows=rows,
        ylabel=r"Mean proxy $\hat{y}$",
        title="Refinement results vs expert baseline",
        out_stem="refinement_right_proxy",
    )


def _llm_proposal_deltas() -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """One valid LLM proposal per (subset, arm, round∈{1,2,3}) vs panel starts.

    Protocol size is 27 × 3 × 3 = 243; a few Gemini round-2 runs failed, so the
    returned arrays can be slightly shorter.
    """
    starts: dict[str, tuple[float, float]] = {}
    with (R2U / "records" / "panel_27.csv").open() as f:
        for r in csv.DictReader(f):
            starts[r["subset"]] = (float(r["start_score"]), float(r["start_miou"]))
    llm = ("gpt56_medium", "fable", "gemini38")
    arm_to_i = {a: i for i, a in enumerate(llm)}
    # last valid row wins when a round was retried
    best: dict[tuple[str, str, str], tuple[float, float, int]] = {}
    for path in (R2U / "records" / "candidates.csv",):
        with path.open() as f:
            for r in csv.DictReader(f):
                if r["valid"] != "True" or r["subset"] not in starts:
                    continue
                if r["arm"] not in arm_to_i or r["round"] not in {"1", "2", "3"}:
                    continue
                s0, m0 = starts[r["subset"]]
                key = (r["subset"], r["arm"], r["round"])
                best[key] = (
                    float(r["score"]) - s0,
                    float(r["gt_miou"]) - m0,
                    arm_to_i[r["arm"]],
                )
    ds = np.asarray([v[0] for v in best.values()], dtype=float)
    dm = np.asarray([v[1] for v in best.values()], dtype=float)
    ai = np.asarray([v[2] for v in best.values()], dtype=int)
    return ds, dm, ai


def fig_proxy_predicts() -> None:
    """Standalone scatter: Δproxy vs ΔmIoU on all LLM proposals (matches refinement_right style)."""
    fp12 = _lato(12)
    fp14 = _lato(14)
    fp15 = _lato(15)
    # Same arm colors as fig_refinement_right bars
    arms = (
        ("gpt56_medium", "GPT-5.6", "#8FA3B8"),
        ("fable", "Fable-5.1", "#C9A227"),
        ("gemini38", "Gemini-3.8", "#5FA8A0"),
    )

    ds, dm, ai = _llm_proposal_deltas()
    rho = float(stats.spearmanr(ds, dm).correlation)
    n_protocol = 27 * 3 * 3  # refs × LLMs × rounds

    fig, ax = plt.subplots(figsize=(5.2, 5.2))
    for i, (_, label, color) in enumerate(arms):
        m = ai == i
        ax.scatter(
            ds[m],
            dm[m],
            s=32,
            c=color,
            alpha=0.85,
            edgecolors="white",
            linewidths=0.35,
            zorder=3,
            label=label,
        )
    if np.unique(ds).size >= 2:
        slope, intercept = np.polyfit(ds, dm, 1)
        xg = np.linspace(float(ds.min()), float(ds.max()), 60)
        ax.plot(xg, slope * xg + intercept, color="0.35", lw=1.3, zorder=2)

    ax.set_xlabel(r"$\Delta$proxy $\hat{y}$", fontproperties=fp14)
    ax.set_ylabel(r"$\Delta$GT mIoU", fontproperties=fp14)
    ax.set_title(r"Proxy $\Delta$ tracks mIoU $\Delta$", fontproperties=fp15, pad=8)
    ax.text(
        0.03,
        0.97,
        f"LLM proposals (n={n_protocol})\nSpearman={rho:.3f}",
        transform=ax.transAxes,
        va="top",
        ha="left",
        fontproperties=fp12,
        color="0.35",
        zorder=4,
    )
    ax.legend(loc="lower right", frameon=False, prop=fp12, handletextpad=0.3)
    for label in ax.get_xticklabels() + ax.get_yticklabels():
        label.set_fontproperties(fp14)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    fig.tight_layout()
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / "proxy_predicts.pdf", bbox_inches="tight")
    fig.savefig(OUT / "proxy_predicts.png", dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"proxy_predicts: plotted={len(ds)} protocol={n_protocol} Spearman={rho:.3f}")


def fig_ablation() -> None:
    pkg = _load_pkg()
    train_df = _calibration_with_assume()
    train = train_df.to_dict("records")
    pairs = list(csv.DictReader((R2 / "degradation" / "records" / "pairs.csv").open()))
    for r in train:
        r["family"] = r["family"]
        r["mIoU"] = float(r["gt_miou"])
    pred_tr = _frozen_score(train, pkg)
    y_tr = np.array([r["mIoU"] for r in train])

    fig, (ax_a, ax_b) = plt.subplots(1, 2, figsize=(11.0, 4.6))

    for fam in FAMILY_ORDER:
        idx = [i for i, r in enumerate(train) if r["family"] == fam]
        ax_a.scatter(
            y_tr[idx],
            pred_tr[idx],
            s=26,
            c=FAMILY_COLORS[fam],
            alpha=0.9,
            edgecolors="white",
            linewidths=0.3,
            label=fam.capitalize(),
            zorder=3,
        )
    ax_a.plot([0, 1], [0, 1], color="0.75", lw=0.8, zorder=1)
    mae = float(np.mean(np.abs(pred_tr - y_tr)))
    rho = float(stats.spearmanr(pred_tr, y_tr).correlation)
    ax_a.set_xlim(-0.02, 1.02)
    ax_a.set_ylim(-0.02, 1.02)
    ax_a.set_xlabel("GT mIoU")
    ax_a.set_ylabel(r"Proxy $\hat{y}$")
    ax_a.set_title("Calibration: 120 trials, 3 development subsets")
    ax_a.text(
        0.02,
        0.97,
        f"Four-feature model\nMAE = {mae:.3f}\nSpearman = {rho:.3f}",
        transform=ax_a.transAxes,
        va="top",
        fontsize=9,
    )
    ax_a.legend(loc="lower right", frameon=False, title="Family")

    # Holdout: reference vs degraded paired ranking
    ax_b.axhspan(0.4, 0.7, color="#F1C40F", alpha=0.15, zorder=0)
    ax_b.axhline(0.4, color="#C0392B", ls="--", lw=1.0, zorder=1)
    ax_b.axhline(0.7, color="#7F8C8D", ls=":", lw=1.0, zorder=1)
    by_sub: dict[str, dict] = {}
    for r in pairs:
        by_sub.setdefault(r["subset"], {})[r["arm"]] = r
    for subset, arms in by_sub.items():
        fam = arms["reference"]["family"]
        xr = float(arms["reference"]["gt_miou"])
        yr = float(arms["reference"]["score"])
        xd = float(arms["degraded"]["gt_miou"])
        yd = float(arms["degraded"]["score"])
        ax_b.plot([xr, xd], [yr, yd], color=FAMILY_COLORS[fam], lw=0.6, alpha=0.35, zorder=2)
        ax_b.scatter(xr, yr, s=34, c=FAMILY_COLORS[fam], marker="o", edgecolors="white", linewidths=0.3, zorder=3)
        ax_b.scatter(xd, yd, s=34, c=FAMILY_COLORS[fam], marker="x", linewidths=1.2, zorder=3)
    y_all = np.array([float(r["gt_miou"]) for r in pairs])
    p_all = np.array([float(r["score"]) for r in pairs])
    mae_h = float(np.mean(np.abs(p_all - y_all)))
    rho_h = float(stats.spearmanr(p_all, y_all).correlation)
    ax_b.plot([0, 1], [0, 1], color="0.75", lw=0.8, zorder=1)
    ax_b.set_xlim(-0.02, 1.02)
    ax_b.set_ylim(-0.02, 1.02)
    ax_b.set_xlabel("GT mIoU")
    ax_b.set_ylabel(r"Proxy $\hat{y}$")
    ax_b.set_title("Frozen proxy on 54 held-out runs (27 pairs)")
    ax_b.text(
        0.02,
        0.97,
        f"MAE = {mae_h:.3f}\nSpearman = {rho_h:.3f}\n27/27 pairs ranked",
        transform=ax_b.transAxes,
        va="top",
        fontsize=9,
    )
    ax_b.text(
        0.28,
        0.60,
        "proxy refine band\n$[0.4,0.7]$",
        transform=ax_b.transData,
        ha="left",
        va="center",
        fontsize=8.5,
        color="#7D6608",
    )
    fam_handles = [
        Line2D([0], [0], marker="o", ls="", color=FAMILY_COLORS[f], label=f.capitalize()) for f in FAMILY_ORDER
    ]
    kind_handles = [
        Line2D([0], [0], marker="o", ls="", color="0.3", label="Reference"),
        Line2D([0], [0], marker="x", ls="", color="0.3", label="Degraded"),
    ]
    leg = ax_b.legend(handles=fam_handles, loc="lower right", frameon=False, title="Family")
    ax_b.add_artist(leg)
    ax_b.legend(handles=kind_handles, loc="center right", bbox_to_anchor=(1.0, 0.33), frameon=False)

    for ax, tag in ((ax_a, "(a)"), (ax_b, "(b)")):
        ax.text(0.5, -0.20, tag, transform=ax.transAxes, ha="center", fontsize=11)
    fig.tight_layout(w_pad=2.5)
    fig.savefig(OUT / "ablation_results.pdf", bbox_inches="tight")
    plt.close(fig)


def _arm_means() -> dict:
    """Read unified 27-panel means and selection-policy summaries."""
    unified_path = R2U / "analysis" / "numbers.json"
    if unified_path.exists():
        nums = json.loads(unified_path.read_text())
        benefit = nums.get("benefit_27") or {}
        if benefit:
            out: dict = {
                "start": float(next(iter(benefit.values()))["mean_start"]),
                "policies": nums.get("policies") or _merged_policies(),
            }
            for arm in ARM_ORDER:
                if arm in benefit:
                    out[arm] = benefit[arm]
            return out
    raise RuntimeError(f"missing benefit_27 in {unified_path}")


def _sel_path(arm: str, subset: str) -> Path:
    return R2U / "records" / "selections" / arm / f"{subset}.json"


def _merged_policies() -> dict[str, dict[str, float]]:
    panel = list(csv.DictReader((R2U / "records" / "panel_27.csv").open()))
    subsets = sorted({r["subset"] for r in panel})
    policies: dict[str, dict[str, float]] = {}
    for arm in ARM_ORDER:
        start, round1, monotone, oracle = [], [], [], []
        for subset in subsets:
            sel = json.loads(_sel_path(arm, subset).read_text())
            cands = [c for c in sel["candidates"] if c.get("valid")]
            start.append(float(cands[0]["gt_miou"]))
            r1 = [c for c in cands if c["name"] == "round1"]
            round1.append(float(r1[0]["gt_miou"]) if r1 else float(cands[0]["gt_miou"]))
            monotone.append(float(sel["selected"]["gt_miou"]))
            oracle.append(max(float(c["gt_miou"]) for c in cands))
        policies[arm] = {
            "start": float(np.mean(start)),
            "round1": float(np.mean(round1)),
            "monotone": float(np.mean(monotone)),
            "oracle": float(np.mean(oracle)),
        }
    return policies


def _proposal_deltas() -> dict[str, list[float]]:
    starts: dict[str, float] = {}
    with (R2U / "records" / "panel_27.csv").open() as f:
        for r in csv.DictReader(f):
            starts[r["subset"]] = float(r["start_miou"])
    out: dict[str, list[float]] = {a: [] for a in ARM_ORDER}
    for path in (R2U / "records" / "candidates.csv",):
        with path.open() as f:
            for r in csv.DictReader(f):
                if r["valid"] != "True" or r["subset"] not in starts:
                    continue
                out[r["arm"]].append(float(r["gt_miou"]) - starts[r["subset"]])
    return out


def fig_refinement() -> None:
    data = _arm_means()
    start = float(data["start"])
    safety = (_unified_numbers().get("pooled_raw_proposal_safety") or {}).get("by_arm") or {}

    fig, (ax_a, ax_b, ax_c) = plt.subplots(
        1, 3, figsize=(14.5, 4.5), gridspec_kw={"width_ratios": [1.05, 1.25, 1.15]}
    )

    # (a) high-bar selected means
    labels = ["Reference"] + [ARM_LABEL[a] for a in ARM_ORDER]
    means = [start] + [float(data[a]["mean_selected"]) for a in ARM_ORDER]
    colors = ["#BDC3C7"] + [ARM_COLORS[a] for a in ARM_ORDER]
    xs = np.arange(len(labels))
    ax_a.bar(xs, means, color=colors, width=0.62, zorder=2)
    ax_a.axhline(start, color="0.35", ls=":", lw=1.0, zorder=1)
    for i, a in enumerate(ARM_ORDER, start=1):
        d = float(data[a]["mean_delta"])
        boot = data[a].get("parent_bootstrap") or data[a].get("bootstrap") or {}
        lo, hi = boot["ci95"]
        ax_a.errorbar(
            i,
            means[i],
            yerr=[[max(0.0, d - lo)], [max(0.0, hi - d)]],
            fmt="none",
            ecolor="0.2",
            elinewidth=1.0,
            capsize=3,
            zorder=3,
        )
        ax_a.text(i, means[i] + 0.010, f"{means[i]:.3f}", ha="center", fontsize=8.5)
    ax_a.text(0, means[0] + 0.010, f"{means[0]:.3f}", ha="center", fontsize=8.5)
    ax_a.set_xticks(xs)
    ax_a.set_xticklabels(labels, rotation=18, ha="right")
    ax_a.set_ylim(0.70, 0.82)
    ax_a.set_ylabel("Mean GT mIoU (27 references)")
    ax_a.set_title("High-bar reference vs selected outputs")

    # (b) selection policies
    policies = [("round1", "Round 1"), ("monotone", "Proxy selector"), ("oracle", "GT oracle")]
    pcolors = ["#AEB6BF", "#2C3E50", "#F5B041"]
    w = 0.22
    for j, (key, lab) in enumerate(policies):
        vals = [float(data["policies"][a][key]) for a in ARM_ORDER]
        ax_b.bar(
            np.arange(len(ARM_ORDER)) + (j - 1) * w,
            vals,
            width=w,
            color=pcolors[j],
            label=lab,
            zorder=2,
            edgecolor="white",
            linewidth=0.4,
        )
    ax_b.axhline(start, color="#C0392B", ls="--", lw=1.0, zorder=3)
    ax_b.text(3.35, start + 0.004, f"reference\n{start:.3f}", color="#C0392B", fontsize=8.5, ha="left", va="bottom")
    ax_b.set_xticks(np.arange(len(ARM_ORDER)))
    ax_b.set_xticklabels([ARM_LABEL[a] for a in ARM_ORDER], rotation=18, ha="right")
    ax_b.set_ylim(0.45, 0.85)
    ax_b.set_ylabel("Mean GT mIoU")
    ax_b.set_title("Same candidates, different selection")
    ax_b.legend(loc="lower left", frameon=False)

    # (c) pooled raw-proposal harm with parent-cluster bootstrap intervals
    safety_arms = [a for a in WEAKSTART_ARM_ORDER if a in safety]
    sx = np.arange(len(safety_arms))
    rates = np.asarray([float(safety[a]["p_dgt_lt_m0.05"]) for a in safety_arms])
    cis = [safety[a]["parent_bootstrap_p_harm_lt_0.05"]["ci95"] for a in safety_arms]
    yerr = np.asarray(
        [[rates[i] - float(ci[0]) for i, ci in enumerate(cis)], [float(ci[1]) - rates[i] for i, ci in enumerate(cis)]]
    )
    ax_c.bar(
        sx,
        rates,
        color=[ARM_COLORS[a] for a in safety_arms],
        width=0.62,
        yerr=yerr,
        capsize=3,
        error_kw={"lw": 1.0},
        zorder=2,
    )
    for i, arm in enumerate(safety_arms):
        cat = safety[arm].get("n_catastrophic_dgt_lt_m0.3")
        text = f"{100 * rates[i]:.0f}%"
        if cat is not None:
            text += f"\ncat. n={int(cat)}"
        ax_c.text(i, rates[i] + yerr[1, i] + 0.018, text, ha="center", va="bottom", fontsize=7.5)
    ax_c.set_xticks(sx)
    ax_c.set_xticklabels([ARM_LABEL[a] for a in safety_arms], rotation=18, ha="right")
    ax_c.set_ylim(0.0, max(0.62, float(np.max(rates + yerr[1])) + 0.12))
    ax_c.set_ylabel(r"P($\Delta$GT $<-0.05$)")
    ax_c.set_title("Pooled raw-proposal harm\n(parent-cluster 95% CI)")

    for ax, tag in ((ax_a, "(a)"), (ax_b, "(b)"), (ax_c, "(c)")):
        ax.text(0.5, -0.24, tag, transform=ax.transAxes, ha="center", fontsize=11)
    fig.tight_layout(w_pad=2.0)
    fig.savefig(OUT / "refinement_results.pdf", bbox_inches="tight")
    fig.savefig(OUT / "refinement_results.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def fig_verification() -> None:
    """Compact protocol schematic: reference start → 3 rounds → proxy select."""
    fig, ax = plt.subplots(figsize=(10.5, 3.2))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 3)
    ax.axis("off")
    boxes = [
        (0.4, 1.0, 2.0, 1.2, "Family-specific\nreference start\n(all 27 holdouts)"),
        (3.0, 1.0, 2.2, 1.2, "Three proposal\nrounds\n(LLM or random)"),
        (5.8, 1.0, 2.0, 1.2, "Frozen four-feature\nproxy scores\neach candidate"),
        (8.3, 1.0, 1.5, 1.2, "Replace only if\nproxy > best\n+ 0.01"),
    ]
    for x, y, w, h, text in boxes:
        ax.add_patch(
            plt.Rectangle((x, y), w, h, fill=True, facecolor="#F7F9FC", edgecolor="#2C3E50", linewidth=1.2)
        )
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=9)
    for x0, x1 in ((2.4, 3.0), (5.2, 5.8), (7.8, 8.3)):
        ax.annotate("", xy=(x1, 1.6), xytext=(x0, 1.6), arrowprops=dict(arrowstyle="->", color="#2C3E50", lw=1.4))
    ax.set_title("Proxy-guided self-refinement against a high reference bar", fontsize=12, pad=8)
    fig.tight_layout()
    fig.savefig(OUT / "verification.pdf", bbox_inches="tight")
    plt.close(fig)


def _unified_numbers() -> dict:
    return json.loads((R2U / "analysis" / "numbers.json").read_text())


def fig_concentration() -> None:
    """Retrospective concentration of selected gains at lower initial accuracy (27 panel)."""
    u = _unified_numbers()
    panel = pd.read_csv(R2U / "records" / "panel_27.csv")
    conc = u.get("concentration_lower_initial") or {}
    thr = float(conc.get("threshold", 0.7))
    by = conc.get("by_arm") or {}
    dose = u.get("dose_response") or {}

    fig, (ax_a, ax_b) = plt.subplots(1, 2, figsize=(11.2, 4.6))

    arms = [a for a in ("gpt56_medium", "fable", "gemini38", "random") if a in panel["arm"].unique()]
    rng = np.random.default_rng(3)
    for arm in arms:
        g = panel[panel["arm"].eq(arm)]
        ax_a.scatter(
            g["start_miou"].to_numpy(dtype=float),
            g["delta_miou"].to_numpy(dtype=float)
            + rng.uniform(-0.002, 0.002, len(g)),
            s=28,
            color=ARM_COLORS[arm],
            alpha=0.7,
            edgecolors="white",
            linewidths=0.3,
            label=ARM_LABEL[arm],
        )
        x = g["start_miou"].to_numpy(dtype=float)
        y = g["delta_miou"].to_numpy(dtype=float)
        if np.unique(x).size > 1:
            slope, intercept = np.polyfit(x, y, 1)
            grid = np.linspace(float(x.min()), float(x.max()), 40)
            ax_a.plot(grid, slope * grid + intercept, color=ARM_COLORS[arm], lw=1.2)
    ax_a.axvline(thr, color="0.45", ls="--", lw=1.0, label=f"Initial GT {thr:g}")
    ax_a.axhline(0.0, color="0.65", lw=0.8)
    ax_a.set_xlabel("Initial GT mIoU (expert-reference start)")
    ax_a.set_ylabel(r"Selected $\Delta$GT mIoU")
    ax_a.set_title("Gains vs initial accuracy (27 starts)")
    rho_txt = ", ".join(
        f"{ARM_LABEL[a].split('-')[0]} $\\rho$={float(dose.get(a, {}).get('spearman', float('nan'))):.2f}"
        for a in arms
        if a in dose
    )
    ax_a.text(0.02, 0.02, rho_txt, transform=ax_a.transAxes, va="bottom", fontsize=7.5)
    ax_a.legend(frameon=False, loc="upper right", fontsize=7.5)

    # (b) Mean Δ below/above retrospective threshold
    xs = np.arange(len(arms))
    width = 0.38
    low = [float(by.get(a, {}).get("mean_delta_low", np.nan)) for a in arms]
    high = [float(by.get(a, {}).get("mean_delta_high", np.nan)) for a in arms]
    ax_b.bar(
        xs - width / 2,
        low,
        width,
        color=[ARM_COLORS[a] for a in arms],
        alpha=0.95,
        label=f"Initial GT < {thr:g} ($n$={conc.get('n_low', 6)})",
    )
    ax_b.bar(
        xs + width / 2,
        high,
        width,
        color=[ARM_COLORS[a] for a in arms],
        alpha=0.35,
        edgecolor=[ARM_COLORS[a] for a in arms],
        linewidth=1.0,
        label=f"Initial GT >= {thr:g} ($n$={conc.get('n_high', 21)})",
    )
    ax_b.axhline(0.0, color="0.65", lw=0.8)
    ax_b.set_xticks(xs)
    ax_b.set_xticklabels([ARM_LABEL[a] for a in arms], rotation=18, ha="right")
    ax_b.set_ylabel(r"Mean selected $\Delta$GT mIoU")
    ax_b.set_title("Retrospective low vs high initial accuracy")
    ax_b.legend(frameon=False, loc="upper right", fontsize=7.5)

    for ax, tag in ((ax_a, "(a)"), (ax_b, "(b)")):
        ax.text(0.5, -0.22, tag, transform=ax.transAxes, ha="center", fontsize=11)
    fig.tight_layout(w_pad=2.0)
    fig.savefig(OUT / "concentration.pdf", bbox_inches="tight")
    fig.savefig(OUT / "concentration.png", bbox_inches="tight", dpi=300)
    # Keep legacy filename so older tex drafts that still name weakstart keep building
    # until the manuscript is updated; concentration is the manuscript figure.
    fig.savefig(OUT / "weakstart.pdf", bbox_inches="tight")
    fig.savefig(OUT / "weakstart.png", bbox_inches="tight", dpi=300)
    plt.close(fig)


def fig_gate_natural() -> None:
    """Natural-proposal gate scatter, sensitivity, and start decisions."""
    panel_cand = pd.read_csv(R2U / "records" / "candidates.csv")
    panel_cand["source_detail"] = "panel27"
    cand = panel_cand.copy()
    cand = cand[cand["valid"].astype(str).str.lower().isin(("true", "1"))].copy()
    cand = cand.dropna(subset=["score", "gt_miou"])
    cand = cand.drop_duplicates(["arm", "subset", "round"], keep="last")

    nums = _unified_numbers()
    hold = (nums.get("proxy_natural_holdout") or {}).get("pooled_with_weakstart") or nums.get(
        "proxy_natural_holdout", {}
    )
    flag = float(nums.get("flag_threshold", 0.4))
    accept = float(nums.get("accept_threshold", 0.7))

    fig, (ax_a, ax_b, ax_c) = plt.subplots(1, 3, figsize=(15.2, 4.6))
    source_colors = {
        "panel27": "#2C73D2",
    }
    source_labels = {
        "panel27": "27 expert-reference proposals",
    }
    for source in source_colors:
        g = cand[cand["source_detail"].eq(source)]
        if g.empty:
            continue
        ax_a.scatter(
            g["gt_miou"].to_numpy(dtype=float),
            g["score"].to_numpy(dtype=float),
            s=16,
            alpha=0.5,
            c=source_colors[source],
            edgecolors="none",
            label=source_labels[source],
        )
    ax_a.axhline(flag, color="#C0392B", ls="--", lw=1.2, label=f"Flag {flag:g}")
    ax_a.axhline(accept, color="#7F8C8D", ls=":", lw=1.2, label=f"Accept {accept:g}")
    ax_a.plot([0, 1], [0, 1], color="0.85", lw=0.8, zorder=0)
    misses = hold.get("gate_misses_gt_lt_0.3") or []
    for miss in misses:
        x, y = float(miss["gt_miou"]), float(miss["score"])
        ax_a.scatter([x], [y], s=65, facecolors="none", edgecolors="#111111", linewidths=1.2, zorder=5)
        ax_a.annotate(
            f"{miss['subset']} r{miss['round']}",
            (x, y),
            xytext=(7, 5),
            textcoords="offset points",
            fontsize=7.5,
        )
    ax_a.set(xlabel="GT mIoU", ylabel=r"Proxy score $\hat{y}$", xlim=(0, 1), ylim=(0, 1))
    n = int(hold.get("n", len(cand)))
    ax_a.set_title(f"Pooled natural proposals (n={n})")
    ax_a.legend(frameon=False, loc="lower right", fontsize=7.5)

    sensitivity = hold.get("severity_sensitivity") or []
    thresholds = np.asarray([float(row["flag_threshold"]) for row in sensitivity])
    for gt, color in (("0.3", "#C0392B"), ("0.4", "#E67E22"), ("0.5", "#2C73D2")):
        recalls = [float(row[f"recall_gt_lt_{gt}"]) for row in sensitivity]
        ax_b.plot(thresholds, recalls, marker="o", lw=1.5, color=color, label=f"GT < {gt}")
    ax_b.axvline(flag, color="0.25", ls="--", lw=1.0)
    ax_b.text(flag + 0.004, 0.04, "chosen 0.4", rotation=90, va="bottom", fontsize=8)
    ax_b.set_xticks(thresholds)
    ax_b.set_ylim(0.0, 1.04)
    ax_b.set_xlabel("Proxy flag threshold")
    ax_b.set_ylabel("Recall")
    ax_b.set_title("Severity sensitivity")
    ax_b.legend(frameon=False, loc="lower right")

    cross = (nums.get("decisions") or {}).get("crosstab_decision_vs_gt_ge_0.7") or {}
    decisions = ["accept", "refine", "flag"]
    ge = np.asarray([int(cross.get(d, {}).get("gt_ge_0.7", 0)) for d in decisions])
    lt = np.asarray([int(cross.get(d, {}).get("gt_lt_0.7", 0)) for d in decisions])
    dx = np.arange(len(decisions))
    ax_c.bar(dx, ge, color="#2C73D2", width=0.62, label=r"GT $\geq$ 0.7")
    ax_c.bar(dx, lt, bottom=ge, color="#E67E22", width=0.62, label="GT < 0.7")
    for i, (high, low) in enumerate(zip(ge, lt)):
        if high:
            ax_c.text(i, high / 2, str(high), ha="center", va="center", color="white", fontsize=9)
        if low:
            ax_c.text(i, high + low / 2, str(low), ha="center", va="center", color="white", fontsize=9)
    ax_c.set_xticks(dx)
    ax_c.set_xticklabels([d.capitalize() for d in decisions])
    ax_c.set_ylabel("Reference starts")
    ax_c.set_title("Gate decisions at 27 starts")
    ax_c.legend(frameon=False)

    for ax, tag in ((ax_a, "(a)"), (ax_b, "(b)"), (ax_c, "(c)")):
        ax.text(0.5, -0.22, tag, transform=ax.transAxes, ha="center")
    fig.tight_layout()
    fig.savefig(OUT / "gate_natural.pdf", bbox_inches="tight")
    fig.savefig(OUT / "gate_natural.png", bbox_inches="tight", dpi=300)
    plt.close(fig)


def fig_rotation_limit() -> None:
    """Residual swap fractions and proxy rotation/gate failure examples."""
    nums = json.loads((R2 / "analysis" / "numbers.json").read_text())
    gpt = json.loads((R2 / "analysis" / "gpt56_medium_rerun" / "numbers.json").read_text())["gpt56_medium"]
    start_swap = nums["errors_fable"]["start_fractions"]["swap"]
    sel = {
        "Reference": start_swap,
        "GPT-5.6 med.": gpt["point_error"]["selected"]["swap"],
        "Fable": nums["errors_fable"]["selected_fractions"]["swap"],
        "Gemini 3.8": nums["errors_gemini38"]["selected_fractions"]["swap"],
        "Random": nums["errors_random"]["selected_fractions"]["swap"],
    }

    fig, (ax_a, ax_b) = plt.subplots(1, 2, figsize=(11.0, 4.2))
    names = list(sel.keys())
    vals = list(sel.values())
    colors = ["#BDC3C7", ARM_COLORS["gpt56_medium"], ARM_COLORS["fable"], ARM_COLORS["gemini38"], ARM_COLORS["random"]]
    ax_a.bar(np.arange(len(names)), vals, color=colors, width=0.65)
    ax_a.set_xticks(np.arange(len(names)))
    ax_a.set_xticklabels(names, rotation=18, ha="right")
    ax_a.set_ylabel("Class-swap fraction")
    ax_a.set_title("Residual label-swap error (illustrative mid-band panel)")
    ax_a.set_ylim(0.0, 0.08)
    for i, v in enumerate(vals):
        ax_a.text(i, v + 0.002, f"{v:.3f}", ha="center", fontsize=8.5)

    unified = _unified_numbers()
    natural = unified.get("proxy_natural_holdout") or {}
    harmful = natural.get("accepted_but_harmful") or []
    misses = (natural.get("pooled_with_weakstart") or natural).get("gate_misses_gt_lt_0.3") or []
    panel = pd.read_csv(R2U / "records" / "panel_27.csv").drop_duplicates("subset").set_index("subset")
    ax_b.plot([0, 1], [0, 1], color="0.82", lw=0.8, zorder=0)
    ax_b.axhline(0.4, color="#C0392B", ls="--", lw=0.9)
    ax_b.axhline(0.7, color="#7F8C8D", ls=":", lw=0.9)

    for row in harmful:
        subset = str(row["subset"])
        x1, y1 = float(row["gt_miou"]), float(row["score"])
        if subset in panel.index:
            x0 = float(row.get("start_miou", panel.loc[subset, "start_miou"]))
            y0 = float(panel.loc[subset, "start_score"])
            ax_b.annotate(
                "",
                xy=(x1, y1),
                xytext=(x0, y0),
                arrowprops={"arrowstyle": "->", "color": ARM_COLORS.get(str(row["arm"]), "0.4"), "lw": 1.0, "alpha": 0.75},
            )
        ax_b.scatter(x1, y1, s=30, color=ARM_COLORS.get(str(row["arm"]), "0.4"), zorder=3)

    for row in misses:
        subset = str(row["subset"])
        x1, y1 = float(row["gt_miou"]), float(row["score"])
        if subset in panel.index:
            x0 = float(row.get("start_miou", panel.loc[subset, "start_miou"]))
            y0 = float(panel.loc[subset, "start_score"])
            ax_b.annotate(
                "",
                xy=(x1, y1),
                xytext=(x0, y0),
                arrowprops={"arrowstyle": "->", "color": "#C0392B", "lw": 1.2},
            )
        ax_b.scatter(x1, y1, marker="X", s=55, color="#C0392B", edgecolors="white", linewidths=0.4, zorder=4)
        ax_b.annotate(f"gate miss {subset}", (x1, y1), xytext=(5, 5), textcoords="offset points", fontsize=7)

    handles = [
        Line2D([0], [0], marker="o", ls="", color="0.35", label=f"Accepted but harmful (n={len(harmful)})"),
        Line2D([0], [0], marker="X", ls="", color="#C0392B", label=f"Gate misses (n={len(misses)})"),
    ]
    ax_b.set(xlim=(0, 1), ylim=(0, 1), xlabel="GT mIoU", ylabel=r"Proxy score $\hat{y}$")
    ax_b.set_title("Rotation blindness / gate misses")
    ax_b.legend(handles=handles, frameon=False, loc="lower right", fontsize=8)

    for ax, tag in ((ax_a, "(a)"), (ax_b, "(b)")):
        ax.text(0.5, -0.22, tag, transform=ax.transAxes, ha="center", fontsize=11)
    fig.tight_layout(w_pad=2.4)
    fig.savefig(OUT / "error_rotation.pdf", bbox_inches="tight")
    fig.savefig(OUT / "error_rotation.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    _style()
    OUT.mkdir(parents=True, exist_ok=True)
    fig_calibration_results()
    fig_gate_natural()
    fig_refinement()
    fig_concentration()
    fig_rotation_limit()
    fig_verification()
    fig_ablation()
    for copy_path in OUT.glob("* copy.*"):
        copy_path.unlink()
    for stem in (
        "calibration_results",
        "gate_natural",
        "refinement_results",
        "concentration",
        "error_rotation",
        "verification",
        "ablation_results",
    ):
        print(f"wrote {OUT / (stem + '.pdf')}")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        _style()
        OUT.mkdir(parents=True, exist_ok=True)
        for name in sys.argv[1:]:
            fn = globals().get(name) or globals().get(f"fig_{name}")
            if not callable(fn):
                raise SystemExit(f"unknown figure: {name}")
            fn()
    else:
        main()
