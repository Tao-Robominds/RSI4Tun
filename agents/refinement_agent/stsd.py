from __future__ import annotations

import argparse
import json
import re
import shutil
from pathlib import Path

from prior_agent.runner import (
    ALLOWED_FILES,
    _run_stage_scripts,
    clone_params,
    filter_overrides,
    replay_pipeline,
    start_stage_from_overrides,
)
from refinement_agent.episode import (
    highest_kept,
    load_history,
    resume_parent,
    should_keep_try,
)
from refinement_agent.propose import (
    build_prompt,
    chat_completion,
    load_env_file,
    load_k_layout,
    parse_proposal,
    read_family_best_section,
)
from refinement_agent.proxy import load_named_formula, load_pack
from stsd_agent.blueprint import (
    FAMILIES,
    PIPELINE_FAMILY,
    SUBSET_ID,
    expert_arm_dir,
    family_pack_dir,
    frozen_depth_dir,
    model_root,
    scan_path,
)
from stsd_agent.episode import score_frozen_arm, seed_from_frozen
from stsd_agent.propose import pick_family

THROUGH_STAGE = 5
FROZEN_START_STAGE = 4
PRIOR_ARM = "site_prior"
PROXY_KEY = "pq_reg"
FAMILY_CHOICE_NAME = "family_choice.json"
DEFAULT_MAX_NO_RISE = 5
SCORED_RING_LO = 2
SCORED_RING_HI = 11
CEILING_PROMPT_LOGIC = "lining_side_half_k"
GATE_LINING_ARM = "lining_side_half_k"
GATE_EXPERT_ARM = "expert_geometry"
STAGED_CLIMB_NAME = "staged_climb"
SITE_SEGMENT_ORDER = ["K", "B2", "A3", "A2", "A1", "B1"]
STATIONS = ("12-1", "6-1")
DEFAULT_STATION = "12-1"
FAMILY_PRIOR_REL = Path("data") / "stsd" / "12-1" / "family_prior"
EXPERT_PACK_REL = Path("configs") / "stsd" / "expert"
STRUCTURAL_SAM_PINS = frozenset(
    {
        "segment_order",
        "geometry_profile",
        "prompt_points",
        "segment_loop_extra",
        "use_original_label_distributions",
    }
)
SITE_SPACING_DETECT_KEYS = frozenset(
    {"ring_spacing_constant", "vertical_rho_spacing_mm"}
)
SITE_SPACING_SAM_KEYS = frozenset({"segment_width"})

FROZEN_PARAM_FILES = frozenset(
    {"parameters_detecting.json", "parameters_sam.json"}
)
EARLY_PARAM_FILES = frozenset(
    {
        "parameters_unfolding.json",
        "parameters_denoising.json",
        "parameters_enhancing.json",
    }
)


def _write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def family_experience_path(root: Path, family: str) -> Path:
    path = Path(root) / "dikw" / "wisdom" / f"{family}_tune_experience.md"
    if not path.is_file():
        raise FileNotFoundError(f"family_experience_missing:{path}")
    return path


def load_refine_experience(root: Path, family: str) -> str:
    """Family experience already carries the folded STSD cluster."""
    return family_experience_path(root, family).read_text(encoding="utf-8").strip()


def floor_start_stage(start_stage: int) -> int:
    return max(int(start_stage), FROZEN_START_STAGE)


def _extract_structural_pins(overrides: dict) -> tuple[dict, str | None, dict]:
    """Split free overrides from structural pins (prompt_logic / SAM pins)."""
    patched = {}
    logic = None
    sam_pins: dict = {}
    for fname, patch in (overrides or {}).items():
        if not isinstance(patch, dict) or not patch:
            continue
        cleaned = dict(patch)
        if fname == "parameters_detecting.json":
            if "prompt_logic" in cleaned:
                logic = cleaned.pop("prompt_logic")
        elif fname == "parameters_sam.json":
            for key in list(cleaned):
                if key in STRUCTURAL_SAM_PINS:
                    sam_pins[key] = cleaned.pop(key)
        if cleaned:
            patched[fname] = cleaned
    return patched, logic, sam_pins


def filter_frozen_overrides(overrides: dict, *, family: str | None = None) -> dict:
    kept: dict = {}
    for fname, patch in (overrides or {}).items():
        if fname in EARLY_PARAM_FILES:
            continue
        if fname not in FROZEN_PARAM_FILES:
            continue
        if not isinstance(patch, dict) or not patch:
            continue
        cleaned = dict(patch)
        if fname == "parameters_detecting.json":
            cleaned.pop("prompt_logic", None)
        if fname == "parameters_sam.json":
            for key in STRUCTURAL_SAM_PINS:
                cleaned.pop(key, None)
        if cleaned:
            kept[fname] = cleaned
    return filter_overrides(kept, family=family)


def _pin_prompt_logic(params_dir: Path, value: str) -> None:
    path = Path(params_dir) / "parameters_detecting.json"
    data = {}
    if path.is_file():
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            data = {}
    data["prompt_logic"] = value
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def _pin_sam_keys(params_dir: Path, pins: dict) -> None:
    if not pins:
        return
    path = Path(params_dir) / "parameters_sam.json"
    data = {}
    if path.is_file():
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            data = {}
    for key, value in pins.items():
        data[key] = value
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def clone_stsd_params(
    base: Path,
    dest: Path,
    overrides: dict,
    *,
    family: str | None = None,
) -> Path:
    patched, logic, sam_pins = _extract_structural_pins(overrides)
    filtered = filter_frozen_overrides(patched, family=family)
    path = clone_params(base, dest, filtered, family=family)
    if logic is not None:
        _pin_prompt_logic(path, str(logic))
    if sam_pins:
        _pin_sam_keys(path, sam_pins)
    return path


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


def load_site_prior(root: Path) -> dict:
    path = Path(root) / "configs" / "meta" / "tunnel_meta.json"
    if not path.is_file():
        raise FileNotFoundError(f"tunnel_meta_missing:{path}")
    data = json.loads(path.read_text(encoding="utf-8"))
    entry = data.get(SUBSET_ID)
    if not isinstance(entry, dict):
        raise ValueError(f"tunnel_meta_missing_subset:{SUBSET_ID}")
    return dict(entry)


def site_prior_overrides(root: Path) -> dict:
    """Site prior = spacing keys + segment_order. Not lining_side_half_k."""
    prior = load_site_prior(root)
    ring_m = float(prior["ring_length_m"])
    spacing_mm = ring_m * 1000.0
    return {
        "parameters_detecting.json": {
            "ring_spacing_constant": ring_m,
            "vertical_rho_spacing_mm": spacing_mm,
        },
        "parameters_sam.json": {
            "segment_width": spacing_mm,
            "segment_order": list(SITE_SEGMENT_ORDER),
        },
    }


def lining_side_half_k_overrides() -> dict:
    return {
        "parameters_detecting.json": {
            "prompt_logic": CEILING_PROMPT_LOGIC,
        }
    }


def resolve_station(station: str | None) -> str:
    key = (station or DEFAULT_STATION).strip()
    if key not in STATIONS:
        raise ValueError(f"unknown_station:{station}")
    return key


def expert_pack_dir(root: Path) -> Path:
    path = Path(root) / EXPERT_PACK_REL
    if not path.is_dir():
        raise FileNotFoundError(f"expert_pack_missing:{path}")
    return path


def station_root(root: Path, station: str) -> Path:
    return Path(root) / "data" / "stsd" / resolve_station(station)


