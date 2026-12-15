#!/usr/bin/env python3
"""Freeze family degradation overlays and run 27 reference–degraded pairs.

Protocol:
  - One overlay per family from the lowest-GT-mIoU calibration arm.
  - Unfolding keys are not overwritten (scan frame stays fixed).
  - Each held-out subset runs the family expert configuration and the
    same pack with the frozen overlay applied.
  - Both arms are scored with the frozen PQ–SC regulation proxy.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import shutil
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "agents") not in sys.path:
    sys.path.insert(0, str(ROOT / "agents"))

from calibration_agent.campaign import (  # noqa: E402
    HEAVY_ARTIFACTS,
    cleanup_heavy,
    load_pack,
    write_pack,
)
from calibration_agent.sampler import SUPPORT_RULES  # noqa: E402
from prior_agent.deployment_best import scan_path  # noqa: E402
from prior_agent.runner import parse_performance, run_full_pipeline  # noqa: E402
from refinement_agent.proxy import (  # noqa: E402
    depth_threshold_high_from_pack,
    load_formula,
    score_arm,
)

DEG_ROOT = ROOT / "data" / "degradation"
RECORDS = DEG_ROOT / "records"
SELECTION = RECORDS / "overlay_selection.json"
PAIRS_CSV = RECORDS / "pairs.csv"
ANCHOR_TABLE = ROOT / "paper" / "01_anchor" / "table.csv"
CAL_ROOT = ROOT / "data" / "calibration"
# Held-out expert configuration packs used with the frozen proxy.
EXPERT_PACK_ROOT = ROOT / "data" / "proxy" / "pq_reg"
OPUS_TABLE = ROOT / "paper" / "05_opus_proxy" / "table.csv"

# Worst valid calibration arm per family (lowest GT mIoU).
WORST_ARMS = {
    "staggered": {"arm": "sobol_004", "source_miou": 0.043},
    "continuous": {"arm": "sobol_012", "source_miou": 0.043},
    "complex": {"arm": "explore_004", "source_miou": 0.036},
}

# Unfolding stays fixed so both arms share the same scan frame.
UNFOLDING_KEYS = {"ransac_threshold"}
ANCHOR_MIOU_TOL = 0.01


def _log(msg: str) -> None:
    print(f"[{datetime.now().isoformat(timespec='seconds')}] {msg}", flush=True)


def _finite(value: float) -> bool:
    return isinstance(value, (int, float)) and math.isfinite(float(value))


def load_held_out() -> list[dict[str, str]]:
    rows = list(csv.DictReader(ANCHOR_TABLE.open(encoding="utf-8")))
    if len(rows) != 27:
        raise SystemExit(f"expected 27 held-out rows, found {len(rows)}")
    return rows


def _pack_value(pack: dict, file_name: str, key: str) -> Any:
    return (pack.get(file_name) or {}).get(key)


def _differs(left: Any, right: Any) -> bool:
    if isinstance(left, bool) or isinstance(right, bool):
        return bool(left) != bool(right)
    if isinstance(left, (int, float)) and isinstance(right, (int, float)):
        return not math.isclose(float(left), float(right), rel_tol=0.0, abs_tol=1e-8)
    return left != right


def expert_pack_dir(subset: str) -> Path:
    path = EXPERT_PACK_ROOT / subset / "params" / "baseline"
    if not (path / "parameters_sam.json").is_file():
        raise FileNotFoundError(f"expert_pack_missing:{path}")
    return path


def family_example_subset(family: str) -> str:
    for row in load_held_out():
        if row["family"] == family:
            return row["subset"]
    raise KeyError(family)


def build_overlay(family: str) -> dict[str, Any]:
    meta = WORST_ARMS[family]
    arm = meta["arm"]
    # Diff against the held-out expert pack, not the raw family config.
    expert = load_pack(expert_pack_dir(family_example_subset(family)))
    worst = load_pack(CAL_ROOT / family / "params" / arm)
    overlay: dict[str, dict[str, Any]] = {}
    keys: list[str] = []
    for key, rule in SUPPORT_RULES.items():
        if key in UNFOLDING_KEYS:
            continue
        file_name = str(rule["file"])
        worst_val = _pack_value(worst, file_name, key)
        if worst_val is None:
            continue
        expert_val = _pack_value(expert, file_name, key)
        if expert_val is not None and not _differs(expert_val, worst_val):
            continue
        overlay.setdefault(file_name, {})[key] = worst_val
        keys.append(f"{file_name.replace('parameters_', '').replace('.json', '')}.{key}")
    return {
        "family": family,
        "source_arm": arm,
        "source_gt_miou": float(meta["source_miou"]),
        "source_pack": str(CAL_ROOT / family / "params" / arm),
        "keys": keys,
        "overlay": overlay,
    }


def freeze_overlays(*, force: bool = False) -> dict[str, Any]:
    RECORDS.mkdir(parents=True, exist_ok=True)
    if SELECTION.exists() and not force:
        payload = json.loads(SELECTION.read_text(encoding="utf-8"))
        _log(f"overlay already frozen: {SELECTION}")
        return payload
    families = [build_overlay(family) for family in ("staggered", "continuous", "complex")]
    payload = {"frozen": True, "families": families}
    SELECTION.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    lines = [
        "# Degradation overlays",
        "",
        "Lowest-GT-mIoU valid calibration arm per family. Unfolding keys dropped.",
        "",
        "| family | source | GT mIoU | keys |",
        "| --- | --- | ---: | --- |",
    ]
    for item in families:
        lines.append(
            f"| {item['family']} | {item['source_arm']} | "
            f"{item['source_gt_miou']:.3f} | {', '.join(item['keys']) or '(none)'} |"
        )
    lines.append("")
    (RECORDS / "overlay_selection.md").write_text("\n".join(lines), encoding="utf-8")
    _log(f"wrote {SELECTION}")
    return payload


def load_selection() -> dict[str, dict[str, Any]]:
    if not SELECTION.exists():
        raise SystemExit(f"missing frozen overlay: {SELECTION}")
    payload = json.loads(SELECTION.read_text(encoding="utf-8"))
    return {item["family"]: item for item in payload["families"]}


def subset_root(subset: str) -> Path:
    return DEG_ROOT / subset


def arm_done(subset: str, arm: str) -> bool:
    run_dir = subset_root(subset) / arm
    score_path = subset_root(subset) / f"{arm}_score.json"
    perf = run_dir / "evaluation" / "performance.md"
    return score_path.is_file() and perf.is_file()


def apply_overlay(base: dict, overlay: dict[str, dict[str, Any]]) -> dict:
    pack = json.loads(json.dumps(base))
    for file_name, values in overlay.items():
        pack.setdefault(file_name, {})
        for key, value in values.items():
            pack[file_name][key] = value
    return pack


def write_pairs_csv(rows: list[dict[str, Any]]) -> None:
    fields = [
        "subset",
        "family",
        "arm",
        "gt_miou",
        "proxy",
        "pq_ret",
        "sc_fill",
        "sc_edge",
        "archived_anchor_miou",
    ]
    rows = sorted(rows, key=lambda r: (r["family"], r["subset"], r["arm"]))
    with PAIRS_CSV.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            writer.writerow({name: row.get(name, "") for name in fields})


def collect_scores() -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for subset_dir in sorted(DEG_ROOT.glob("*")):
        if not subset_dir.is_dir() or subset_dir.name == "records":
            continue
        for arm in ("reference", "degraded"):
            score_path = subset_dir / f"{arm}_score.json"
            if not score_path.is_file():
                continue
            rows.append(json.loads(score_path.read_text(encoding="utf-8")))
    return rows


def deploy_miou_map() -> dict[str, float]:
    out: dict[str, float] = {}
    for row in csv.DictReader(OPUS_TABLE.open(encoding="utf-8")):
        if row.get("formula_key") != "pq_reg":
            continue
        out[row["subset"]] = float(row["deploy_mIoU"])
    return out


def import_reference(
    *,
    subset: str,
    family: str,
    archived_miou: float,
    force: bool = False,
) -> dict[str, Any]:
    """Reuse the scored pq_reg baseline as the reference arm."""
    out_root = subset_root(subset)
    out_root.mkdir(parents=True, exist_ok=True)
    score_path = out_root / f"reference_score.json"
    if score_path.is_file() and not force:
        entry = json.loads(score_path.read_text(encoding="utf-8"))
        if entry.get("pack_source") == "pq_reg_baseline":
            _log(f"skip {subset}/reference")
            return entry

    baseline_score = EXPERT_PACK_ROOT / subset / "baseline_result.json"
    if not baseline_score.is_file():
        raise FileNotFoundError(f"baseline_score_missing:{baseline_score}")
    scored = json.loads(baseline_score.read_text(encoding="utf-8"))
    features = dict(scored.get("features") or {})
    proxy = float(scored["proxy"])
    perf = EXPERT_PACK_ROOT / subset / "baseline" / "evaluation" / "performance.md"
    if perf.is_file():
        gt_miou = float(parse_performance(perf)["mIoU"])
    else:
        gt_miou = float(deploy_miou_map()[subset])
        _log(f"warn {subset}/reference using deploy_mIoU={gt_miou:.3f} (no performance.md)")

    # Keep a copy of the expert pack under the degradation tree.
    write_pack(out_root / "params" / "reference", load_pack(expert_pack_dir(subset)))
    entry = {
        "subset": subset,
        "family": family,
        "arm": "reference",
        "gt_miou": gt_miou,
        "proxy": proxy,
        "pq_ret": float(features["pq_ret"]),
        "sc_fill": float(features["sc_fill"]),
        "sc_edge": float(features["sc_edge"]),
        "archived_anchor_miou": archived_miou,
        "source_arm": "",
        "pack_source": "pq_reg_baseline",
    }
    score_path.write_text(json.dumps(entry, indent=2) + "\n", encoding="utf-8")
    _log(f"import {subset}/reference mIoU={gt_miou:.3f} proxy={proxy:.3f}")
    return entry


def run_arm(
    *,
    subset: str,
    family: str,
    arm: str,
    archived_miou: float,
    selection: dict[str, dict[str, Any]],
    formula: dict,
) -> dict[str, Any]:
    out_root = subset_root(subset)
    out_root.mkdir(parents=True, exist_ok=True)
    score_path = out_root / f"{arm}_score.json"
    if arm == "reference":
        return import_reference(
            subset=subset, family=family, archived_miou=archived_miou
        )
    if arm_done(subset, arm):
        _log(f"skip {subset}/{arm}")
        return json.loads(score_path.read_text(encoding="utf-8"))

    base = load_pack(expert_pack_dir(subset))
    pack = apply_overlay(base, selection[family]["overlay"])
    params_dir = write_pack(out_root / "params" / arm, pack)
    scan = scan_path(ROOT, subset)
    _log(f"run {subset}/{arm}")
    run_dir = run_full_pipeline(
        ROOT,
        out_root,
        arm,
        params_dir,
        scan,
        subset,
        family=family,
        through_stage=6,
    )
    perf = parse_performance(run_dir / "evaluation" / "performance.md")
    gt_miou = float(perf["mIoU"])
    scored = score_arm(
        run_dir,
        formula,
        depth_threshold_high=depth_threshold_high_from_pack(pack),
    )
    proxy = float(scored["proxy"])
    features = dict(scored["features"])
    if not _finite(proxy):
        raise RuntimeError(f"nonfinite_proxy:{subset}:{arm}:{proxy}")
    entry = {
        "subset": subset,
        "family": family,
        "arm": arm,
        "gt_miou": gt_miou,
        "proxy": proxy,
        "pq_ret": float(features["pq_ret"]),
        "sc_fill": float(features["sc_fill"]),
        "sc_edge": float(features["sc_edge"]),
        "archived_anchor_miou": archived_miou,
        "source_arm": selection[family]["source_arm"],
        "pack_source": "pq_reg_baseline+overlay",
    }
    score_path.write_text(json.dumps(entry, indent=2) + "\n", encoding="utf-8")
    cleanup_heavy(run_dir)
    for name in ("denoised.csv", "only_label.csv", "final.csv", "initial_points.csv"):
        path = run_dir / name
        if path.is_file():
            path.unlink()
    _log(f"done {subset}/{arm} mIoU={gt_miou:.3f} proxy={proxy:.3f}")
    return entry


def summarise(rows: list[dict[str, Any]]) -> dict[str, Any]:
    by_subset: dict[str, dict[str, dict]] = {}
    for row in rows:
        by_subset.setdefault(row["subset"], {})[row["arm"]] = row
    ranked = 0
    gt_ok = 0
    complete = 0
    abs_err = []
    for subset, arms in by_subset.items():
        if "reference" not in arms or "degraded" not in arms:
            continue
        complete += 1
        ref = arms["reference"]
        deg = arms["degraded"]
        if float(ref["proxy"]) > float(deg["proxy"]):
            ranked += 1
        if float(deg["gt_miou"]) < float(ref["gt_miou"]):
            gt_ok += 1
        for arm in (ref, deg):
            abs_err.append(abs(float(arm["proxy"]) - float(arm["gt_miou"])))
    summary = {
        "n_score_rows": len(rows),
        "n_complete_pairs": complete,
        "proxy_ranked": ranked,
        "gt_degraded_lower": gt_ok,
        "mae": (sum(abs_err) / len(abs_err)) if abs_err else None,
    }
    (RECORDS / "summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8"
    )
    _log(
        f"summary pairs={complete}/27 ranked={ranked} "
        f"gt_lower={gt_ok} mae={summary['mae']}"
    )
    return summary


def run_all(*, subset_filter: str | None = None, arm_filter: str | None = None) -> int:
    freeze_overlays()
    selection = load_selection()
    formula = load_formula(ROOT)
    held_out = load_held_out()
    if subset_filter:
        held_out = [row for row in held_out if row["subset"] == subset_filter]
        if not held_out:
            raise SystemExit(f"unknown subset:{subset_filter}")
    arms = ("reference", "degraded")
    if arm_filter:
        if arm_filter not in arms:
            raise SystemExit(f"unknown arm:{arm_filter}")
        arms = (arm_filter,)

    for row in held_out:
        subset = row["subset"]
        family = row["family"]
        archived = float(row["mIoU"])
        for arm in arms:
            run_arm(
                subset=subset,
                family=family,
                arm=arm,
                archived_miou=archived,
                selection=selection,
                formula=formula,
            )
        write_pairs_csv(collect_scores())

    rows = collect_scores()
    write_pairs_csv(rows)
    summarise(rows)
    return 0


def reset_arm_scores(arm: str) -> int:
    n = 0
    for subset_dir in DEG_ROOT.glob("*"):
        if not subset_dir.is_dir() or subset_dir.name == "records":
            continue
        score = subset_dir / f"{arm}_score.json"
        run_dir = subset_dir / arm
        log = subset_dir / f"{arm}_stages.log"
        params = subset_dir / "params" / arm
        for path in (score, log):
            if path.is_file():
                path.unlink()
                n += 1
        if run_dir.exists():
            shutil.rmtree(run_dir)
            n += 1
        if params.exists():
            shutil.rmtree(params)
            n += 1
    return n


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="degradation_agent")
    parser.add_argument("--freeze-only", action="store_true")
    parser.add_argument("--force-freeze", action="store_true")
    parser.add_argument("--reset-degraded", action="store_true")
    parser.add_argument("--reset-reference", action="store_true")
    parser.add_argument("--subset")
    parser.add_argument("--arm", choices=("reference", "degraded"))
    parser.add_argument("--summarise-only", action="store_true")
    args = parser.parse_args(argv)

    if args.reset_degraded:
        n = reset_arm_scores("degraded")
        _log(f"reset degraded artifacts ({n} paths)")
    if args.reset_reference:
        n = reset_arm_scores("reference")
        _log(f"reset reference artifacts ({n} paths)")
    if args.freeze_only:
        freeze_overlays(force=args.force_freeze)
        return 0
    if args.summarise_only:
        rows = collect_scores()
        write_pairs_csv(rows)
        summarise(rows)
        return 0
    if args.force_freeze or args.reset_degraded or args.reset_reference:
        freeze_overlays(force=True)
    return run_all(subset_filter=args.subset, arm_filter=args.arm)


if __name__ == "__main__":
    raise SystemExit(main())
