from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path

from prior_agent.runner import (
    _run_stage_scripts,
    clone_params,
    replay_pipeline,
    start_stage_from_overrides,
)
from refinement_agent.episode import (
    THROUGH_STAGE,
    evaluate_best_arm,
    should_keep_try,
)
from refinement_agent.propose import load_env_file
from refinement_agent.proxy import (
    formula_needs_sc_dist,
    load_formula,
    load_named_formula,
    load_pack,
    score_arm,
)

from stsd_agent.blueprint import (
    PIPELINE_FAMILY,
    PROXY_KEYS,
    SUBSET_ID,
    anchor_root,
    ensure_tunnel_meta,
    family_pack_dir,
    frozen_depth_dir,
    hypothesis_for_family,
    load_family_experience,
    model_root,
    scan_path,
    shared_sam_dir,
)
from stsd_agent.propose import pick_family, propose_try

FROZEN_START_STAGE = 5
FAMILY_CHOICE_NAME = "family_choice.json"
WARMSTART_ARM = "experience_warmstart"
STAGGERED_REUSE_NAME = "_staggered_on_frozen"

EXPERIENCE_WARMSTART = {
    "staggered": {
        "parameters_sam.json": {
            "dark_lining_below": -1380,
            "mirror_k_geometry": True,
            "proud_radius_m": 0.1,
            "proud_residual_mm": 6.0,
        }
    },
    "continuous": {
        "parameters_sam.json": {
            "template_scale": 1.02,
            "proud_radius_m": 0.1,
            "proud_residual_mm": 6.0,
        }
    },
    "complex": {
        "parameters_sam.json": {
            "proud_radius_m": 0.1,
            "proud_residual_mm": 6.0,
        }
    },
}


def _write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def resolve_anchor_params(root: Path, family: str) -> Path:
    return family_pack_dir(root, family)


def experience_warmstart_overrides(family: str) -> dict:
    key = (family or "").strip().lower()
    patch = EXPERIENCE_WARMSTART.get(key)
    if not patch:
        raise ValueError(f"warmstart_missing:{family}")
    return {fname: dict(values) for fname, values in patch.items()}


def staggered_reuse_dir(root: Path) -> Path | None:
    path = Path(root) / "data" / "stsd" / STAGGERED_REUSE_NAME
    if (
        path.is_dir()
        and (path / "state.pkl").is_file()
        and (path / "label_map.npy").is_file()
        and (path / "depth_map.png").is_file()
    ):
        return path
    return None


def highest_proxy_arm(history: list[dict]) -> dict:
    if not history:
        raise ValueError("highest_proxy_empty")
    return max(history, key=lambda row: float(row["proxy"]))


def highest_kept(history: list[dict]) -> dict:
    kept = [row for row in history if row.get("kept")]
    if not kept:
        raise ValueError("highest_kept_empty")
    return max(kept, key=lambda row: float(row["proxy"]))


def load_history(tune_root: Path) -> list[dict]:
    tune_root = Path(tune_root)
    anchor_path = tune_root / "anchor_result.json"
    if not anchor_path.is_file():
        return []
    rows = [json.loads(anchor_path.read_text(encoding="utf-8"))]
    others = []
    for path in tune_root.glob("*_result.json"):
        if path.name == "anchor_result.json":
            continue
        entry = json.loads(path.read_text(encoding="utf-8"))
        if not entry.get("arm"):
            entry["arm"] = path.name[: -len("_result.json")]
        others.append((path.stat().st_mtime, entry))
    others.sort(key=lambda item: item[0])
    rows.extend(entry for _, entry in others)
    return rows


def resume_parent(history: list[dict]) -> tuple[str, float, dict, list[dict], int]:
    if not history:
        raise ValueError("resume_history_empty")
    tried = [row for row in history if row.get("arm") != "anchor"]
    best = highest_kept(history)
    parent_arm = str(best["arm"])
    parent_proxy = float(best["proxy"])
    parent_features = dict(best.get("features") or {})
    no_rise = 0
    for row in reversed(tried):
        if row.get("kept") and str(row.get("arm")) == parent_arm:
            break
        no_rise += 1
    return parent_arm, parent_proxy, parent_features, tried, no_rise