def station_frozen_dir(root: Path, station: str) -> Path:
    path = station_root(root, station) / "frozen"
    if not path.is_dir():
        raise FileNotFoundError(f"frozen_depth_missing:{path}")
    if not (path / "depth_map.png").is_file():
        raise FileNotFoundError(f"frozen_depth_png_missing:{path}")
    if (path / "depth_map.npy").exists():
        raise FileNotFoundError(f"frozen_depth_npy_forbidden:{path}")
    if not (path / "state.pkl").is_file():
        raise FileNotFoundError(f"frozen_depth_state_missing:{path}")
    return path


def station_scan_path(root: Path, station: str) -> Path:
    path = Path(root) / "data" / "subsets" / f"stsd_{resolve_station(station)}.txt"
    if not path.is_file():
        raise FileNotFoundError(f"scan_missing:{path}")
    return path


def station_scored_rings(station: str) -> tuple[int | None, int | None]:
    key = resolve_station(station)
    if key == "12-1":
        return SCORED_RING_LO, SCORED_RING_HI
    return None, None


def family_prior_dir(root: Path, station: str = DEFAULT_STATION) -> Path:
    return station_root(root, station) / "family_prior"


def family_prior_site_dir(root: Path, station: str = DEFAULT_STATION) -> Path:
    return family_prior_dir(root, station) / PRIOR_ARM


def staged_climb_tune_root(
    root: Path, model: str, station: str = DEFAULT_STATION
) -> Path:
    return (
        station_root(root, station)
        / str(model).strip().lower()
        / STAGED_CLIMB_NAME
    )


def expert_geometry_overrides(root: Path, parent_params_dir: Path) -> dict:
    """Expert detecting/SAM deltas vs parent; keep segment_order, prompt, spacing."""
    expert = expert_pack_dir(root)
    parent = load_pack(parent_params_dir)
    overrides: dict = {}
    for fname, skip in (
        (
            "parameters_detecting.json",
            SITE_SPACING_DETECT_KEYS | {"prompt_logic"},
        ),
        (
            "parameters_sam.json",
            SITE_SPACING_SAM_KEYS | {"segment_order"},
        ),
    ):
        expert_data = json.loads((expert / fname).read_text(encoding="utf-8"))
        parent_data = dict(parent.get(fname) or {})
        if not isinstance(expert_data, dict):
            continue
        patch = {}
        for key, value in expert_data.items():
            if key in skip:
                continue
            if parent_data.get(key) != value:
                patch[key] = value
        if patch:
            overrides[fname] = patch
    return overrides


def _history_has_prior(history: list[dict]) -> bool:
    return any(str(row.get("arm")) == PRIOR_ARM for row in history)


def _no_rise_streak(history: list[dict]) -> tuple[str, float, dict, list[dict], int]:
    parent_arm, parent_proxy, parent_features, tried, _ = resume_parent(history)
    no_rise = 0
    for row in reversed(tried):
        if str(row.get("arm")) == PRIOR_ARM:
            continue
        if row.get("kept") and str(row.get("arm")) == parent_arm:
            break
        no_rise += 1
    return parent_arm, parent_proxy, parent_features, tried, no_rise


def _ensure_frozen_outlier_state(arm_dir: Path, frozen: Path) -> None:
    import pickle

    import numpy as np

    arm_dir = Path(arm_dir)
    frozen = Path(frozen)
    state_path = arm_dir / "state.pkl"
    with open(state_path, "rb") as handle:
        state = pickle.load(handle)
    if state.get("depth_map_outlier") is not None:
        outlier_path = arm_dir / "depth_map_outlier.npy"
        if not outlier_path.is_file():
            np.save(outlier_path, state["depth_map_outlier"])
        return
    src = arm_dir / "depth_map_outlier.npy"
    if not src.is_file():
        src = frozen / "depth_map_outlier.npy"
    if not src.is_file():
        raise FileNotFoundError(f"depth_map_outlier_missing:{frozen}")
    outlier = np.load(src)
    state["depth_map_outlier"] = outlier
    with open(state_path, "wb") as handle:
        pickle.dump(state, handle, protocol=pickle.HIGHEST_PROTOCOL)
    if not (arm_dir / "depth_map_outlier.npy").is_file():
        np.save(arm_dir / "depth_map_outlier.npy", outlier)


def prepare_baseline(
    root: Path,
    *,
    family: str,
    tune_root: Path,
    formula: dict,
) -> dict:
    frozen = frozen_depth_dir(root)
    expert = expert_arm_dir(root)
    baseline = tune_root / "baseline"
    if baseline.exists():
        shutil.rmtree(baseline)
    shutil.copytree(expert / "run", baseline)
    params_src = expert / "params"
    params_dst = tune_root / "params" / "baseline"
    if params_dst.exists():
        shutil.rmtree(params_dst)
    shutil.copytree(params_src, params_dst)
    if not (baseline / "depth_float.npy").is_file() and (frozen / "depth_float.npy").is_file():
        shutil.copy2(frozen / "depth_float.npy", baseline / "depth_float.npy")
    loaded = load_pack(params_dst)
    depth_thr = float(
        (loaded.get("parameters_enhancing.json") or {}).get(
            "depth_threshold_high", 0.015
        )
    )
    scored = score_frozen_arm(
        baseline,
        formula,
        frozen=frozen,
        depth_threshold_high=depth_thr,
    )
    entry = {
        "arm": "baseline",
        "subset": SUBSET_ID,
        "family": family,
        "action": "baseline",
        "parent": None,
        "overrides": {},
        "proxy": scored["proxy"],
        "features": scored["features"],
        "kept": True,
        "rationale": "rings 2-11 expert_0830 pack on frozen depth",
        "start_stage": FROZEN_START_STAGE,
        "miou_rings_2_11": 0.830,
    }
    _write_json(tune_root / "baseline_result.json", entry)
    return entry


def _assert_site_prior_pack(params_dir: Path) -> None:
    sam = json.loads(
        (params_dir / "parameters_sam.json").read_text(encoding="utf-8")
    )
    detecting = json.loads(
        (params_dir / "parameters_detecting.json").read_text(encoding="utf-8")
    )
    if list(sam.get("segment_order") or []) != SITE_SEGMENT_ORDER:
        raise ValueError(
            f"site_prior_segment_order_mismatch:{sam.get('segment_order')!r}"
        )
    if detecting.get("prompt_logic"):
        raise ValueError(
            f"site_prior_has_prompt_logic:{detecting.get('prompt_logic')!r}"
        )


