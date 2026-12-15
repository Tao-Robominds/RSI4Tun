#!/usr/bin/env python3
"""Self-refinement mean-Δ charts: overall, gain concentration, and STSD control.

Writes the three single-panel figures and one three-panel figure under
paper/Proxy4Tun_release2/figs/.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.patches import Patch

REPO = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parents[1] / "figs"
LATO = Path("/usr/share/fonts/truetype/lato/Lato-Regular.ttf")
EXPORT_DPI = 600

# Family colors from the calibration scatter.
GPT_BLUE = "#2C73D2"
OPUS_ORANGE = "#E67E22"
GEMINI_TEAL = "#44BBA4"
RED = "#C0392B"
GA_PURPLE = "#7F3C8D"

REFERENCE_START = 0.758
GAIN_LOW_START = 0.622
GAIN_HIGH_START = 0.806

OVERALL = (
    ("GPT-5.6", 0.047, GPT_BLUE),
    ("Opus-5.5", 0.047, OPUS_ORANGE),
    ("Gemini-3.5", 0.047, GEMINI_TEAL),
    ("GA", 0.008, GA_PURPLE),
)
GAIN = (
    ("GPT-5.6", (0.102, 0.027), GPT_BLUE),
    ("Opus-5.5", (0.097, 0.029), OPUS_ORANGE),
    ("Gemini-3.5", (0.102, 0.028), GEMINI_TEAL),
)
STSD_WARM = 0.0
STSD = (
    ("6-1", 0.435, GPT_BLUE),
    ("12-1", 0.389, OPUS_ORANGE),
)


def _font(size: float, weight: str = "regular") -> FontProperties:
    if LATO.is_file():
        return FontProperties(fname=str(LATO), size=size, weight=weight)
    return FontProperties(family="sans-serif", size=size, weight=weight)


FS_TICK = 18
FS_AXIS = 18
FS_TITLE = 20
FS_BAR = 18
FS_REF = 18
BAR_WIDTH = 0.30
REF_AXES_Y = 0.06  # inside axes; leave a little room above the spine for the label
# Shared below-zero / above-zero ratio so R lines up across panels.
_ZERO_FRAC = 0.08 / 0.165
_GAIN_Y_HI = 0.165
_GAIN_Y_LO = -0.08
_STSD_Y_HI = 0.55


def _reference_start(
    ax,
    x: float,
    value: float,
    *,
    axes_y: float = REF_AXES_Y,
    digits: int = 3,
    ha: str = "center",
) -> None:
    """Inside the axes, vertically aligned across panels."""
    ax.text(
        x,
        axes_y,
        f"Reference start = {value:.{digits}f}",
        transform=ax.get_xaxis_transform(),
        ha=ha,
        va="baseline",
        fontproperties=_font(FS_REF),
        color="#333333",
        zorder=6,
        clip_on=True,
    )


def _open(ax) -> None:
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)


def _delta_text(delta: float, digits: int = 3) -> str:
    if delta > 0:
        return f"+{delta:.{digits}f}"
    return f"\u2212{abs(delta):.{digits}f}"


def _bar_value_label(
    ax,
    x: float,
    delta: float,
    *,
    digits: int = 3,
    weight: str = "regular",
    size: float | None = None,
    pad_pt: float = 3.5,
) -> None:
    """Same tip→ink pad for +/−: baseline above positives, top below negatives."""
    fs = FS_BAR if size is None else size
    if delta >= 0:
        dy, va = pad_pt, "baseline"
    else:
        dy, va = -pad_pt, "top"
    ax.annotate(
        _delta_text(delta, digits),
        xy=(x, delta),
        xytext=(0, dy),
        textcoords="offset points",
        ha="center",
        va=va,
        fontproperties=_font(fs, weight),
        color="#1A1A1A" if delta >= 0 else RED,
        zorder=5,
        annotation_clip=False,
    )


def _ytick_zero_as_R(ax, digits: int = 2) -> None:
    """Label the zero tick as R (reference) instead of 0.00."""
    ticks = ax.get_yticks()
    labels = ["R" if abs(t) < 1e-12 else f"{t:.{digits}f}" for t in ticks]
    ax.set_yticklabels(labels)


def draw_overall(
    ax, *, title: str = "Overall performance", legend: bool = True, reference: bool = True
) -> list[Patch]:
    series = OVERALL
    width = BAR_WIDTH
    xs = [i * width for i in range(len(series))]
    colors = [c for _n, _d, c in series]
    _open(ax)
    ax.bar(xs, [d for _n, d, _c in series], width=width, color=colors, zorder=2)
    ax.axhline(0.0, color="#333333", lw=0.5, zorder=1)
    left = xs[0] - width / 2 - 0.08
    right = xs[-1] + width / 2 + 0.08
    ax.set_xlim(left, right)
    # Keep bars short and leave clear room under negatives for value labels
    # plus the centered Reference-start line.
    y_hi = 0.08
    y_lo = -0.055
    ax.set_ylim(y_lo, y_hi)
    ax.set_yticks([0.0, 0.04, 0.08])
    _ytick_zero_as_R(ax, digits=2)
    for x, (name, delta, _c) in zip(xs, series):
        _bar_value_label(
            ax,
            x,
            delta,
            weight="bold" if name.startswith("Gemini") else "regular",
        )
    ax.set_xticks([])
    for label in ax.get_yticklabels():
        label.set_fontproperties(_font(FS_TICK))
    ax.set_ylabel(r"Mean $\Delta$ mIoU", fontproperties=_font(FS_AXIS))
    ax.set_title(title, fontproperties=_font(FS_TITLE), pad=10)
    if reference:
        ax.text(
            0.5,
            REF_AXES_Y,
            f"Reference start = {REFERENCE_START:.3f}",
            transform=ax.transAxes,
            ha="center",
            va="baseline",
            fontproperties=_font(FS_REF),
            color="#333333",
            zorder=6,
            clip_on=False,
        )
    handles = [Patch(facecolor=c, edgecolor="none", label=n) for n, _d, c in series]
    if legend:
        leg = ax.legend(
            handles=handles,
            loc="upper left",
            frameon=False,
            prop=_font(FS_TICK),
            handletextpad=0.35,
            borderaxespad=0.15,
        )
        for text in leg.get_texts():
            if "Gemini" in text.get_text():
                text.set_fontproperties(_font(FS_TICK, "bold"))
    return handles


def draw_gain(
    ax, *, title: str = "Gain concentration", legend: bool = True, reference: bool = True
) -> list[Patch]:
    groups = ("7 starts < 0.7", "20 starts ≥ 0.7")
    series = tuple(GAIN)
    width = BAR_WIDTH
    offsets = [-1.0, 0.0, 1.0]
    centers = (0.0, 1.15)
    handles = []
    _open(ax)
    for (name, deltas, color), offset in zip(series, offsets):
        xs = [centers[i] + offset * width for i in range(2)]
        ax.bar(xs, deltas, width=width, color=color, zorder=2)
        handles.append(Patch(facecolor=color, edgecolor="none", label=name))
        for x, delta in zip(xs, deltas):
            _bar_value_label(
                ax,
                x,
                delta,
                weight="bold" if name.startswith("Gemini") else "regular",
            )
    # Two short zero lines (one per group) so the shared R tick is not read as
    # a single continuing reference across the two start bands.
    half = 1.0 * width + width / 2 + 0.10
    seg = 1.5 * width + 0.02
    for c in centers:
        ax.plot(
            [c - seg, c + seg],
            [0.0, 0.0],
            color="#333333",
            lw=0.5,
            zorder=1,
            solid_capstyle="butt",
        )
    ax.set_xticks(list(centers))
    ax.set_xticklabels(groups, fontproperties=_font(FS_TICK))
    ax.tick_params(axis="x", pad=8)
    ax.set_ylabel(r"Mean $\Delta$ mIoU", fontproperties=_font(FS_AXIS))
    ax.set_title(title, fontproperties=_font(FS_TITLE), pad=10)
    ax.set_xlim(centers[0] - half, centers[1] + half)
    ax.set_ylim(_GAIN_Y_LO, _GAIN_Y_HI)
    ax.set_yticks([0.0, 0.05, 0.10, 0.15])
    _ytick_zero_as_R(ax, digits=2)
    if reference:
        _reference_start(ax, centers[0], GAIN_LOW_START)
        _reference_start(ax, centers[1], GAIN_HIGH_START)
    for label in ax.get_yticklabels():
        label.set_fontproperties(_font(FS_TICK))
    if legend:
        ax.legend(
            handles=handles,
            loc="upper right",
            frameon=False,
            prop=_font(FS_TICK),
            handletextpad=0.35,
            borderaxespad=0.15,
        )
    return handles


def draw_stsd(
    ax,
    *,
    title: str = "STSD control",
    legend: bool = True,
    reference: bool = True,
    label_size: float | None = None,
) -> list[Patch]:
    series = tuple((n, m - STSD_WARM, c) for n, m, c in STSD)
    width = BAR_WIDTH
    xs = [i * width for i in range(len(series))]
    colors = [c for _n, _d, c in series]
    _open(ax)
    ax.bar(xs, [d for _n, d, _c in series], width=width, color=colors, zorder=2)
    ax.axhline(0.0, color="#333333", lw=0.5, zorder=1)
    for x, (_n, delta, _c) in zip(xs, series):
        _bar_value_label(ax, x, delta, digits=4, size=label_size)
    left = xs[0] - width / 2 - 0.12
    right = xs[-1] + width / 2 + 0.04
    ax.set_xlim(left, right)
    # Same zero-line height as draw_gain: 0.065 / 0.230 of the axes.
    ax.set_ylim(-_ZERO_FRAC * _STSD_Y_HI, _STSD_Y_HI)
    ax.set_yticks([0.0, 0.10, 0.20, 0.30, 0.40, 0.50])
    _ytick_zero_as_R(ax, digits=2)
    ax.set_xticks(xs)
    ax.set_xticklabels([n for n, _d, _c in series], fontproperties=_font(FS_TICK))
    for label in ax.get_yticklabels():
        label.set_fontproperties(_font(FS_TICK))
    ax.set_ylabel(r"$\Delta$ mIoU", fontproperties=_font(FS_AXIS))
    ax.set_title(title, fontproperties=_font(FS_TITLE), pad=10)
    if reference:
        _reference_start(ax, sum(xs) / len(xs), STSD_WARM, digits=4)
    handles = [Patch(facecolor=c, edgecolor="none", label=n) for n, _d, c in series]
    if legend:
        ax.legend(
            handles=handles,
            loc="upper left",
            frameon=False,
            prop=_font(FS_TICK),
            handletextpad=0.35,
            borderaxespad=0.15,
        )
    return handles


def _save(fig, stem: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{stem}.pdf", bbox_inches="tight")
    fig.savefig(OUT / f"{stem}.png", dpi=EXPORT_DPI, bbox_inches="tight")
    plt.close(fig)
    print(f"wrote {OUT / f'{stem}.png'}")


def _compact_fig(n_bars: int) -> tuple[plt.Figure, plt.Axes]:
    """One clustered bar group: same bar width as the gain chart, not square."""
    width = BAR_WIDTH
    xs_span = n_bars * width
    px_per_unit = 751.67
    dpi = 300
    left_pad, right_pad = 0.10, 0.10
    ax_w = (xs_span + left_pad + right_pad) * px_per_unit / dpi
    ax_h = 1680 / dpi
    left_m, right_m, bottom_m, top_m = 1.55, 0.35, 0.70, 0.72
    fig_w = left_m + ax_w + right_m
    fig_h = bottom_m + ax_h + top_m
    fig = plt.figure(figsize=(fig_w, fig_h))
    ax = fig.add_axes([left_m / fig_w, bottom_m / fig_h, ax_w / fig_w, ax_h / fig_h])
    return fig, ax


def main() -> None:
    fig, ax = _compact_fig(len(OVERALL))
    draw_overall(ax)
    _save(fig, "overall_performance")


def gain_concentration() -> None:
    fig, ax = plt.subplots(figsize=(6.4, 4.8))
    draw_gain(ax)
    _save(fig, "gain_concentration")


def stsd_control() -> None:
    fig, ax = _compact_fig(3)
    draw_stsd(ax)
    for name, miou, _c in STSD:
        print(f"  {name} {miou - STSD_WARM:+.4f}")
    _save(fig, "stsd_control")


def combined_panels() -> None:
    """Three panels at the same physical size and type as proxy_panels.png.

    proxy_panels is two 5.2 in squares, 12/14/15 pt Lato, ~10.4 × 5.4 in.
    This figure used to be ~24 in wide, so even 18 pt type looked small when
    both PNGs were scaled to the same preview or text width.
    """
    global FS_TICK, FS_AXIS, FS_TITLE, FS_BAR, FS_REF
    saved = (FS_TICK, FS_AXIS, FS_TITLE, FS_BAR, FS_REF)
    FS_TICK = 12
    FS_AXIS = 14
    FS_TITLE = 15
    FS_BAR = 10.5
    FS_REF = 12
    try:
        # Same ballpark as proxy_panels (~10.4 × 5.4 in).
        fig_w, fig_h = 11.6, 5.45
        left_m, gap_ab, gap_bc, right_m = 0.80, 0.88, 0.62, 0.12
        top_m = 0.42
        pad_ticks, pad_leg, pad_abc, pad_bot = 0.30, 0.34, 0.26, 0.06
        bottom_m = pad_ticks + pad_leg + pad_abc + pad_bot
        ax_h = fig_h - top_m - bottom_m
        usable = fig_w - left_m - gap_ab - gap_bc - right_m
        # Same data-unit bar width on every panel: axis inches ∝ xlim span.
        width = BAR_WIDTH
        span_a = len(OVERALL) * width + 0.16
        span_b = 1.15 + 2 * (width + width / 2 + 0.10)
        span_c = len(STSD) * width + 0.16
        total = span_a + span_b + span_c
        ax_w_a = usable * span_a / total
        ax_w_b = usable * span_b / total
        ax_w_c = usable * span_c / total
        extra_c = 0.12
        ax_w_c += extra_c
        ax_w_b -= extra_c
        fig = plt.figure(figsize=(fig_w, fig_h))
        y0 = bottom_m / fig_h
        h = ax_h / fig_h
        x_a = left_m / fig_w
        x_b = (left_m + ax_w_a + gap_ab) / fig_w
        x_c = (left_m + ax_w_a + gap_ab + ax_w_b + gap_bc) / fig_w
        axes = [
            fig.add_axes([x_a, y0, ax_w_a / fig_w, h]),
            fig.add_axes([x_b, y0, ax_w_b / fig_w, h]),
            fig.add_axes([x_c, y0, ax_w_c / fig_w, h]),
        ]
        handles = draw_overall(axes[0], title="Overall performance", legend=False, reference=True)
        draw_gain(axes[1], title="Gain concentration", legend=False, reference=True)
        draw_stsd(axes[2], title="STSD control", legend=False, reference=False, label_size=9.5)

        fig.legend(
            handles=handles,
            loc="upper center",
            ncol=len(OVERALL),
            frameon=False,
            prop=_font(FS_TICK),
            handletextpad=0.5,
            columnspacing=1.4,
            bbox_to_anchor=(0.5, (pad_bot + pad_abc + pad_leg) / fig_h),
        )
        for ax, tag in zip(axes, ("(a)", "(b)", "(c)")):
            pos = ax.get_position()
            fig.text(
                (pos.x0 + pos.x1) / 2,
                pad_bot / fig_h,
                tag,
                ha="center",
                va="bottom",
                fontproperties=_font(FS_TICK),
            )
        OUT.mkdir(parents=True, exist_ok=True)
        fig.savefig(OUT / "self_refinement_deltas.pdf")
        fig.savefig(OUT / "self_refinement_deltas.png", dpi=EXPORT_DPI)
        plt.close(fig)
        print(f"wrote {OUT / 'self_refinement_deltas.png'}")
    finally:
        FS_TICK, FS_AXIS, FS_TITLE, FS_BAR, FS_REF = saved


if __name__ == "__main__":
    main()
    gain_concentration()
    stsd_control()
    combined_panels()