def load_family_choice(tune_root: Path) -> str | None:
    path = Path(tune_root) / FAMILY_CHOICE_NAME
    if not path.is_file():
        return None
    data = json.loads(path.read_text(encoding="utf-8"))
    family = str(data.get("family") or "").strip().lower()
    return family or None


def save_family_choice(tune_root: Path, choice: dict) -> Path:
    path = Path(tune_root) / FAMILY_CHOICE_NAME
    _write_json(path, choice)
    return path


def seed_from_frozen(dest: Path, frozen: Path) -> Path:
    if dest.exists():
        shutil.rmtree(dest)
    shutil.copytree(frozen, dest)
    npy = dest / "depth_map.npy"
    if npy.exists():
        npy.unlink()
    return dest


def _strip_repaint_npy(arm_dir: Path) -> None:
    npy = Path(arm_dir) / "depth_map.npy"
    if npy.exists():
        npy.unlink()


def ensure_detection_joints(arm_dir: Path) -> Path:
    """Synthesize vertical joint segments from frozen prompt columns for sc_dist."""
    import cv2
    import pandas as pd

    arm_dir = Path(arm_dir)
    path = arm_dir / "detection_joints.json"
    if path.is_file():
        return path
    points = arm_dir / "initial_points.csv"
    if not points.is_file():
        raise FileNotFoundError(f"initial_points_missing:{points}")
    depth_png = arm_dir / "depth_map.png"
    if not depth_png.is_file():
        raise FileNotFoundError(f"depth_png_missing:{depth_png}")
    image = cv2.imread(str(depth_png), cv2.IMREAD_UNCHANGED)
    if image is None:
        raise RuntimeError(f"depth_png_unreadable:{depth_png}")
    height = int(image.shape[0])
    df = pd.read_csv(points)
    segments = []
    for x in df["X"].to_numpy(dtype=float):
        segments.append([float(x), 0.0, float(x), float(max(height - 1, 0))])
    path.write_text(json.dumps({"segments": segments}, indent=2) + "\n", encoding="utf-8")
    return path


def ensure_frozen_proxy_inputs(
    arm_dir: Path,
    frozen: Path,
    *,
    need_sc_dist: bool = False,
) -> None:
    """Materialize proxy inputs without leaving a SAM-repaint npy on disk.

    ``score_arm`` needs ``depth_map.npy`` and ``denoised.csv``. The frozen crop
    keeps float depth as ``depth_float.npy`` so stage 5 cannot repaint the PNG.
    """
    import pickle

    import pandas as pd

    arm_dir = Path(arm_dir)
    frozen = Path(frozen)
    float_src = arm_dir / "depth_float.npy"
    if not float_src.is_file():
        float_src = frozen / "depth_float.npy"
    if not float_src.is_file():
        raise FileNotFoundError(f"depth_float_missing:{frozen}")
    shutil.copy2(float_src, arm_dir / "depth_map.npy")
    denoise_path = arm_dir / "denoised.csv"
    if not denoise_path.is_file():
        state_path = arm_dir / "state.pkl"
        with open(state_path, "rb") as handle:
            state = pickle.load(handle)
        df = state["df_point_cloud"]
        pd.DataFrame({"pred": df["pred"].to_numpy()}).to_csv(
            denoise_path, index=False
        )
    only = arm_dir / "only_label.csv"
    if not only.is_file():
        raise FileNotFoundError(f"only_label_missing:{only}")
    label = arm_dir / "label_map.npy"
    if not label.is_file():
        raise FileNotFoundError(f"label_map_missing:{label}")
    if need_sc_dist:
        ensure_detection_joints(arm_dir)