def prepare_site_prior_baseline(
    root: Path,
    *,
    family: str,
    tune_root: Path,
    formula: dict,
    station: str = DEFAULT_STATION,
) -> dict:
    """Seed staged climb from family_prior/site_prior (spacing + segment_order)."""
    station = resolve_station(station)
    frozen = station_frozen_dir(root, station)
    site = family_prior_site_dir(root, station)
    ring_lo, ring_hi = station_scored_rings(station)
    run_src = site / "run"
    params_src = site / "params"
    if not run_src.is_dir() or not params_src.is_dir():
        raise FileNotFoundError(f"family_site_prior_missing:{site}")
    _assert_site_prior_pack(params_src)
    baseline = tune_root / "baseline"
    if baseline.exists():
        shutil.rmtree(baseline)
    shutil.copytree(run_src, baseline)
    params_dst = tune_root / "params" / "baseline"
    if params_dst.exists():
        shutil.rmtree(params_dst)
    shutil.copytree(params_src, params_dst)
    if not (baseline / "depth_float.npy").is_file() and (
        frozen / "depth_float.npy"
    ).is_file():
        shutil.copy2(frozen / "depth_float.npy", baseline / "depth_float.npy")
    loaded = load_pack(params_dst)
    depth_thr = float(
        (loaded.get("parameters_enhancing.json") or {}).get(
            "depth_threshold_high", 0.015
        )
    )
    scored = score_frozen_arm(
        baseline,
        formula,
        frozen=frozen,
        depth_threshold_high=depth_thr,
    )
    miou = score_rings_miou(
        baseline, frozen=frozen, ring_lo=ring_lo, ring_hi=ring_hi
    )
    entry = {
        "arm": "baseline",
        "subset": SUBSET_ID,
        "family": family,
        "station": station,
        "action": "baseline",
        "parent": None,
        "overrides": site_prior_overrides(root),
        "proxy": scored["proxy"],
        "features": scored["features"],
        "kept": True,
        "rationale": (
            f"site prior on {station} frozen depth: spacing + segment_order "
            "(no lining_side_half_k)"
        ),
        "start_stage": FROZEN_START_STAGE,
        "miou": float(miou["miou"]),
        "miou_rings_2_11": float(miou["miou"]) if station == "12-1" else None,
        "miou_classes": miou.get("classes") or {},
        "scored_rings": miou.get("scored_rings") or [],
    }
    _write_json(tune_root / "baseline_result.json", entry)
    return entry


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
    action: str = "replay",
    force_keep: bool = False,
    station: str = DEFAULT_STATION,
) -> dict:
    station = resolve_station(station)
    frozen = station_frozen_dir(root, station)
    patched, logic, sam_pins = _extract_structural_pins(overrides)
    cleaned = filter_frozen_overrides(patched, family=family)
    stage_overrides = {
        fname: patch
        for fname, patch in cleaned.items()
        if fname in ALLOWED_FILES
    }
    if stage_overrides:
        computed = start_stage_from_overrides(stage_overrides, family=family)
        start_stage = floor_start_stage(computed)
    else:
        start_stage = FROZEN_START_STAGE
    parent_params = tune_root / "params" / parent_arm
    family_dir = family_pack_dir(root, family)
    base = parent_params if parent_params.is_dir() else family_dir
    clone_overrides = dict(cleaned)
    if logic is not None:
        detecting_patch = dict(clone_overrides.get("parameters_detecting.json") or {})
        detecting_patch["prompt_logic"] = logic
        clone_overrides["parameters_detecting.json"] = detecting_patch
    if sam_pins:
        sam_patch = dict(clone_overrides.get("parameters_sam.json") or {})
        sam_patch.update(sam_pins)
        clone_overrides["parameters_sam.json"] = sam_patch
    params_dir = clone_stsd_params(
        base,
        tune_root / "params" / name,
        clone_overrides,
        family=family,
    )
    scan = station_scan_path(root, station)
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
        frozen=frozen,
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
        overrides=cleaned,
    )
    if force_keep:
        kept = True
        reject_reason = None
    entry = {
        "arm": name,
        "subset": SUBSET_ID,
        "family": family,
        "action": action,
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
        "force_promoted": bool(force_keep),
        "station": station,
    }
    _write_json(tune_root / f"{name}_result.json", entry)
    return entry


def _extract_json(text: str) -> dict:
    raw = (text or "").strip()
    if not raw:
        raise ValueError("empty_llm_response")
    fence = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", raw, flags=re.DOTALL)
    if fence:
        raw = fence.group(1)
    else:
        start = raw.find("{")
        end = raw.rfind("}")
        if start < 0 or end < start:
            raise ValueError("llm_json_missing")
        raw = raw[start : end + 1]
    data = json.loads(raw)
    if not isinstance(data, dict):
        raise ValueError("llm_json_not_object")
    return data


def build_prior_prompt(*, family: str, parent_params: dict, site_prior: dict) -> str:
    return "\n".join(
        [
            "You decide whether to apply the site prior to this family pack.",
            f"Family: {family}. Subset: {SUBSET_ID}.",
            "Depth is frozen. Stages 1-3 do not run.",
            "Reply with one JSON object only, no markdown fences:",
            '{"apply":true|false,"rationale":"one paragraph"}',
            "apply true only when the site ring length and diameter should replace "
            "the family pack spacing keys before any other override.",
            "",
            "## Site prior (tunnel_meta stsd)",
            json.dumps(site_prior, indent=2, sort_keys=True),
            "",
            "## Current family pack parameters",
            json.dumps(parent_params, indent=2, sort_keys=True),
            "",
            "If apply is true, the episode will write:",
            "parameters_detecting.json ring_spacing_constant = ring_length_m",
            "parameters_detecting.json vertical_rho_spacing_mm = ring_length_m * 1000",
            "parameters_sam.json segment_width = ring_length_m * 1000",
            f"parameters_sam.json segment_order = {json.dumps(SITE_SEGMENT_ORDER)}",
            "It will not set prompt_logic / lining_side_half_k.",
        ]
    )


def decide_prior(
    root: Path,
    *,
    model: str,
    family: str,
    parent_params: dict,
) -> dict:
    load_env_file(root)
    site_prior = load_site_prior(root)
    prompt = build_prior_prompt(
        family=family,
        parent_params=parent_params,
        site_prior=site_prior,
    )
    raw = chat_completion(model=model, prompt=prompt)
    data = _extract_json(raw)
    apply = data.get("apply")
    if not isinstance(apply, bool):
        raise ValueError(f"prior_apply_not_bool:{apply!r}")
    return {
        "apply": apply,
        "rationale": str(data.get("rationale") or "").strip(),
        "prompt": prompt,
        "raw": raw,
        "site_prior": site_prior,
    }


def apply_site_prior(
    root: Path,
    *,
    family: str,
    tune_root: Path,
    formula: dict,
    parent_arm: str,
    parent_proxy: float,
    parent_features: dict,
    history: list[dict],
    tried: list[dict],
    min_delta: float,
    k_layout: str,
    model: str,
    prior_fn=None,
    no_rise: int = 0,
) -> tuple[str, float, dict, list[dict], list[dict], int]:
    if _history_has_prior(history):
        return parent_arm, parent_proxy, parent_features, history, tried, no_rise
    parent_params = load_pack(tune_root / "params" / parent_arm)
    decide = prior_fn or decide_prior
    decision = decide(
        root,
        model=model,
        family=family,
        parent_params=parent_params,
    )
    apply = bool(decision.get("apply"))
    rationale = str(decision.get("rationale") or "").strip()
    print(
        f"site_prior family={family} apply={apply} rationale={rationale}",
        flush=True,
    )
    if not apply:
        entry = {
            "arm": PRIOR_ARM,
            "subset": SUBSET_ID,
            "family": family,
            "action": "site_prior",
            "parent": parent_arm,
            "overrides": {},
            "proxy": parent_proxy,
            "parent_proxy": parent_proxy,
            "delta": 0.0,
            "min_delta": float(min_delta),
            "features": parent_features,
            "kept": False,
            "reject_reason": "prior_not_applied",
            "k_layout": k_layout,
            "rationale": rationale or "site prior not applied",
            "apply": False,
        }
        _write_json(tune_root / f"{PRIOR_ARM}_result.json", entry)
        history.append(entry)
        tried.append(entry)
        return parent_arm, parent_proxy, parent_features, history, tried, 0

    overrides = site_prior_overrides(root)
    try:
        entry = run_try(
            root,
            family=family,
            tune_root=tune_root,
            name=PRIOR_ARM,
            overrides=overrides,
            parent_arm=parent_arm,
            formula=formula,
            rationale=rationale or "apply site prior spacing + segment_order",
            min_delta=min_delta,
            k_layout=k_layout,
            action="site_prior",
        )
        entry["apply"] = True
        _write_json(tune_root / f"{PRIOR_ARM}_result.json", entry)
    except Exception as run_exc:  # noqa: BLE001
        entry = {
            "arm": PRIOR_ARM,
            "subset": SUBSET_ID,
            "family": family,
            "action": "site_prior",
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
            "rationale": f"site prior failed: {run_exc}",
            "apply": True,
        }
        _write_json(tune_root / f"{PRIOR_ARM}_result.json", entry)
    history.append(entry)
    tried.append(entry)
    if entry["kept"]:
        print(
            f"rise arm={PRIOR_ARM} proxy={float(entry['proxy']):.6f} "
            f"delta={float(entry.get('delta', 0.0)):.6f} no_rise=0 "
            f"(site_prior)",
            flush=True,
        )
        return (
            str(entry["arm"]),
            float(entry["proxy"]),
            dict(entry["features"]),
            history,
            tried,
            0,
        )
    reason = entry.get("reject_reason") or "no_proxy_rise"
    print(
        f"no_rise=0 arm={PRIOR_ARM} proxy={float(entry['proxy']):.6f} "
        f"parent={parent_proxy:.6f} reason={reason} (site_prior, not counted)",
        flush=True,
    )
    return parent_arm, parent_proxy, parent_features, history, tried, 0


