#!/usr/bin/env python3
"""3D family figure: K-block layout (top) and full lining segmentation (bottom).

Staggered / continuous / complex references share one camera and roll.
Top row greys every non-K point; bottom row colours every lining class.

Reads only frozen data/release2/references/<id>/final.csv.
Writes paper/Proxy4Tun_refinement/figs/family_k_layouts_{k,full}.{html,png,pdf}.
"""

from __future__ import annotations

from io import BytesIO
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from matplotlib.font_manager import FontProperties
from mpl_toolkits.mplot3d import proj3d
from PIL import Image
from plotly.subplots import make_subplots

REPO = Path(__file__).resolve().parents[2]
REF = REPO / "data" / "release2" / "references"
OUT = REPO / "paper" / "Proxy4Tun_refinement" / "figs"
LATO = Path("/usr/share/fonts/truetype/lato/Lato-Regular.ttf")

K_COLOR = "#E67E22"
OTHER_COLOR = "#C5C5C5"

# Pipeline tab10 lining labels; K matches the top-row highlight; A4 is tab10-8
# so it is not grey.
SEG_COLORS = {
    1: K_COLOR,   # K — same orange as the top row
    2: "#7FBF88",  # B2 sage
    3: "#D4897C",  # A3 dusty terracotta
    4: "#9B8EC8",  # A2 dusty violet
    5: "#D4C08A",  # A1 sand
    6: "#D49BB0",  # B1 dusty rose
    7: "#6FC0C8",  # A4 slate teal
}
# Paper order for the legend under the full-segmentation row.
SEG_LEGEND = (
    (1, "K"),
    (6, "B1"),
    (2, "B2"),
    (5, "A1"),
    (4, "A2"),
    (3, "A3"),
    (7, "A4"),
)

PANELS = (
    ("2-1", "Staggered"),
    ("3-1", "Continuous"),
    ("5-1", "Complex"),
)
_LOAD_CACHE: dict[str, tuple[np.ndarray, np.ndarray]] = {}


def _font(size: float = 14.0) -> FontProperties:
    if LATO.is_file():
        return FontProperties(fname=str(LATO), size=size)
    return FontProperties(family="sans-serif", size=size)


def _save_cropped(fig, stem: Path, *, dpi: int = 300, pad_px: int = 10) -> None:
    """Trim white margins above tunnels and below the legend."""
    buf = BytesIO()
    fig.savefig(buf, format="png", dpi=dpi, facecolor="white")
    buf.seek(0)
    im = Image.open(buf).convert("RGBA")
    rgb = np.asarray(im)[:, :, :3]
    content = (rgb < 250).any(axis=2)
    rows = np.flatnonzero(content.any(axis=1))
    cols = np.flatnonzero(content.any(axis=0))
    if len(rows) == 0 or len(cols) == 0:
        im.save(stem.with_suffix(".png"))
        im.convert("RGB").save(stem.with_suffix(".pdf"), "PDF", resolution=float(dpi))
        return
    r0 = max(0, int(rows[0]) - pad_px)
    r1 = min(im.height, int(rows[-1]) + 1 + pad_px)
    c0 = max(0, int(cols[0]) - pad_px)
    c1 = min(im.width, int(cols[-1]) + 1 + pad_px)
    cropped = im.crop((c0, r0, c1, r1))
    cropped.save(stem.with_suffix(".png"))
    cropped.convert("RGB").save(stem.with_suffix(".pdf"), "PDF", resolution=float(dpi))

# Shared view for every panel (look from -Y, slight elevation).
ELEV, AZIM = 18, -75
# Slightly closer than default so cylinders read a bit larger.
PLOTLY_EYE = dict(x=0.55, y=-2.1, z=0.82)
MPL_DIST = 8.2  # Axes3D._dist; default 10, lower → zoom in

# Normalised extents so cylinders match in the figure.
TUNNEL_LEN = 10.0
RADIUS = 2.8

SAMPLE_OTHER = 80_000
SAMPLE_K = 28_000
SAMPLE_FULL = 90_000
RNG = 42
EXPORT_DPI = 600