def score_frozen_arm(
    arm_dir: Path,
    formula: dict,
    *,
    frozen: Path,
    depth_threshold_high: float = 0.015,
) -> dict:
    ensure_frozen_proxy_inputs(
        arm_dir,
        frozen,
        need_sc_dist=formula_needs_sc_dist(formula),
    )
    try:
        return score_arm(
            arm_dir, formula, depth_threshold_high=depth_threshold_high
        )
    finally:
        _strip_repaint_npy(arm_dir)


def resolve_proxy_formula(root: Path, proxy_key: str | None = None) -> dict:
    if proxy_key:
        key = str(proxy_key).strip().lower()
        if key not in PROXY_KEYS:
            raise ValueError(f"unknown_proxy:{proxy_key}")
        formula = load_named_formula(root, key)
        formula["selection"] = key
        return formula
    return load_formula(root)


def ensure_shared_sam(
    root: Path,
    *,
    family: str,
    force: bool = False,
) -> tuple[Path, str]:
    """Build or reuse the frozen SAM tree once per family (formula-agnostic)."""
    ensure_tunnel_meta(root, family)
    params = resolve_anchor_params(root, family)
    family_root = anchor_root(root, family)
    arm_dir = shared_sam_dir(root, family)
    family_root.mkdir(parents=True, exist_ok=True)
    if (
        not force
        and arm_dir.is_dir()
        and (arm_dir / "state.pkl").is_file()
        and (arm_dir / "label_map.npy").is_file()
    ):
        return arm_dir, "frozen_sam_cached"
    frozen = frozen_depth_dir(root)
    reuse = staggered_reuse_dir(root) if family == "staggered" else None
    if reuse is not None:
        if arm_dir.exists():
            shutil.rmtree(arm_dir)
        shutil.copytree(reuse, arm_dir)
        _strip_repaint_npy(arm_dir)
        return arm_dir, "frozen_anchor_reuse"
    seed_from_frozen(arm_dir, frozen)
    scan = scan_path(root)
    # run_stages writes under family_root / "sam" when arm name is "sam"
    _run_stage_scripts(
        root,
        family_root,
        "sam",
        params,
        scan,
        SUBSET_ID,
        FROZEN_START_STAGE,
        THROUGH_STAGE,
        family=PIPELINE_FAMILY,
    )
    _strip_repaint_npy(arm_dir)
    return arm_dir, "frozen_anchor"


def prepare_anchor(
    root: Path,
    *,
    family: str,
    formula: dict,
    force: bool = False,
) -> dict:
    params = resolve_anchor_params(root, family)
    frozen = frozen_depth_dir(root)
    arm_dir, action = ensure_shared_sam(root, family=family, force=force)
    rationale = (
        f"{action} + configs/families/{family}; "
        f"proxy={formula.get('selection') or formula.get('key') or formula.get('name')}"
    )
    pack = load_pack(params)
    depth_thr = float(
        (pack.get("parameters_enhancing.json") or {}).get(
            "depth_threshold_high", 0.015
        )
    )
    scored = score_frozen_arm(
        arm_dir, formula, frozen=frozen, depth_threshold_high=depth_thr
    )
    shared = anchor_root(root, family)
    clone_params(params, shared / "params" / "anchor", {}, family=family)
    entry = {
        "arm": "anchor",
        "subset": SUBSET_ID,
        "family": family,
        "action": action,
        "parent": None,
        "overrides": {},
        "proxy": scored["proxy"],
        "features": scored["features"],
        "kept": True,
        "rationale": rationale,
        "params_dir": str(params),
        "stage_dir": str(arm_dir),
        "frozen_depth": str(frozen),
        "proxy_key": formula.get("selection") or formula.get("key"),
    }
    return entry


def _link_or_copy_sam(shared_sam: Path, tune_root: Path, params_src: Path) -> None:
    tune_root.mkdir(parents=True, exist_ok=True)
    dest = tune_root / "anchor"
    if dest.exists() or dest.is_symlink():
        if dest.is_symlink() or dest.is_file():
            dest.unlink()
        else:
            shutil.rmtree(dest)
    shutil.copytree(shared_sam, dest)
    _strip_repaint_npy(dest)
    params_dest = tune_root / "params" / "anchor"
    if params_dest.exists():
        shutil.rmtree(params_dest)
    shutil.copytree(params_src, params_dest)