def propose_stsd_try(
    root: Path,
    *,
    family: str,
    subset_id: str,
    model: str,
    parent_params: dict,
    parent_proxy: float,
    parent_features: dict,
    tried: list[dict],
    experience_text: str | None = None,
) -> dict:
    load_env_file(root)
    text = experience_text
    if text is None:
        text = load_refine_experience(root, family)
    best_section = read_family_best_section(root, family)
    k_layout = load_k_layout(root, subset_id)
    objective = (
        "raise the SC+PQ regulation proxy score "
        "(SC base + pq_ret retention correction)."
    )
    prompt = build_prompt(
        family=family,
        subset_id=subset_id,
        experience_text=text,
        best_section=best_section,
        parent_params=parent_params,
        parent_proxy=parent_proxy,
        parent_features=parent_features,
        tried=tried,
        k_layout=k_layout,
        traps_section="",
        objective=objective,
        include_traps=False,
    )
    frozen_note = (
        "\nDepth is frozen (data/stsd/12-1/frozen). Stages 1-3 do not run.\n"
        "Only parameters_detecting.json and parameters_sam.json overrides "
        "take effect.\n"
        "Ignore unfold/denoise/enhance interventions.\n"
    )
    prompt = prompt.replace(
        f"Family: {family}. Subset: {subset_id}.",
        f"Family: {family}. Subset: {subset_id}.{frozen_note}",
        1,
    )
    raw = chat_completion(model=model, prompt=prompt)
    proposal = parse_proposal(raw, family=family)
    detecting = dict((proposal.get("overrides") or {}).get("parameters_detecting.json") or {})
    logic = detecting.get("prompt_logic")
    filtered = filter_frozen_overrides(
        proposal.get("overrides") or {}, family=family
    )
    if logic is not None:
        det = dict(filtered.get("parameters_detecting.json") or {})
        det["prompt_logic"] = logic
        filtered["parameters_detecting.json"] = det
    proposal["overrides"] = filtered
    proposal["prompt"] = prompt
    proposal["raw"] = raw
    proposal["experience_text"] = text
    return proposal


def write_ledger(
    tune_root: Path,
    *,
    family: str,
    model: str,
    history: list[dict],
    max_no_rise: int,
    final_no_rise: int,
    min_delta: float,
    best_miou: float | None = None,
    proxy_key: str = PROXY_KEY,
) -> Path:
    baseline = history[0]
    best = highest_kept(history)
    n_tries = max(0, len(history) - 1)
    lines = [
        f"# Refinement {SUBSET_ID}",
        "",
        f"Family: {family}",
        f"Model: {model}",
        f"Proxy: {proxy_key}",
        f"Keep rule: child_proxy > parent_proxy + {float(min_delta):.6f}",
        (
            f"Stop: {int(final_no_rise)} consecutive proxy no-rises "
            f"(limit {int(max_no_rise)}). Tries so far: {n_tries}."
        ),
        "",
        "## Parent chain",
        "",
        "| Arm | Parent | Proxy | Kept |",
        "| --- | --- | ---: | --- |",
    ]
    for row in history:
        lines.append(
            f"| `{row['arm']}` | `{row.get('parent')}` | "
            f"{float(row['proxy']):.6f} | "
            f"{'yes' if row.get('kept') else 'no'} |"
        )
    lines.extend(
        [
            "",
            "## Best",
            "",
            f"- arm: `{best['arm']}`",
            f"- proxy: {float(best['proxy']):.6f}",
            f"- baseline proxy: {float(baseline['proxy']):.6f}",
        ]
    )
    if best_miou is not None:
        lines.append(
            f"- mIoU (rings {SCORED_RING_LO}–{SCORED_RING_HI}): "
            f"{float(best_miou):.6f}"
        )
    lines.append("")
    path = Path(tune_root) / f"{SUBSET_ID}.md"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def score_rings_miou(
    arm_dir: Path,
    *,
    frozen: Path,
    ring_lo: int | None = SCORED_RING_LO,
    ring_hi: int | None = SCORED_RING_HI,
) -> dict:
    import numpy as np
    import pandas as pd

    arm_dir = Path(arm_dir)
    frozen = Path(frozen)
    pred_path = arm_dir / "only_label.csv"
    gt_path = frozen / "gt_labels.csv"
    if not gt_path.is_file():
        gt_path = arm_dir / "gt_labels.csv"
    if not pred_path.is_file():
        raise FileNotFoundError(f"only_label_missing:{pred_path}")
    if not gt_path.is_file():
        raise FileNotFoundError(f"gt_labels_missing:{gt_path}")
    pred = pd.read_csv(pred_path, usecols=["pred_labels"])["pred_labels"].to_numpy(
        dtype=int
    )
    gt = pd.read_csv(gt_path)
    rings = gt["gt_rings"].to_numpy(dtype=int)
    labels = gt["gt_labels"].to_numpy(dtype=int)
    if len(pred) != len(labels):
        raise ValueError(f"pred_gt_len_mismatch:{len(pred)}:{len(labels)}")
    if ring_lo is None or ring_hi is None:
        mask = np.ones(len(labels), dtype=bool)
        scored_rings = [int(rings.min()), int(rings.max())] if len(rings) else []
    else:
        mask = (rings >= int(ring_lo)) & (rings <= int(ring_hi))
        scored_rings = [int(ring_lo), int(ring_hi)]
    p = pred[mask]
    g = labels[mask]
    names = {
        0: "Background",
        1: "K-block",
        2: "B1-block",
        3: "A1-block",
        4: "A2-block",
        5: "A3-block",
        6: "B2-block",
    }
    classes = sorted(set(int(c) for c in set(g.tolist()) | set(p.tolist())))
    ious = {}
    for c in classes:
        inter = int(np.sum((g == c) & (p == c)))
        union = int(np.sum((g == c) | (p == c)))
        ious[names.get(c, str(c))] = inter / union if union else 0.0
    return {
        "miou": float(np.mean(list(ious.values()))) if ious else 0.0,
        "classes": ious,
        "n_points": int(mask.sum()),
        "scored_rings": scored_rings,
    }