def _canonicalize(xyz: np.ndarray, h: np.ndarray, is_k: np.ndarray) -> np.ndarray:
    """Map each cloud into (+X tunnel, +Z crown) with matched size."""
    # Tunnel axis = direction of increasing station h.
    A = np.column_stack([np.ones(len(h)), h.astype(float)])
    coef, _, _, _ = np.linalg.lstsq(A, xyz, rcond=None)
    x_dir = coef[1].astype(float)
    n = np.linalg.norm(x_dir)
    if n < 1e-9:
        raise RuntimeError("could not recover tunnel axis from h")
    x_dir /= n

    center = xyz.mean(axis=0)
    p = xyz - center
    tmp = np.array([0.0, 0.0, 1.0])
    if abs(float(np.dot(tmp, x_dir))) > 0.9:
        tmp = np.array([0.0, 1.0, 0.0])
    y_dir = np.cross(tmp, x_dir)
    y_dir /= np.linalg.norm(y_dir)
    z_dir = np.cross(x_dir, y_dir)
    z_dir /= np.linalg.norm(z_dir)
    q = p @ np.column_stack([x_dir, y_dir, z_dir])

    # Increasing h → +X.
    if np.corrcoef(h, q[:, 0])[0, 1] < 0:
        q[:, 0] *= -1.0
        q[:, 1] *= -1.0

    # Roll so the densest K angle sits on +Z (stable when K wraps the ring).
    k = q[is_k]
    if len(k):
        ang = np.arctan2(k[:, 1], k[:, 2])
        hist, edges = np.histogram(ang, bins=48, range=(-np.pi, np.pi))
        peak = 0.5 * (edges[int(np.argmax(hist))] + edges[int(np.argmax(hist)) + 1])
        theta = -peak
        ca, sa = np.cos(theta), np.sin(theta)
        y_new = q[:, 1] * ca - q[:, 2] * sa
        z_new = q[:, 1] * sa + q[:, 2] * ca
        q[:, 1] = y_new
        q[:, 2] = z_new

    # Matched length and radius for a common circular look.
    x = q[:, 0]
    q[:, 0] = (x - x.min()) / max(float(x.max() - x.min()), 1e-9) * TUNNEL_LEN
    rad = np.sqrt(q[:, 1] ** 2 + q[:, 2] ** 2)
    scale = RADIUS / max(float(np.percentile(rad, 95)), 1e-9)
    q[:, 1] *= scale
    q[:, 2] *= scale
    q[:, 0] -= TUNNEL_LEN / 2.0
    return q


def _camera_yz() -> tuple[float, float]:
    elev = np.deg2rad(ELEV)
    azim = np.deg2rad(AZIM)
    eye = np.array(
        [
            np.cos(elev) * np.cos(azim),
            np.cos(elev) * np.sin(azim),
            np.sin(elev),
        ]
    )
    ty, tz = eye[1], eye[2]
    n = np.hypot(ty, tz)
    return ty / n, tz / n


def _roll_about_x(xyz: np.ndarray, ang: float) -> np.ndarray:
    ca, sa = np.cos(ang), np.sin(ang)
    out = xyz.copy()
    y, z = out[:, 1].copy(), out[:, 2].copy()
    out[:, 1] = y * ca - z * sa
    out[:, 2] = y * sa + z * ca
    return out


