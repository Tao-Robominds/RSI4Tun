from __future__ import annotations

import json
import re
from pathlib import Path

from prior_agent.runner import ALLOWED_FILES, filter_overrides
from refinement_agent.propose import (
    _allowed_keys_text,
    chat_completion,
    layout_guidance,
    load_env_file,
)

from stsd_agent.blueprint import CASE_DESCRIPTIONS, FAMILIES, SITE_PRIOR


def build_pick_prompt() -> str:
    lines = [
        "You choose one lining family for an unlabelled site tunnel.",
        "Name one lining family. Reply with one JSON object only, no markdown fences:",
        '{"family":"staggered|continuous|complex","rationale":"one paragraph"}',
        "Do not load or invent expert parameter files or tune experience.",
        "Compare the site prior with each case design diameter and ring length.",
        "",
        "## STSD site prior",
        f"inner_diameter_m={SITE_PRIOR['inner_diameter_m']}",
        f"ring_length_m={SITE_PRIOR['ring_length_m']}",
        f"ring_count={SITE_PRIOR['ring_count']}",
        f"orientation_xy={json.dumps(SITE_PRIOR['orientation_xy'])}",
        "",
        "## Case descriptions",
    ]
    for family in FAMILIES:
        case = CASE_DESCRIPTIONS[family]
        lines.extend(
            [
                f"### {family}",
                f"inner_diameter_m={case['inner_diameter_m']}",
                f"ring_length_m={case['ring_length_m']}",
                f"segment_count={case['segment_count']}",
                f"k_layout={case['k_layout']}",
                "",
            ]
        )
    lines.append("Name one lining family.")
    return "\n".join(lines)


def build_try_prompt(
    *,
    family: str,
    experience_text: str,
    parent_params: dict,
    parent_proxy: float,
    parent_features: dict,
    tried: list[dict],
    k_layout: str,
) -> str:
    tried_lines = []
    for row in tried:
        kept = "kept" if row.get("kept") else "rejected"
        tried_lines.append(
            f"- {row.get('arm')}: proxy={row.get('proxy')} ({kept}); "
            f"overrides={json.dumps(row.get('overrides') or {}, sort_keys=True)}"
        )
    if not tried_lines:
        tried_lines = ["- none yet"]
    sc_edge = parent_features.get("sc_edge")
    edge = None if sc_edge is None else float(sc_edge)
    lines = [
        "You refine tunnel lining segmentation parameters without ground truth.",
        f"Family: {family}. Subset: stsd.",
        "Depth is frozen (data/stsd/frozen10). Stages 1-3 do not run.",
        "Only parameters_sam.json overrides take effect on this crop.",
        "Ignore denoise/unfold/detect experience interventions; they cannot change "
        "the frozen depth.",
        "Objective: raise the SC+PQ regulation proxy score "
        "(SC base + pq_ret retention correction).",
        "Return one JSON object only, no markdown fences:",
        '{"name":"short_arm_name","overrides":{"parameters_sam.json":{"key":value}},'
        '"rationale":"one paragraph"}',
        "Overrides must use only these files and keys:",
        _allowed_keys_text(),
        "Prefer legal geometry knobs that can close a lab-vs-site gap first: "
        "segment_width, K_height, AB_height, processing.y_bounds, "
        "reverse_circumferential, circumferential_block_order. "
        "Then experience fill keys: dark_lining_below, proud_radius_m, "
        "proud_residual_mm, mirror_k_geometry, ring edits.",
        "Do not name another family. Do not splice another family's pack.",
        "",
        layout_guidance(k_layout, sc_edge=edge),
        "",
        f"## Experience (picked {family} first, then other families + STSD)",
        "Other-family notes are for legal key ideas only. Do not splice another "
        "family's pack; stay on this family's parameter files.",
        experience_text.strip(),
        "",
        "## Current parent",
        f"proxy={parent_proxy:.6f}",
        f"features={json.dumps(parent_features, sort_keys=True)}",
        "parameters=",
        json.dumps(parent_params, indent=2, sort_keys=True),
        "",
        "## Tries already run on this subset",
        *tried_lines,
        "",
        "Propose one new legal override set that can raise the proxy.",
    ]
    return "\n".join(lines)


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


def parse_family_choice(text: str) -> str:
    data = _extract_json(text)
    family = str(data.get("family") or "").strip().lower()
    if family not in FAMILIES:
        raise ValueError(f"unknown_family_choice:{family}")
    return family


def parse_try_proposal(text: str, *, family: str) -> dict:
    data = _extract_json(text)
    if data.get("splice") is True:
        raise ValueError("proposal_splice_forbidden")
    named = str(data.get("family") or "").strip().lower()
    if named and named != family.strip().lower():
        raise ValueError(f"proposal_family_mismatch:{named}:{family}")
    name = str(data.get("name") or "").strip()
    if not name:
        raise ValueError("proposal_name_missing")
    overrides = filter_overrides(data.get("overrides") or {}, family=family)
    if not overrides:
        raise ValueError("proposal_overrides_empty")
    for fname in overrides:
        if fname not in ALLOWED_FILES:
            raise ValueError(f"disallowed_param_file:{fname}")
    rationale = str(data.get("rationale") or "").strip()
    return {"name": name, "overrides": overrides, "rationale": rationale}


def pick_family(root: Path, *, model: str) -> dict:
    load_env_file(root)
    prompt = build_pick_prompt()
    raw = chat_completion(model=model, prompt=prompt)
    family = parse_family_choice(raw)
    return {
        "family": family,
        "prompt": prompt,
        "raw": raw,
        "rationale": str(_extract_json(raw).get("rationale") or "").strip(),
    }


def propose_try(
    root: Path,
    *,
    family: str,
    model: str,
    parent_params: dict,
    parent_proxy: float,
    parent_features: dict,
    tried: list[dict],
    experience_text: str,
    k_layout: str,
) -> dict:
    load_env_file(root)
    prompt = build_try_prompt(
        family=family,
        experience_text=experience_text,
        parent_params=parent_params,
        parent_proxy=parent_proxy,
        parent_features=parent_features,
        tried=tried,
        k_layout=k_layout,
    )
    raw = chat_completion(model=model, prompt=prompt)
    proposal = parse_try_proposal(raw, family=family)
    proposal["prompt"] = prompt
    proposal["raw"] = raw
    return proposal