def ensure_family_prior_family(
    root: Path,
    *,
    station: str,
    family: str = "staggered",
    formula: dict | None = None,
) -> dict:
    """Build family_prior/<family>_family on station frozen depth if missing."""
    root = Path(root).resolve()
    station = resolve_station(station)
    formula = formula or load_named_formula(root, PROXY_KEY)
    formula = dict(formula)
    formula["selection"] = PROXY_KEY
    frozen = station_frozen_dir(root, station)
    ring_lo, ring_hi = station_scored_rings(station)
    prior_root = family_prior_dir(root, station)
    prior_root.mkdir(parents=True, exist_ok=True)
    family_arm = prior_root / f"{family}_family"
    if (
        (family_arm / "run").is_dir()
        and (family_arm / "params").is_dir()
        and (family_arm / "result.json").is_file()
    ):
        return json.loads((family_arm / "result.json").read_text(encoding="utf-8"))

    work = prior_root / "_build_family"
    if work.exists():
        shutil.rmtree(work)
    work.mkdir(parents=True)
    parent_name = "frozen_seed"
    seed_from_frozen(work / parent_name, frozen)
    if (frozen / "depth_float.npy").is_file() and not (
        work / parent_name / "depth_float.npy"
    ).is_file():
        shutil.copy2(
            frozen / "depth_float.npy", work / parent_name / "depth_float.npy"
        )
    params_parent = work / "params" / parent_name
    shutil.copytree(family_pack_dir(root, family), params_parent)
    _write_json(
        work / f"{parent_name}_result.json",
        {"arm": parent_name, "proxy": 0.0, "features": {}, "kept": True},
    )
    # Empty overrides → still need a stage-4/5 run from family params.
    # Clone parent params as-is by replaying with a no-op allowed key touch.
    pack = load_pack(params_parent)
    detecting = dict(pack.get("parameters_detecting.json") or {})
    noop = {
        "parameters_detecting.json": {
            "hough_threshold_oblique": int(
                detecting.get("hough_threshold_oblique", 50)
            )
        }
    }
    k_layout = load_k_layout(root, SUBSET_ID)
    entry = run_try(
        root,
        family=family,
        tune_root=work,
        name="family_run",
        overrides=noop,
        parent_arm=parent_name,
        formula=formula,
        rationale=f"family pack {family} on {station} frozen depth",
        min_delta=0.0,
        k_layout=k_layout,
        action="family_anchor",
        force_keep=True,
        station=station,
    )
    if family_arm.exists():
        shutil.rmtree(family_arm)
    family_arm.mkdir(parents=True)
    shutil.copytree(work / "family_run", family_arm / "run")
    shutil.copytree(work / "params" / "family_run", family_arm / "params")
    miou = score_rings_miou(
        family_arm / "run", frozen=frozen, ring_lo=ring_lo, ring_hi=ring_hi
    )
    result = {
        "arm": f"{family}_family",
        "proxy": float(entry["proxy"]),
        "miou": float(miou["miou"]),
        "classes": miou.get("classes") or {},
        "kept": True,
        "station": station,
        "scored_rings": miou.get("scored_rings") or [],
    }
    _write_json(family_arm / "result.json", result)
    shutil.rmtree(work)
    return result


def rebuild_family_site_prior(
    root: Path,
    *,
    family: str = "staggered",
    formula: dict | None = None,
    station: str = DEFAULT_STATION,
) -> dict:
    """Rebuild family_prior/site_prior as spacing + segment_order (no prompt_logic)."""
    root = Path(root).resolve()
    station = resolve_station(station)
    formula = formula or load_named_formula(root, PROXY_KEY)
    formula = dict(formula)
    formula["selection"] = PROXY_KEY
    frozen = station_frozen_dir(root, station)
    ring_lo, ring_hi = station_scored_rings(station)
    ensure_family_prior_family(
        root, station=station, family=family, formula=formula
    )
    prior_root = family_prior_dir(root, station)
    prior_root.mkdir(parents=True, exist_ok=True)
    family_arm = prior_root / f"{family}_family"
    if not (family_arm / "run").is_dir():
        raise FileNotFoundError(f"family_prior_family_missing:{family_arm}")
    work = prior_root / "_rebuild_site_prior"
    if work.exists():
        shutil.rmtree(work)
    work.mkdir(parents=True)
    parent_name = "family_parent"
    shutil.copytree(family_arm / "run", work / parent_name)
    params_parent = work / "params" / parent_name
    if (family_arm / "params").is_dir():
        shutil.copytree(family_arm / "params", params_parent)
    else:
        shutil.copytree(family_pack_dir(root, family), params_parent)
    parent_result = family_arm / "result.json"
    if parent_result.is_file():
        parent_entry = json.loads(parent_result.read_text(encoding="utf-8"))
    else:
        parent_entry = {"arm": parent_name, "proxy": 0.0, "features": {}}
    parent_entry = {
        "arm": parent_name,
        "proxy": float(parent_entry.get("proxy") or 0.0),
        "features": dict(parent_entry.get("features") or {}),
        "kept": True,
    }
    _write_json(work / f"{parent_name}_result.json", parent_entry)
    k_layout = load_k_layout(root, SUBSET_ID)
    overrides = site_prior_overrides(root)
    entry = run_try(
        root,
        family=family,
        tune_root=work,
        name=PRIOR_ARM,
        overrides=overrides,
        parent_arm=parent_name,
        formula=formula,
        rationale="rebuild site prior: spacing + segment_order",
        min_delta=0.0,
        k_layout=k_layout,
        action="site_prior",
        force_keep=True,
        station=station,
    )
    site = family_prior_site_dir(root, station)
    if site.exists():
        shutil.rmtree(site)
    site.mkdir(parents=True)
    shutil.copytree(work / PRIOR_ARM, site / "run")
    shutil.copytree(work / "params" / PRIOR_ARM, site / "params")
    miou = score_rings_miou(
        site / "run", frozen=frozen, ring_lo=ring_lo, ring_hi=ring_hi
    )
    result = {
        "arm": PRIOR_ARM,
        "proxy": float(entry["proxy"]),
        "miou": float(miou["miou"]),
        "classes": miou.get("classes") or {},
        "kept": True,
        "overrides": overrides,
        "station": station,
        "scored_rings": miou.get("scored_rings") or [],
    }
    _write_json(site / "result.json", result)
    family_result_path = family_arm / "result.json"
    summary = []
    if family_result_path.is_file():
        summary.append(json.loads(family_result_path.read_text(encoding="utf-8")))
    summary.append(result)
    _write_json(prior_root / "summary.json", summary)
    shutil.rmtree(work)
    _assert_site_prior_pack(site / "params")
    return result


def apply_force_gate(
    root: Path,
    *,
    family: str,
    tune_root: Path,
    formula: dict,
    name: str,
    overrides: dict,
    parent_arm: str,
    parent_proxy: float,
    parent_features: dict,
    history: list[dict],
    tried: list[dict],
    k_layout: str,
    rationale: str,
    station: str = DEFAULT_STATION,
) -> tuple[str, float, dict, list[dict], list[dict], int]:
    station = resolve_station(station)
    ring_lo, ring_hi = station_scored_rings(station)
    entry = run_try(
        root,
        family=family,
        tune_root=tune_root,
        name=name,
        overrides=overrides,
        parent_arm=parent_arm,
        formula=formula,
        rationale=rationale,
        min_delta=0.0,
        k_layout=k_layout,
        action="force_gate",
        force_keep=True,
        station=station,
    )
    miou = score_rings_miou(
        tune_root / name,
        frozen=station_frozen_dir(root, station),
        ring_lo=ring_lo,
        ring_hi=ring_hi,
    )
    entry["miou"] = float(miou["miou"])
    entry["miou_rings_2_11"] = float(miou["miou"]) if station == "12-1" else None
    entry["miou_classes"] = miou.get("classes") or {}
    entry["scored_rings"] = miou.get("scored_rings") or []
    _write_json(tune_root / f"{name}_result.json", entry)
    history.append(entry)
    tried.append(entry)
    print(
        f"force_gate arm={name} proxy={float(entry['proxy']):.6f} "
        f"miou={float(entry['miou']):.6f} "
        f"parent={parent_arm} station={station}",
        flush=True,
    )
    return (
        str(entry["arm"]),
        float(entry["proxy"]),
        dict(entry["features"]),
        history,
        tried,
        0,
    )