def _face_k_to_camera(xyz: np.ndarray, is_k: np.ndarray, *, mode: str) -> np.ndarray:
    """Roll K onto the front face.

    mode:
      continuous — aim mean K at the camera
      staggered  — aim midpoint of the two K rows
      complex    — sweep roll to maximise K points facing the camera
    """
    k = xyz[is_k]
    if len(k) == 0:
        return xyz
    ty, tz = _camera_yz()
    cam_ang = np.arctan2(ty, tz)

    if mode == "complex":
        # Irregular K wraps the ring — sweep roll to maximise soft facing
        # mass Σ max(0, cos Δ) so the largest visible block set sits toward
        # the camera (not on the silhouette edges).
        # R_x(θ) maps atan2(y,z) → atan2(y,z) - θ.
        k_ang = np.arctan2(k[:, 1], k[:, 2])
        best_roll = 0.0
        best_score = -1.0
        for roll in np.linspace(-np.pi, np.pi, 360, endpoint=False):
            d = np.arctan2(np.sin(k_ang - roll - cam_ang), np.cos(k_ang - roll - cam_ang))
            score = float(np.sum(np.clip(np.cos(d), 0.0, None)))
            if score > best_score:
                best_score = score
                best_roll = float(roll)
        return _roll_about_x(xyz, best_roll)

    ang = np.arctan2(k[:, 1], k[:, 2])
    if mode == "staggered":
        hist, edges = np.histogram(ang, bins=48, range=(-np.pi, np.pi))
        order = np.argsort(hist)[::-1]
        a0 = 0.5 * (edges[order[0]] + edges[order[0] + 1])
        a1 = a0
        for idx in order[1:]:
            cand = 0.5 * (edges[idx] + edges[idx + 1])
            d = abs(np.arctan2(np.sin(cand - a0), np.cos(cand - a0)))
            if d > np.deg2rad(25) and hist[idx] > 0.25 * hist[order[0]]:
                a1 = cand
                break
        mid = np.arctan2(np.sin(a0) + np.sin(a1), np.cos(a0) + np.cos(a1))
        y0, z0 = np.sin(mid), np.cos(mid)
    else:
        y0, z0 = float(np.mean(k[:, 1])), float(np.mean(k[:, 2]))
    # 1) put the aim bearing on +Z, 2) map +Z onto the camera YZ bearing.
    xyz = _roll_about_x(xyz, np.arctan2(y0, z0))
    xyz = _roll_about_x(xyz, np.arctan2(-ty, tz))
    return xyz


def _load(tid: str) -> tuple[np.ndarray, np.ndarray]:
    """Canonical lining cloud (xyz, pred) with the shared face-K roll."""
    if tid in _LOAD_CACHE:
        return _LOAD_CACHE[tid]
    path = REF / tid / "final.csv"
    # Complex is sparse/irregular — denser load so more K patches read clearly.
    stride = {"2-1": 24, "3-1": 8, "5-1": 8}.get(tid, 24)
    df = pd.read_csv(
        path,
        usecols=["x", "y", "z", "h", "pred"],
        skiprows=lambda i: i > 0 and (i % stride) != 0,
    )
    xyz = df[["x", "y", "z"]].to_numpy(dtype=float)
    h = df["h"].to_numpy(dtype=float)
    pred = df["pred"].to_numpy(dtype=int)
    is_k = pred == 1
    # Prefer lining points for a cleaner cylinder (drop far background).
    lining = pred > 0
    if lining.sum() > 1000:
        xyz = xyz[lining]
        h = h[lining]
        pred = pred[lining]
        is_k = is_k[lining]
    xyz = _canonicalize(xyz, h, is_k)
    # Bring as much K as possible onto the front face toward the camera.
    mode = {"2-1": "staggered", "3-1": "continuous", "5-1": "complex"}[tid]
    xyz = _face_k_to_camera(xyz, is_k, mode=mode)
    _LOAD_CACHE[tid] = (xyz, pred)
    return xyz, pred


