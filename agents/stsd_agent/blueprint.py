from __future__ import annotations

import json
from pathlib import Path

SUBSET_ID = "stsd"
PIPELINE_FAMILY = "stsd"
FAMILIES = ("staggered", "continuous", "complex")
SCAN_NAME = "stsd_2-11.txt"
FROZEN_DEPTH_REL = Path("data") / "stsd" / "2-11" / "frozen"
EXPERT_ARM_REL = Path("data") / "stsd" / "2-11" / "expert_0830"
TUNE_ROOT_REL = Path("data") / "stsd" / "2-11"

SITE_ORIENTATION = [0.99999745, -0.00225771]

SITE_PRIOR = {
    "inner_diameter_m": 5.5,
    "ring_length_m": 1.52,
    "ring_count": 10,
    "orientation_xy": list(SITE_ORIENTATION),
}

TUNNEL_META = {
    "inner_diameter_m": 5.4,
    "ring_length_m": 1.5238,
    "ring_count": 10,
    "orientation_xy": list(SITE_ORIENTATION),
    "segment_count": 6,
    "k_layout": "repeating_pattern",
}

CASE_DESCRIPTIONS = {
    "staggered": {
        "inner_diameter_m": 5.5,
        "ring_length_m": 1.2,
        "segment_count": 6,
        "k_layout": "repeating_pattern",
    },
    "continuous": {
        "inner_diameter_m": 5.9,
        "ring_length_m": 1.2,
        "segment_count": 6,
        "k_layout": "fixed_order",
    },
    "complex": {
        "inner_diameter_m": 7.5,
        "ring_length_m": 1.8,
        "segment_count": 7,
        "k_layout": "irregular",
    },
}


def hypothesis_for_family(family: str) -> dict:
    key = (family or "").strip().lower()
    if key not in FAMILIES:
        raise ValueError(f"unknown_family:{family}")
    case = CASE_DESCRIPTIONS[key]
    return {
        "inner_diameter_m": float(case["inner_diameter_m"]),
        "ring_length_m": float(case["ring_length_m"]),
        "ring_count": int(SITE_PRIOR["ring_count"]),
        "orientation_xy": list(SITE_ORIENTATION),
        "segment_count": int(case["segment_count"]),
        "k_layout": str(case["k_layout"]),
    }


def validate_hypothesis(family: str, hypo: dict) -> None:
    key = (family or "").strip().lower()
    if key not in FAMILIES:
        raise ValueError(f"unknown_family:{family}")
    expected = CASE_DESCRIPTIONS[key]
    if int(hypo["segment_count"]) != int(expected["segment_count"]):
        raise ValueError(f"segment_count_mismatch:{hypo['segment_count']}")
    if str(hypo["k_layout"]) != str(expected["k_layout"]):
        raise ValueError(f"k_layout_mismatch:{hypo['k_layout']}")


def family_pack_dir(root: Path, family: str) -> Path:
    key = (family or "").strip().lower()
    if key not in FAMILIES:
        raise ValueError(f"unknown_family:{family}")
    path = Path(root) / "configs" / "families" / key
    if not path.is_dir():
        raise FileNotFoundError(f"family_pack_missing:{path}")
    return path


def expert_pack_dir(root: Path, family: str | None = None) -> Path:
    if family is None:
        raise ValueError("family_required")
    return family_pack_dir(root, family)


def frozen_depth_dir(root: Path) -> Path:
    path = Path(root) / FROZEN_DEPTH_REL
    if not path.is_dir():
        raise FileNotFoundError(f"frozen_depth_missing:{path}")
    if not (path / "depth_map.png").is_file():
        raise FileNotFoundError(f"frozen_depth_png_missing:{path}")
    if (path / "depth_map.npy").exists():
        raise FileNotFoundError(f"frozen_depth_npy_forbidden:{path}")
    if not (path / "state.pkl").is_file():
        raise FileNotFoundError(f"frozen_depth_state_missing:{path}")
    return path


def expert_arm_dir(root: Path) -> Path:
    path = Path(root) / EXPERT_ARM_REL
    if not path.is_dir():
        raise FileNotFoundError(f"expert_arm_missing:{path}")
    return path


def scan_path(root: Path) -> Path:
    path = Path(root) / "data" / "subsets" / SCAN_NAME
    if not path.is_file():
        raise FileNotFoundError(f"scan_missing:{path}")
    return path


def experience_path(root: Path, family: str) -> Path:
    key = (family or "").strip().lower()
    if key not in FAMILIES:
        raise ValueError(f"unknown_family:{family}")
    path = Path(root) / "dikw" / "wisdom" / f"{key}_tune_experience.md"
    if not path.is_file():
        raise FileNotFoundError(f"experience_missing:{path}")
    return path


def stsd_experience_path(root: Path) -> Path:
    path = Path(root) / "data" / "stsd" / "experiences.md"
    if not path.is_file():
        raise FileNotFoundError(f"experience_missing:{path}")
    return path


def load_all_experience(root: Path) -> str:
    parts = []
    for family in FAMILIES:
        path = experience_path(root, family)
        parts.append(
            f"## {family} tune experience\n\n"
            f"{path.read_text(encoding='utf-8').strip()}"
        )
    stsd = stsd_experience_path(root)
    parts.append(
        "## STSD four-feature proxy experience\n\n"
        f"{stsd.read_text(encoding='utf-8').strip()}"
    )
    return "\n\n".join(parts)


def load_family_experience(root: Path, family: str) -> str:
    key = (family or "").strip().lower()
    if key not in FAMILIES:
        raise ValueError(f"unknown_family:{family}")
    parts = [
        f"## {key} tune experience (picked family)\n\n"
        f"{experience_path(root, key).read_text(encoding='utf-8').strip()}"
    ]
    for other in FAMILIES:
        if other == key:
            continue
        parts.append(
            f"## {other} tune experience (inject; do not splice packs)\n\n"
            f"{experience_path(root, other).read_text(encoding='utf-8').strip()}"
        )
    stsd = stsd_experience_path(root)
    parts.append(
        "## STSD four-feature proxy experience\n\n"
        f"{stsd.read_text(encoding='utf-8').strip()}"
    )
    return "\n\n".join(parts)


def ensure_tunnel_meta(root: Path, family: str) -> Path:
    hypo = hypothesis_for_family(family)
    validate_hypothesis(family, hypo)
    path = Path(root) / "configs" / "meta" / "tunnel_meta.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    data = {}
    if path.is_file():
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            data = {}
    entry = dict(TUNNEL_META)
    entry["h_axis_direction_xy"] = list(TUNNEL_META["orientation_xy"])
    entry["k_layout"] = str(hypo["k_layout"])
    entry["segment_count"] = int(hypo["segment_count"])
    data[SUBSET_ID] = entry
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    return path


def anchor_root(root: Path, family: str) -> Path:
    key = (family or "").strip().lower()
    if key not in FAMILIES:
        raise ValueError(f"unknown_family:{family}")
    return Path(root) / "data" / "stsd" / "anchor" / key


PROXY_KEYS = ("sc3", "pq_interaction", "pq_reg")


def model_root(root: Path, model: str, proxy_key: str | None = None) -> Path:
    path = Path(root) / TUNE_ROOT_REL / str(model).strip().lower()
    if proxy_key:
        key = str(proxy_key).strip().lower()
        if key not in PROXY_KEYS:
            raise ValueError(f"unknown_proxy:{proxy_key}")
        path = path / key
    return path


def shared_sam_dir(root: Path, family: str) -> Path:
    return anchor_root(root, family) / "sam"