def _refine_until_no_rise(
    root: Path,
    *,
    family: str,
    tune_root: Path,
    formula: dict,
    model: str,
    parent_arm: str,
    parent_proxy: float,
    parent_features: dict,
    history: list[dict],
    tried: list[dict],
    no_rise: int,
    max_no_rise: int,
    min_delta: float,
    k_layout: str,
    experience_text: str,
    propose_fn,
    station: str = DEFAULT_STATION,
) -> tuple[str, float, dict, list[dict], list[dict], int]:
    station = resolve_station(station)
    step = 0
    while no_rise < int(max_no_rise):
        step += 1
        parent_params = load_pack(tune_root / "params" / parent_arm)
        try:
            proposal = propose_fn(
                root,
                family=family,
                subset_id=SUBSET_ID,
                model=model,
                parent_params=parent_params,
                parent_proxy=parent_proxy,
                parent_features=parent_features,
                tried=tried,
                experience_text=experience_text,
            )
        except TypeError:
            try:
                proposal = propose_fn(
                    root,
                    family=family,
                    subset_id=SUBSET_ID,
                    model=model,
                    parent_params=parent_params,
                    parent_proxy=parent_proxy,
                    parent_features=parent_features,
                    tried=tried,
                )
            except Exception as first_exc:
                proposal = None
                first_error = first_exc
            else:
                first_error = None
        except Exception as first_exc:
            proposal = None
            first_error = first_exc
        else:
            first_error = None

        if proposal is None:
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
                "rationale": f"proposal failed: {first_error}",
            }
            _write_json(tune_root / f"{failed['arm']}_result.json", failed)
            history.append(failed)
            tried.append(failed)
            no_rise += 1
            print(
                f"no_rise={no_rise} arm={failed['arm']} "
                f"proxy={parent_proxy:.6f}",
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
                overrides=proposal.get("overrides") or {},
                parent_arm=parent_arm,
                formula=formula,
                rationale=str(proposal.get("rationale") or ""),
                min_delta=min_delta,
                k_layout=k_layout,
                station=station,
            )
        except Exception as run_exc:  # noqa: BLE001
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
                "station": station,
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
                f"delta={float(entry.get('delta', 0.0)):.6f} reason={reason}",
                flush=True,
            )
    return parent_arm, parent_proxy, parent_features, history, tried, no_rise


def run_stsd_staged_climb(
    root: Path,
    *,
    model: str = "opus",
    max_no_rise: int = DEFAULT_MAX_NO_RISE,
    min_delta: float = 0.001,
    formula: dict | None = None,
    propose_fn=None,
    family: str = "staggered",
    eval_best: bool = True,
    rebuild_site_prior: bool = False,
    station: str = DEFAULT_STATION,
) -> dict:
    """Site prior seed → refine → lining_side_half_k → refine → expert_geometry → refine."""
    root = Path(root).resolve()
    station = resolve_station(station)
    ring_lo, ring_hi = station_scored_rings(station)
    if int(max_no_rise) < 1:
        raise ValueError("max_no_rise_nonpositive")
    load_env_file(root)
    formula = formula or load_named_formula(root, PROXY_KEY)
    formula = dict(formula)
    formula["selection"] = PROXY_KEY
    chosen = str(family).strip().lower()
    if chosen not in FAMILIES:
        raise ValueError(f"unknown_family:{chosen}")
    if rebuild_site_prior:
        print(
            f"=== rebuild {station} family_prior/site_prior "
            "(spacing + segment_order) ===",
            flush=True,
        )
        rebuild_family_site_prior(
            root, family=chosen, formula=formula, station=station
        )

    tune_root = staged_climb_tune_root(root, model, station)
    tune_root.mkdir(parents=True, exist_ok=True)
    save_family_choice(
        tune_root,
        {"family": chosen, "rationale": "staged climb fixed family"},
    )
    k_layout = load_k_layout(root, SUBSET_ID)
    experience_text = load_refine_experience(root, chosen)
    if propose_fn is None:

        def propose_fn(  # noqa: F811
            root_arg,
            *,
            family,
            subset_id,
            model,
            parent_params,
            parent_proxy,
            parent_features,
            tried,
            experience_text=experience_text,
        ):
            return propose_stsd_try(
                root_arg,
                family=family,
                subset_id=subset_id,
                model=model,
                parent_params=parent_params,
                parent_proxy=parent_proxy,
                parent_features=parent_features,
                tried=tried,
                experience_text=experience_text,
            )

    existing = load_history(tune_root)
    if existing:
        history = existing
        baseline = history[0]
        parent_arm, parent_proxy, parent_features, tried, no_rise = _no_rise_streak(
            history
        )
        print(
            f"resume staged_climb parent={parent_arm} "
            f"proxy={parent_proxy:.6f} tried={len(tried)} no_rise={no_rise}",
            flush=True,
        )
        # Resume mid-climb: continue refine only (gates already in history).
        gates_done = {str(row.get("arm")) for row in history}
        phase = "post_expert"
        if GATE_EXPERT_ARM not in gates_done:
            phase = "pre_expert"
        if GATE_LINING_ARM not in gates_done:
            phase = "pre_lining"
    else:
        print(
            f"=== stsd staged_climb station={station} family={chosen} "
            f"model={model} proxy={PROXY_KEY} max_no_rise={int(max_no_rise)} ===",
            flush=True,
        )
        baseline = prepare_site_prior_baseline(
            root,
            family=chosen,
            tune_root=tune_root,
            formula=formula,
            station=station,
        )
        history = [baseline]
        parent_arm = "baseline"
        parent_proxy = float(baseline["proxy"])
        parent_features = dict(baseline["features"])
        tried = []
        no_rise = 0
        phase = "pre_lining"
        print(
            f"baseline site_prior proxy={parent_proxy:.6f} "
            f"miou={float(baseline.get('miou') or 0.0):.6f} "
            f"station={station}",
            flush=True,
        )

    def run_phase_refine():
        nonlocal parent_arm, parent_proxy, parent_features, history, tried, no_rise
        parent_arm, parent_proxy, parent_features, history, tried, no_rise = (
            _refine_until_no_rise(
                root,
                family=chosen,
                tune_root=tune_root,
                formula=formula,
                model=model,
                parent_arm=parent_arm,
                parent_proxy=parent_proxy,
                parent_features=parent_features,
                history=history,
                tried=tried,
                no_rise=0,
                max_no_rise=max_no_rise,
                min_delta=min_delta,
                k_layout=k_layout,
                experience_text=experience_text,
                propose_fn=propose_fn,
                station=station,
            )
        )

    if phase == "pre_lining":
        run_phase_refine()
        parent_arm, parent_proxy, parent_features, history, tried, no_rise = (
            apply_force_gate(
                root,
                family=chosen,
                tune_root=tune_root,
                formula=formula,
                name=GATE_LINING_ARM,
                overrides=lining_side_half_k_overrides(),
                parent_arm=parent_arm,
                parent_proxy=parent_proxy,
                parent_features=parent_features,
                history=history,
                tried=tried,
                k_layout=k_layout,
                rationale="experience gate: lining_side_half_k only",
                station=station,
            )
        )
        phase = "pre_expert"

    if phase == "pre_expert":
        # On resume, skip refine when the post-lining streak already hit the stop.
        if no_rise < int(max_no_rise):
            run_phase_refine()
        overrides = expert_geometry_overrides(
            root, tune_root / "params" / parent_arm
        )
        parent_arm, parent_proxy, parent_features, history, tried, no_rise = (
            apply_force_gate(
                root,
                family=chosen,
                tune_root=tune_root,
                formula=formula,
                name=GATE_EXPERT_ARM,
                overrides=overrides,
                parent_arm=parent_arm,
                parent_proxy=parent_proxy,
                parent_features=parent_features,
                history=history,
                tried=tried,
                k_layout=k_layout,
                rationale="experience gate: expert detecting/SAM geometry",
                station=station,
            )
        )
        phase = "post_expert"

    if phase == "post_expert":
        run_phase_refine()

    best = highest_kept(history)
    best_miou = None
    if eval_best:
        scored = score_rings_miou(
            tune_root / str(best["arm"]),
            frozen=station_frozen_dir(root, station),
            ring_lo=ring_lo,
            ring_hi=ring_hi,
        )
        best_miou = float(scored["miou"])
        result = {
            "arm": best["arm"],
            "pack": "staged_climb",
            "station": station,
            "scored_rings": scored.get("scored_rings") or [],
            "miou": best_miou,
            "classes": scored.get("classes") or {},
            "proxy_key": PROXY_KEY,
            "proxy": float(best["proxy"]),
            "features": dict(best.get("features") or {}),
        }
        _write_json(tune_root / "result.json", result)
        print(
            f"station={station} arm={best['arm']} "
            f"proxy={float(best['proxy']):.6f} mIoU={best_miou:.6f}",
            flush=True,
        )
    ledger = write_ledger(
        tune_root,
        family=chosen,
        model=model,
        history=history,
        max_no_rise=int(max_no_rise),
        final_no_rise=no_rise,
        min_delta=min_delta,
        best_miou=best_miou,
        proxy_key=PROXY_KEY,
    )
    return {
        "subset": SUBSET_ID,
        "station": station,
        "family": chosen,
        "model": model,
        "proxy_key": PROXY_KEY,
        "climb": STAGED_CLIMB_NAME,
        "tune_root": str(tune_root),
        "ledger": str(ledger),
        "baseline_proxy": float(baseline["proxy"]),
        "best_arm": best["arm"],
        "best_proxy": float(best["proxy"]),
        "best_miou": best_miou,
        "min_delta": float(min_delta),
        "max_no_rise": int(max_no_rise),
        "no_rise": no_rise,
        "n_evals": max(0, len(history) - 1),
        "history": history,
    }