def _history_has_warmstart(history: list[dict]) -> bool:
    return any(str(row.get("arm") or "") == WARMSTART_ARM for row in history)


def apply_experience_warmstart(
    root: Path,
    *,
    family: str,
    tune_root: Path,
    formula: dict,
    history: list[dict],
    parent_arm: str,
    parent_proxy: float,
    parent_features: dict,
    tried: list[dict],
    no_rise: int,
    min_delta: float,
    k_layout: str,
) -> tuple[list[dict], list[dict], str, float, dict, int]:
    if _history_has_warmstart(history):
        return history, tried, parent_arm, parent_proxy, parent_features, no_rise
    overrides = experience_warmstart_overrides(family)
    print(
        f"experience_warmstart family={family} "
        f"overrides={json.dumps(overrides, sort_keys=True)}",
        flush=True,
    )
    try:
        entry = run_try(
            root,
            family=family,
            tune_root=tune_root,
            name=WARMSTART_ARM,
            overrides=overrides,
            parent_arm=parent_arm,
            formula=formula,
            rationale=f"experience-first SAM warmstart for {family}",
            min_delta=min_delta,
            k_layout=k_layout,
        )
        entry["action"] = "experience_warmstart"
    except Exception as run_exc:
        entry = {
            "arm": WARMSTART_ARM,
            "subset": SUBSET_ID,
            "family": family,
            "action": "experience_warmstart",
            "parent": parent_arm,
            "overrides": overrides,
            "proxy": parent_proxy,
            "parent_proxy": parent_proxy,
            "delta": 0.0,
            "min_delta": float(min_delta),
            "features": parent_features,
            "kept": False,
            "reject_reason": "pipeline_error",
            "k_layout": k_layout,
            "rationale": f"experience warmstart failed: {run_exc}",
        }
        _write_json(tune_root / f"{WARMSTART_ARM}_result.json", entry)
    history = list(history) + [entry]
    tried = list(tried) + [entry]
    if entry.get("kept"):
        parent_arm = str(entry["arm"])
        parent_proxy = float(entry["proxy"])
        parent_features = dict(entry["features"])
        no_rise = 0
        print(
            f"rise arm={parent_arm} proxy={parent_proxy:.6f} "
            f"delta={float(entry.get('delta', 0.0)):.6f} no_rise=0 "
            f"(experience_warmstart)",
            flush=True,
        )
    else:
        no_rise += 1
        reason = entry.get("reject_reason") or "no_proxy_rise"
        print(
            f"no_rise={no_rise} arm={entry['arm']} "
            f"proxy={float(entry['proxy']):.6f} parent={parent_proxy:.6f} "
            f"reason={reason} (experience_warmstart)",
            flush=True,
        )
    return history, tried, parent_arm, parent_proxy, parent_features, no_rise


def _link_or_copy_anchor(shared: Path, tune_root: Path) -> None:
    tune_root.mkdir(parents=True, exist_ok=True)
    for name in ("anchor", "params"):
        src = shared / name
        dest = tune_root / name
        if dest.exists() or dest.is_symlink():
            if dest.is_symlink() or dest.is_file():
                dest.unlink()
            else:
                shutil.rmtree(dest)
        if src.is_dir():
            shutil.copytree(src, dest)
    src_result = shared / "anchor_result.json"
    if src_result.is_file():
        shutil.copy2(src_result, tune_root / "anchor_result.json")