def _sample_k_only(xyz: np.ndarray, pred: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    is_k = pred == 1
    k_idx = np.flatnonzero(is_k)
    o_idx = np.flatnonzero(~is_k)
    rng = np.random.default_rng(RNG)
    if len(k_idx) > SAMPLE_K:
        k_idx = rng.choice(k_idx, size=SAMPLE_K, replace=False)
    if len(o_idx) > SAMPLE_OTHER:
        o_idx = rng.choice(o_idx, size=SAMPLE_OTHER, replace=False)
    return xyz[o_idx], xyz[k_idx]


def _sample_full(xyz: np.ndarray, pred: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    rng = np.random.default_rng(RNG)
    if len(xyz) > SAMPLE_FULL:
        idx = rng.choice(len(xyz), size=SAMPLE_FULL, replace=False)
        return xyz[idx], pred[idx]
    return xyz, pred


def _style_axes(ax) -> None:
    _set_limits(ax)
    ax.set_axis_off()
    ax.set_proj_type("ortho")
    ax.view_init(elev=ELEV, azim=AZIM)
    ax._dist = MPL_DIST


def _draw_k_only(ax, xyz: np.ndarray, pred: np.ndarray) -> None:
    other, k = _sample_k_only(xyz, pred)
    ax.scatter(
        other[:, 0], other[:, 1], other[:, 2],
        c=OTHER_COLOR, s=0.25, alpha=0.35, linewidths=0,
        depthshade=False, rasterized=True,
    )
    ax.scatter(
        k[:, 0], k[:, 1], k[:, 2],
        c=K_COLOR, s=1.4, alpha=0.95, linewidths=0,
        depthshade=False, rasterized=True,
    )
    _style_axes(ax)


def _draw_full(ax, xyz: np.ndarray, pred: np.ndarray) -> None:
    xyz, pred = _sample_full(xyz, pred)
    colors = np.array([SEG_COLORS.get(int(p), OTHER_COLOR) for p in pred])
    ax.scatter(
        xyz[:, 0], xyz[:, 1], xyz[:, 2],
        c=colors, s=0.55, alpha=0.88, linewidths=0,
        depthshade=False, rasterized=True,
    )
    _style_axes(ax)


def _cloud_label_xy(fig, ax) -> tuple[float, float]:
    """Figure-fraction (x, y) just under the projected cylinder."""
    xs = np.linspace(-TUNNEL_LEN / 2, TUNNEL_LEN / 2, 12)
    angs = np.linspace(0, 2 * np.pi, 16, endpoint=False)
    xx, aa = np.meshgrid(xs, angs, indexing="xy")
    yy = RADIUS * np.sin(aa)
    zz = RADIUS * np.cos(aa)
    x2, y2, _ = proj3d.proj_transform(xx.ravel(), yy.ravel(), zz.ravel(), ax.get_proj())
    disp = ax.transData.transform(np.column_stack([x2, y2]))
    fig_pts = fig.transFigure.inverted().transform(disp)
    return float(np.mean(fig_pts[:, 0])), float(np.min(fig_pts[:, 1]))


def _set_limits(ax) -> None:
    pad = 0.28
    ax.set_xlim(-TUNNEL_LEN / 2 - pad, TUNNEL_LEN / 2 + pad)
    ax.set_ylim(-RADIUS - pad, RADIUS + pad)
    ax.set_zlim(-RADIUS - pad, RADIUS + pad)
    ax.set_box_aspect((TUNNEL_LEN, 2 * RADIUS, 2 * RADIUS))


def _scene_kwargs(row: int, col: int, pad: float) -> dict:
    return dict(
        xaxis=dict(visible=False, showbackground=False, range=[-TUNNEL_LEN / 2 - pad, TUNNEL_LEN / 2 + pad]),
        yaxis=dict(visible=False, showbackground=False, range=[-RADIUS - pad, RADIUS + pad]),
        zaxis=dict(visible=False, showbackground=False, range=[-RADIUS - pad, RADIUS + pad]),
        camera=dict(eye=PLOTLY_EYE, center=dict(x=0, y=0, z=0)),
        aspectmode="manual",
        aspectratio=dict(x=TUNNEL_LEN / (2 * RADIUS), y=1, z=1),
        row=row,
        col=col,
    )


def write_html() -> None:
    pad = 0.28
    fig = make_subplots(
        rows=2,
        cols=3,
        specs=[[{"type": "scatter3d"}] * 3, [{"type": "scatter3d"}] * 3],
        horizontal_spacing=0.05,
        vertical_spacing=0.04,
    )
    annotations = []
    for col, (tid, name) in enumerate(PANELS, start=1):
        xyz, pred = _load(tid)
        other, k = _sample_k_only(xyz, pred)
        fig.add_trace(
            go.Scatter3d(
                x=other[:, 0], y=other[:, 1], z=other[:, 2],
                mode="markers",
                marker=dict(size=1.2, color=OTHER_COLOR, opacity=0.35),
                showlegend=False, hoverinfo="skip",
            ),
            row=1, col=col,
        )
        fig.add_trace(
            go.Scatter3d(
                x=k[:, 0], y=k[:, 1], z=k[:, 2],
                mode="markers",
                marker=dict(size=2.2, color=K_COLOR, opacity=0.95),
                showlegend=False, hoverinfo="skip",
            ),
            row=1, col=col,
        )
        xyz_f, pred_f = _sample_full(xyz, pred)
        colors = [SEG_COLORS.get(int(p), OTHER_COLOR) for p in pred_f]
        fig.add_trace(
            go.Scatter3d(
                x=xyz_f[:, 0], y=xyz_f[:, 1], z=xyz_f[:, 2],
                mode="markers",
                marker=dict(size=1.6, color=colors, opacity=0.88),
                showlegend=False, hoverinfo="skip",
            ),
            row=2, col=col,
        )
        fig.update_scenes(**_scene_kwargs(1, col, pad))
        fig.update_scenes(**_scene_kwargs(2, col, pad))
        annotations.append(
            dict(
                text=name,
                x=(2 * col - 1) / 6,
                y=0.08,
                xref="paper", yref="paper",
                showarrow=False,
                font=dict(family="Lato, sans-serif", size=14),
                xanchor="center", yanchor="bottom",
            )
        )
    shown = set()
    for lab, label in SEG_LEGEND:
        if lab in shown:
            continue
        shown.add(lab)
        fig.add_trace(
            go.Scatter3d(
                x=[None], y=[None], z=[None],
                mode="markers",
                marker=dict(size=10, color=SEG_COLORS[lab]),
                name=label,
                showlegend=True,
            ),
            row=2, col=1,
        )
    fig.update_layout(
        title=None,
        height=900,
        width=1380,
        margin=dict(l=0, r=0, t=0, b=50),
        annotations=annotations,
        legend=dict(
            orientation="h",
            yanchor="top",
            y=0.02,
            xanchor="center",
            x=0.5,
            font=dict(family="Lato, sans-serif", size=14),
            itemsizing="constant",
        ),
        font=dict(family="Lato, sans-serif", size=14),
    )
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "family_k_layouts.html"
    fig.write_html(path, include_plotlyjs="cdn")
    print(f"wrote {path}")


def _write_row(
    *,
    stem: str,
    mode: str,
    legend_items: tuple[tuple[int, str], ...],
) -> None:
    """One row of three family panels with names + a colour legend."""
    fig = plt.figure(figsize=(11.6, 3.6))
    gs = fig.add_gridspec(
        1, 3, wspace=0.12,
        left=0.01, right=0.99, top=1.05, bottom=0.10,
    )
    fp = _font(14)
    axes = []
    for i, (tid, _name) in enumerate(PANELS):
        xyz, pred = _load(tid)
        ax = fig.add_subplot(gs[0, i], projection="3d")
        if mode == "k":
            _draw_k_only(ax, xyz, pred)
        else:
            _draw_full(ax, xyz, pred)
        axes.append(ax)

    fig.canvas.draw()
    label_ys = []
    for ax, (_tid, name) in zip(axes, PANELS):
        x_c, y_lo = _cloud_label_xy(fig, ax)
        y_label = y_lo - 0.010
        label_ys.append(y_label)
        fig.text(x_c, y_label, name, ha="center", va="top", fontproperties=fp)

    handles = [
        plt.Line2D(
            [0], [0], marker="o", color="w",
            markerfacecolor=SEG_COLORS[lab], markersize=8, label=label,
        )
        for lab, label in legend_items
    ]
    fig.legend(
        handles=handles,
        loc="upper center",
        ncol=len(handles),
        frameon=False,
        prop=fp,
        bbox_to_anchor=(0.5, min(label_ys) - 0.045),
        handletextpad=0.4,
        columnspacing=1.2,
    )
    OUT.mkdir(parents=True, exist_ok=True)
    _save_cropped(
        fig,
        OUT / stem,
        dpi=EXPORT_DPI,
        pad_px=max(8, int(round(8 * EXPORT_DPI / 300))),
    )
    plt.close(fig)
    print(f"wrote {OUT / f'{stem}.png'}")


def write_static() -> None:
    _write_row(
        stem="family_k_layouts_k",
        mode="k",
        legend_items=((1, "K"),),
    )
    _write_row(
        stem="family_k_layouts_full",
        mode="full",
        legend_items=SEG_LEGEND,
    )


def main() -> None:
    write_html()
    write_static()


if __name__ == "__main__":
    main()