def run_stsd_refinement(
    root: Path,
    *,
    model: str = "opus",
    max_no_rise: int = DEFAULT_MAX_NO_RISE,
    min_delta: float = 0.001,
    formula: dict | None = None,
    pick_fn=pick_family,
    prior_fn=None,
    propose_fn=None,
    eval_best: bool = True,
    family: str | None = None,
) -> dict:
    root = Path(root).resolve()
    if int(max_no_rise) < 1:
        raise ValueError("max_no_rise_nonpositive")
    load_env_file(root)
    formula = formula or load_named_formula(root, PROXY_KEY)
    formula = dict(formula)
    formula["selection"] = PROXY_KEY
    tune_root = model_root(root, model, PROXY_KEY)
    tune_root.mkdir(parents=True, exist_ok=True)

    chosen = family or load_family_choice(tune_root)
    if chosen is None:
        choice = pick_fn(root, model=model)
        chosen = str(choice["family"]).strip().lower()
        if chosen not in FAMILIES:
            raise ValueError(f"unknown_family:{chosen}")
        save_family_choice(
            tune_root,
            {
                "family": chosen,
                "rationale": choice.get("rationale") or "",
            },
        )
        print(
            f"family_pick family={chosen} "
            f"rationale={choice.get('rationale') or ''}",
            flush=True,
        )
    else:
        chosen = str(chosen).strip().lower()
        if chosen not in FAMILIES:
            raise ValueError(f"unknown_family:{chosen}")
        print(f"family_choice resume family={chosen}", flush=True)

    k_layout = load_k_layout(root, SUBSET_ID)
    experience_text = load_refine_experience(root, chosen)
    if propose_fn is None:

        def propose_fn(  # noqa: F811
            root_arg,
            *,
            family,
            subset_id,
            model,
            parent_params,
            parent_proxy,
            parent_features,
            tried,
            experience_text=experience_text,
        ):
            return propose_stsd_try(
                root_arg,
                family=family,
                subset_id=subset_id,
                model=model,
                parent_params=parent_params,
                parent_proxy=parent_proxy,
                parent_features=parent_features,
                tried=tried,
                experience_text=experience_text,
            )

    existing = load_history(tune_root)
    if existing:
        history = existing
        baseline = history[0]
        parent_arm, parent_proxy, parent_features, tried, no_rise = _no_rise_streak(
            history
        )
        if no_rise >= int(max_no_rise):
            no_rise = 0
        print(
            f"resume subset={SUBSET_ID} parent={parent_arm} "
            f"proxy={parent_proxy:.6f} tried={len(tried)} "
            f"no_rise={no_rise} max_no_rise={int(max_no_rise)}",
            flush=True,
        )
    else:
        print(
            f"=== stsd refine family={chosen} model={model} "
            f"proxy={PROXY_KEY} max_no_rise={int(max_no_rise)} ===",
            flush=True,
        )
        baseline = prepare_baseline(
            root, family=chosen, tune_root=tune_root, formula=formula
        )
        history = [baseline]
        parent_arm = "baseline"
        parent_proxy = float(baseline["proxy"])
        parent_features = dict(baseline["features"])
        tried = []
        no_rise = 0
        print(
            f"baseline family={chosen} proxy={parent_proxy:.6f}",
            flush=True,
        )

    (
        parent_arm,
        parent_proxy,
        parent_features,
        history,
        tried,
        no_rise,
    ) = apply_site_prior(
        root,
        family=chosen,
        tune_root=tune_root,
        formula=formula,
        parent_arm=parent_arm,
        parent_proxy=parent_proxy,
        parent_features=parent_features,
        history=history,
        tried=tried,
        min_delta=min_delta,
        k_layout=k_layout,
        model=model,
        prior_fn=prior_fn,
        no_rise=no_rise,
    )

    step = 0
    while no_rise < int(max_no_rise):
        step += 1
        parent_params = load_pack(tune_root / "params" / parent_arm)
        try:
            proposal = propose_fn(
                root,
                family=chosen,
                subset_id=SUBSET_ID,
                model=model,
                parent_params=parent_params,
                parent_proxy=parent_proxy,
                parent_features=parent_features,
                tried=tried,
                experience_text=experience_text,
            )
        except TypeError:
            try:
                proposal = propose_fn(
                    root,
                    family=chosen,
                    subset_id=SUBSET_ID,
                    model=model,
                    parent_params=parent_params,
                    parent_proxy=parent_proxy,
                    parent_features=parent_features,
                    tried=tried,
                )
            except Exception as first_exc:
                proposal = None
                first_error = first_exc
            else:
                first_error = None
        except Exception as first_exc:
            proposal = None
            first_error = first_exc
        else:
            first_error = None

        if proposal is None:
            try:
                proposal = propose_fn(
                    root,
                    family=chosen,
                    subset_id=SUBSET_ID,
                    model=model,
                    parent_params=parent_params,
                    parent_proxy=parent_proxy,
                    parent_features=parent_features,
                    tried=tried
                    + [
                        {
                            "arm": f"invalid_proposal_{step}",
                            "proxy": None,
                            "kept": False,
                            "overrides": {},
                            "error": str(first_error),
                        }
                    ],
                    experience_text=experience_text,
                )
            except TypeError:
                try:
                    proposal = propose_fn(
                        root,
                        family=chosen,
                        subset_id=SUBSET_ID,
                        model=model,
                        parent_params=parent_params,
                        parent_proxy=parent_proxy,
                        parent_features=parent_features,
                        tried=tried
                        + [
                            {
                                "arm": f"invalid_proposal_{step}",
                                "proxy": None,
                                "kept": False,
                                "overrides": {},
                                "error": str(first_error),
                            }
                        ],
                    )
                except Exception as second_exc:
                    failed = {
                        "arm": f"proposal_failed_{len(tried) + 1}",
                        "subset": SUBSET_ID,
                        "family": chosen,
                        "action": "propose",
                        "parent": parent_arm,
                        "overrides": {},
                        "proxy": parent_proxy,
                        "parent_proxy": parent_proxy,
                        "delta": 0.0,
                        "min_delta": float(min_delta),
                        "features": parent_features,
                        "kept": False,
                        "rationale": f"proposal failed twice: {second_exc}",
                    }
                    _write_json(
                        tune_root / f"{failed['arm']}_result.json", failed
                    )
                    history.append(failed)
                    tried.append(failed)
                    no_rise += 1
                    print(
                        f"no_rise={no_rise} arm={failed['arm']} "
                        f"proxy={parent_proxy:.6f}",
                        flush=True,
                    )
                    continue
            except Exception as second_exc:
                failed = {
                    "arm": f"proposal_failed_{len(tried) + 1}",
                    "subset": SUBSET_ID,
                    "family": chosen,
                    "action": "propose",
                    "parent": parent_arm,
                    "overrides": {},
                    "proxy": parent_proxy,
                    "parent_proxy": parent_proxy,
                    "delta": 0.0,
                    "min_delta": float(min_delta),
                    "features": parent_features,
                    "kept": False,
                    "rationale": f"proposal failed twice: {second_exc}",
                }
                _write_json(tune_root / f"{failed['arm']}_result.json", failed)
                history.append(failed)
                tried.append(failed)
                no_rise += 1
                print(
                    f"no_rise={no_rise} arm={failed['arm']} "
                    f"proxy={parent_proxy:.6f}",
                    flush=True,
                )
                continue

        name = str(proposal["name"]).strip()
        if (tune_root / f"{name}_result.json").is_file():
            name = f"{name}_{len(tried) + 1}"
        try:
            entry = run_try(
                root,
                family=chosen,
                tune_root=tune_root,
                name=name,
                overrides=proposal.get("overrides") or {},
                parent_arm=parent_arm,
                formula=formula,
                rationale=str(proposal.get("rationale") or ""),
                min_delta=min_delta,
                k_layout=k_layout,
            )
        except Exception as run_exc:  # noqa: BLE001
            entry = {
                "arm": name,
                "subset": SUBSET_ID,
                "family": chosen,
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
                f"delta={float(entry.get('delta', 0.0)):.6f} reason={reason}",
                flush=True,
            )

    best = highest_kept(history)
    best_miou = None
    if eval_best:
        print(
            f"=== rings {SCORED_RING_LO}-{SCORED_RING_HI} eval "
            f"arm={best['arm']} proxy={float(best['proxy']):.6f} ===",
            flush=True,
        )
        scored = score_rings_miou(
            tune_root / str(best["arm"]),
            frozen=frozen_depth_dir(root),
        )
        best_miou = float(scored["miou"])
        result = {
            "arm": best["arm"],
            "pack": f"family {chosen} + site prior decision",
            "scored_rings": scored.get("scored_rings")
            or [SCORED_RING_LO, SCORED_RING_HI],
            "miou": best_miou,
            "classes": scored.get("classes") or {},
            "proxy_key": PROXY_KEY,
            "proxy": float(best["proxy"]),
            "features": dict(best.get("features") or {}),
        }
        _write_json(tune_root / "result.json", result)
        print(
            f"rings_{SCORED_RING_LO}_{SCORED_RING_HI} arm={best['arm']} "
            f"proxy={float(best['proxy']):.6f} mIoU={best_miou:.6f}",
            flush=True,
        )
    ledger = write_ledger(
        tune_root,
        family=chosen,
        model=model,
        history=history,
        max_no_rise=int(max_no_rise),
        final_no_rise=no_rise,
        min_delta=min_delta,
        best_miou=best_miou,
        proxy_key=PROXY_KEY,
    )
    return {
        "subset": SUBSET_ID,
        "family": chosen,
        "model": model,
        "proxy_key": PROXY_KEY,
        "tune_root": str(tune_root),
        "ledger": str(ledger),
        "baseline_proxy": float(baseline["proxy"]),
        "best_arm": best["arm"],
        "best_proxy": float(best["proxy"]),
        "best_miou": best_miou,
        "min_delta": float(min_delta),
        "max_no_rise": int(max_no_rise),
        "no_rise": no_rise,
        "n_evals": max(0, len(history) - 1),
        "history": history,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Locked-depth STSD refinement (pq_reg, max no-rise)"
    )
    parser.add_argument("--root", type=Path, default=None)
    parser.add_argument(
        "--model",
        default="opus",
        choices=("opus", "gpt", "gemini"),
    )
    parser.add_argument(
        "--max-no-rise",
        type=int,
        default=DEFAULT_MAX_NO_RISE,
        help="Stop after this many consecutive proxy no-rises (reset on a rise)",
    )
    parser.add_argument(
        "--min-delta",
        type=float,
        default=0.001,
        help="Keep only when child_proxy > parent_proxy + min_delta",
    )
    parser.add_argument(
        "--family",
        default=None,
        choices=sorted(FAMILIES),
        help="Skip LLM family pick and use this lining family",
    )
    parser.add_argument(
        "--no-eval-best",
        action="store_true",
        help="Skip post-stop rings 2-11 mIoU on the highest-proxy arm",
    )
    parser.add_argument(
        "--climb",
        default=None,
        choices=("staged", STAGED_CLIMB_NAME),
        help="Run staged climb from site prior instead of expert refine",
    )
    parser.add_argument(
        "--rebuild-site-prior",
        action="store_true",
        help="Rebuild family_prior/site_prior (spacing + segment_order) before staged climb",
    )
    parser.add_argument(
        "--station",
        default=DEFAULT_STATION,
        choices=STATIONS,
        help="STSD station for staged climb (default 12-1)",
    )
    args = parser.parse_args(argv)
    root = args.root or Path(__file__).resolve().parents[2]
    if args.climb in ("staged", STAGED_CLIMB_NAME):
        if not args.family:
            args.family = "staggered"
        summary = run_stsd_staged_climb(
            root,
            model=args.model,
            max_no_rise=args.max_no_rise,
            min_delta=args.min_delta,
            family=args.family,
            eval_best=not args.no_eval_best,
            rebuild_site_prior=args.rebuild_site_prior,
            station=args.station,
        )
    else:
        summary = run_stsd_refinement(
            root,
            model=args.model,
            max_no_rise=args.max_no_rise,
            min_delta=args.min_delta,
            family=args.family,
            eval_best=not args.no_eval_best,
        )
    miou_bit = ""
    if summary.get("best_miou") is not None:
        miou_bit = f" best_mIoU={float(summary['best_miou']):.6f}"
    climb_bit = ""
    if summary.get("climb"):
        climb_bit = f" climb={summary['climb']}"
    station_bit = ""
    if summary.get("station"):
        station_bit = f" station={summary['station']}"
    print(
        f"done family={summary['family']} proxy={summary['proxy_key']}"
        f"{climb_bit}{station_bit} "
        f"baseline_proxy={summary['baseline_proxy']:.6f} "
        f"best={summary['best_arm']} best_proxy={summary['best_proxy']:.6f}"
        f"{miou_bit} max_no_rise={int(summary['max_no_rise'])} "
        f"no_rise={int(summary['no_rise'])} ledger={summary['ledger']}",
        flush=True,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