def run_try(
    root: Path,
    *,
    family: str,
    tune_root: Path,
    name: str,
    overrides: dict,
    parent_arm: str,
    formula: dict,
    rationale: str = "",
    min_delta: float = 0.0,
    k_layout: str,
) -> dict:
    ensure_tunnel_meta(root, family)
    computed = start_stage_from_overrides(overrides, family=family)
    start_stage = max(int(computed), FROZEN_START_STAGE)
    parent_params = tune_root / "params" / parent_arm
    family_dir = resolve_anchor_params(root, family)
    base = parent_params if parent_params.is_dir() else family_dir
    params_dir = clone_params(
        base, tune_root / "params" / name, overrides, family=family
    )
    scan = scan_path(root)
    parent_dir = tune_root / parent_arm
    if not parent_dir.is_dir() or not (parent_dir / "state.pkl").is_file():
        raise FileNotFoundError(f"parent_frozen_missing:{parent_dir}")
    run_dir = replay_pipeline(
        root,
        tune_root,
        name,
        parent_arm,
        params_dir,
        scan,
        SUBSET_ID,
        start_stage,
        family=PIPELINE_FAMILY,
        through_stage=THROUGH_STAGE,
    )
    pack = load_pack(params_dir)
    depth_thr = float(
        (pack.get("parameters_enhancing.json") or {}).get(
            "depth_threshold_high", 0.015
        )
    )
    scored = score_frozen_arm(
        run_dir,
        formula,
        frozen=frozen_depth_dir(root),
        depth_threshold_high=depth_thr,
    )
    parent_entry = json.loads(
        (tune_root / f"{parent_arm}_result.json").read_text(encoding="utf-8")
    )
    parent_proxy = float(parent_entry["proxy"])
    parent_features = dict(parent_entry.get("features") or {})
    kept, reject_reason = should_keep_try(
        scored["proxy"],
        parent_proxy,
        min_delta=min_delta,
        k_layout=k_layout,
        parent_features=parent_features,
        overrides=overrides,
    )
    entry = {
        "arm": name,
        "subset": SUBSET_ID,
        "family": family,
        "action": "replay",
        "parent": parent_arm,
        "overrides": overrides,
        "proxy": scored["proxy"],
        "parent_proxy": parent_proxy,
        "delta": float(scored["proxy"]) - parent_proxy,
        "min_delta": float(min_delta),
        "features": scored["features"],
        "kept": kept,
        "reject_reason": reject_reason,
        "k_layout": k_layout,
        "rationale": rationale,
        "start_stage": start_stage,
    }
    _write_json(tune_root / f"{name}_result.json", entry)
    return entry


def write_ledger(
    tune_root: Path,
    *,
    family: str,
    model: str,
    history: list[dict],
    max_no_rise: int,
    min_delta: float,
    final_no_rise: int | None = None,
    best_miou: float | None = None,
    proxy_key: str | None = None,
) -> Path:
    anchor = history[0]
    best = highest_kept(history)
    n_tries = max(0, len(history) - 1)
    lines = [
        f"# STSD refinement {SUBSET_ID}",
        "",
        f"Family: {family}",
        f"Model: {model}",
        f"Proxy: {proxy_key or 'pq_reg'}",
        f"Keep rule: child_proxy > parent_proxy + {float(min_delta):.6f}",
        f"Stop: {final_no_rise or 0} consecutive proxy no-rises "
        f"(limit {max_no_rise}). Tries so far: {n_tries}.",
        f"Tries so far: {n_tries}",
        "",
        "## Parent chain",
        "",
        "| Arm | Parent | Proxy | Kept |",
        "| --- | --- | ---: | --- |",
    ]
    for row in history:
        lines.append(
            f"| `{row['arm']}` | `{row.get('parent')}` | {float(row['proxy']):.6f} | "
            f"{'yes' if row.get('kept') else 'no'} |"
        )
    best_lines = [
        "",
        "## Best",
        "",
        f"- arm: `{best['arm']}`",
        f"- proxy: {float(best['proxy']):.6f}",
        f"- anchor proxy: {float(anchor['proxy']):.6f}",
    ]
    if best_miou is not None:
        best_lines.append(f"- mIoU (stage 6 post-stop): {float(best_miou):.6f}")
    best_lines.extend(
        [
            "",
            "Selection uses the regulated proxy only. This ledger does not update "
            "`dikw/wisdom/best.md`.",
            "",
        ]
    )
    lines.extend(best_lines)
    path = tune_root / "stsd.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path


def _stage6_for_model(
    root: Path,
    *,
    family: str,
    tune_root: Path,
    best_arm: str,
) -> dict:
    tune_root = Path(tune_root)
    arm_dir = tune_root / best_arm
    if best_arm == "anchor" and not (arm_dir / "state.pkl").is_file():
        shared = shared_sam_dir(root, family)
        if shared.is_dir():
            if arm_dir.exists():
                shutil.rmtree(arm_dir)
            shutil.copytree(shared, arm_dir)
            _strip_repaint_npy(arm_dir)
    return evaluate_best_arm(
        root,
        subset_id=SUBSET_ID,
        family=PIPELINE_FAMILY,
        tune_root=tune_root,
        best_arm=best_arm,
    )


def run_stsd_episode(
    root: Path,
    *,
    model: str = "opus",
    max_no_rise: int = 5,
    min_delta: float = 0.001,
    eval_best: bool = True,
    family: str | None = None,
    proxy_key: str | None = None,
    propose_fn=propose_try,
    pick_fn=pick_family,
) -> dict:
    root = Path(root).resolve()
    if max_no_rise < 1:
        raise ValueError("max_no_rise_nonpositive")
    load_env_file(root)
    formula = resolve_proxy_formula(root, proxy_key)
    proxy_sel = str(
        formula.get("selection") or formula.get("key") or proxy_key or "pq_reg"
    )
    tune_root = model_root(root, model, proxy_sel)
    tune_root.mkdir(parents=True, exist_ok=True)

    chosen = load_family_choice(tune_root)
    if family:
        family = str(family).strip().lower()
        save_family_choice(
            tune_root,
            {"family": family, "rationale": "cli_override", "model": model},
        )
    elif chosen:
        family = chosen
    else:
        pick = pick_fn(root, model=model)
        family = str(pick["family"]).strip().lower()
        save_family_choice(
            tune_root,
            {
                "family": family,
                "rationale": pick.get("rationale") or "",
                "model": model,
            },
        )

    hypo = hypothesis_for_family(family)
    k_layout = str(hypo["k_layout"])
    print(
        f"=== stsd family={family} model={model} proxy={proxy_sel} "
        f"k_layout={k_layout} max_no_rise={max_no_rise} "
        f"frozen={frozen_depth_dir(root)} ===",
        flush=True,
    )

    existing = load_history(tune_root)
    if existing:
        history = existing
        parent_arm, parent_proxy, parent_features, tried, no_rise = resume_parent(
            history
        )
        if no_rise >= max_no_rise:
            print(
                f"already_finished family={family} proxy={proxy_sel} "
                f"no_rise={no_rise} limit={max_no_rise}",
                flush=True,
            )
            best = highest_kept(history)
            ledger = tune_root / "stsd.md"
            return {
                "subset": SUBSET_ID,
                "family": family,
                "model": model,
                "proxy_key": proxy_sel,
                "tune_root": str(tune_root),
                "ledger": str(ledger if ledger.is_file() else ""),
                "anchor_proxy": float(history[0]["proxy"]),
                "best_arm": best["arm"],
                "best_proxy": float(best["proxy"]),
                "best_miou": None,
                "min_delta": float(min_delta),
                "max_no_rise": int(max_no_rise),
                "no_rise": int(no_rise),
                "n_evals": max(0, len(history) - 1),
                "history": history,
                "already_finished": True,
            }
        print(
            f"resume family={family} proxy={proxy_sel} parent={parent_arm} "
            f"proxy_score={parent_proxy:.6f} no_rise={no_rise} tried={len(tried)}",
            flush=True,
        )
    else:
        entry = prepare_anchor(root, family=family, formula=formula)
        params_src = anchor_root(root, family) / "params" / "anchor"
        _link_or_copy_sam(shared_sam_dir(root, family), tune_root, params_src)
        _write_json(tune_root / "anchor_result.json", entry)
        history = [entry]
        parent_arm = "anchor"
        parent_proxy = float(entry["proxy"])
        parent_features = dict(entry["features"])
        tried = []
        no_rise = 0
        print(
            f"anchor family={family} proxy={proxy_sel} "
            f"score={parent_proxy:.6f} "
            f"pack={resolve_anchor_params(root, family)}",
            flush=True,
        )

    if no_rise < int(max_no_rise):
        (
            history,
            tried,
            parent_arm,
            parent_proxy,
            parent_features,
            no_rise,
        ) = apply_experience_warmstart(
            root,
            family=family,
            tune_root=tune_root,
            formula=formula,
            history=history,
            parent_arm=parent_arm,
            parent_proxy=parent_proxy,
            parent_features=parent_features,
            tried=tried,
            no_rise=no_rise,
            min_delta=min_delta,
            k_layout=k_layout,
        )

    experience_text = load_family_experience(root, family)
    while no_rise < int(max_no_rise):
        parent_params = load_pack(tune_root / "params" / parent_arm)
        try:
            proposal = propose_fn(
                root,
                family=family,
                model=model,
                parent_params=parent_params,
                parent_proxy=parent_proxy,
                parent_features=parent_features,
                tried=tried,
                experience_text=experience_text,
                k_layout=k_layout,
            )
        except Exception as first_exc:
            try:
                proposal = propose_fn(
                    root,
                    family=family,
                    model=model,
                    parent_params=parent_params,
                    parent_proxy=parent_proxy,
                    parent_features=parent_features,
                    tried=tried
                    + [
                        {
                            "arm": f"invalid_proposal_{len(tried) + 1}",
                            "proxy": None,
                            "kept": False,
                            "overrides": {},
                            "error": str(first_exc),
                        }
                    ],
                    experience_text=experience_text,
                    k_layout=k_layout,
                )
            except Exception as second_exc:
                failed = {
                    "arm": f"proposal_failed_{len(tried) + 1}",
                    "subset": SUBSET_ID,
                    "family": family,
                    "action": "propose",
                    "parent": parent_arm,
                    "overrides": {},
                    "proxy": parent_proxy,
                    "parent_proxy": parent_proxy,
                    "delta": 0.0,
                    "min_delta": float(min_delta),
                    "features": parent_features,
                    "kept": False,
                    "reject_reason": "proposal_failed",
                    "rationale": f"proposal failed twice: {second_exc}",
                }
                _write_json(tune_root / f"{failed['arm']}_result.json", failed)
                history.append(failed)
                tried.append(failed)
                no_rise += 1
                print(
                    f"no_rise={no_rise} arm={failed['arm']} reason=proposal_failed",
                    flush=True,
                )
                continue
        name = str(proposal["name"]).strip()
        if (tune_root / f"{name}_result.json").is_file():
            name = f"{name}_{len(tried) + 1}"
        try:
            entry = run_try(
                root,
                family=family,
                tune_root=tune_root,
                name=name,
                overrides=proposal["overrides"],
                parent_arm=parent_arm,
                formula=formula,
                rationale=str(proposal.get("rationale") or ""),
                min_delta=min_delta,
                k_layout=k_layout,
            )
        except Exception as run_exc:
            entry = {
                "arm": name,
                "subset": SUBSET_ID,
                "family": family,
                "action": "run_failed",
                "parent": parent_arm,
                "overrides": proposal.get("overrides") or {},
                "proxy": parent_proxy,
                "parent_proxy": parent_proxy,
                "delta": 0.0,
                "min_delta": float(min_delta),
                "features": parent_features,
                "kept": False,
                "reject_reason": "pipeline_error",
                "k_layout": k_layout,
                "rationale": (
                    f"{proposal.get('rationale') or ''}; "
                    f"pipeline error: {run_exc}"
                ).strip("; "),
            }
            _write_json(tune_root / f"{name}_result.json", entry)
        history.append(entry)
        tried.append(entry)
        if entry["kept"]:
            parent_arm = entry["arm"]
            parent_proxy = float(entry["proxy"])
            parent_features = dict(entry["features"])
            no_rise = 0
            print(
                f"rise arm={parent_arm} proxy={parent_proxy:.6f} "
                f"delta={float(entry.get('delta', 0.0)):.6f} no_rise=0",
                flush=True,
            )
        else:
            no_rise += 1
            reason = entry.get("reject_reason") or "no_proxy_rise"
            print(
                f"no_rise={no_rise} arm={entry['arm']} "
                f"proxy={float(entry['proxy']):.6f} parent={parent_proxy:.6f} "
                f"reason={reason}",
                flush=True,
            )

    best = highest_kept(history)
    best_miou = None
    if eval_best:
        print(
            f"=== stage-6 eval arm={best['arm']} "
            f"proxy={float(best['proxy']):.6f} ===",
            flush=True,
        )
        scored = _stage6_for_model(
            root,
            family=family,
            tune_root=tune_root,
            best_arm=str(best["arm"]),
        )
        best_miou = float(scored["mIoU"])
        print(
            f"stage6 arm={best['arm']} proxy={float(best['proxy']):.6f} "
            f"mIoU={best_miou:.6f}",
            flush=True,
        )
    ledger = write_ledger(
        tune_root,
        family=family,
        model=model,
        history=history,
        max_no_rise=max_no_rise,
        min_delta=min_delta,
        final_no_rise=no_rise,
        best_miou=best_miou,
        proxy_key=proxy_sel,
    )
    return {
        "subset": SUBSET_ID,
        "family": family,
        "model": model,
        "proxy_key": proxy_sel,
        "tune_root": str(tune_root),
        "ledger": str(ledger),
        "anchor_proxy": float(history[0]["proxy"]),
        "best_arm": best["arm"],
        "best_proxy": float(best["proxy"]),
        "best_miou": best_miou,
        "min_delta": float(min_delta),
        "max_no_rise": int(max_no_rise),
        "no_rise": int(no_rise),
        "n_evals": max(0, len(history) - 1),
        "history": history,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="STSD frozen-depth family refinement")
    parser.add_argument("--root", type=Path, default=None)
    parser.add_argument(
        "--model",
        default="opus",
        choices=("opus", "gpt", "gemini"),
    )
    parser.add_argument("--max-no-rise", type=int, default=5)
    parser.add_argument("--min-delta", type=float, default=0.001)
    parser.add_argument(
        "--family",
        default=None,
        choices=("staggered", "continuous", "complex"),
        help="Skip LLM family pick and use this family pack",
    )
    parser.add_argument(
        "--proxy",
        default=None,
        choices=PROXY_KEYS,
        help="Proxy formula key: sc3, pq_interaction, or pq_reg",
    )
    parser.add_argument(
        "--no-eval-best",
        action="store_true",
        help="Skip post-stop stage-6 mIoU on the highest-proxy arm",
    )
    args = parser.parse_args(argv)
    root = args.root or Path(__file__).resolve().parents[2]
    summary = run_stsd_episode(
        root,
        model=args.model,
        max_no_rise=args.max_no_rise,
        min_delta=args.min_delta,
        eval_best=not args.no_eval_best,
        family=args.family,
        proxy_key=args.proxy,
    )
    miou_bit = ""
    if summary.get("best_miou") is not None:
        miou_bit = f" best_mIoU={float(summary['best_miou']):.6f}"
    print(
        f"done family={summary['family']} proxy={summary.get('proxy_key')} "
        f"anchor_proxy={summary['anchor_proxy']:.6f} "
        f"best={summary['best_arm']} best_proxy={summary['best_proxy']:.6f}"
        f"{miou_bit} ledger={summary['ledger']}",
        flush=True,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
