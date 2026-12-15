from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "agents"))


class PromptLogicRenameTests(unittest.TestCase):
    def test_notebook_12_gone_from_detector_expert_and_agent(self):
        paths = [
            ROOT / "sam4tun/stsd/4_detection.py",
            ROOT / "configs/stsd/expert/parameters_detecting.json",
            ROOT / "dikw/wisdom/staggered_tune_experience.md",
            ROOT / "dikw/wisdom/complex_tune_experience.md",
            ROOT / "agents/refinement_agent/stsd.py",
        ]
        for path in paths:
            text = path.read_text(encoding="utf-8")
            self.assertNotIn(
                "notebook_12",
                text,
                msg=f"notebook_12 still in {path.relative_to(ROOT)}",
            )
            self.assertIn(
                "lining_side_half_k",
                text,
                msg=f"lining_side_half_k missing from {path.relative_to(ROOT)}",
            )

    def test_family_experience_folds_stsd_without_station_names(self):
        staggered = (ROOT / "dikw/wisdom/staggered_tune_experience.md").read_text(
            encoding="utf-8"
        )
        complex_text = (ROOT / "dikw/wisdom/complex_tune_experience.md").read_text(
            encoding="utf-8"
        )
        for text in (staggered, complex_text):
            self.assertNotIn("notebook_12", text)
            self.assertIn("lining_side_half_k", text)
            self.assertNotIn("codebook", text.lower())
            self.assertIn("segment_order", text)
            self.assertIn("STSD", text)
            self.assertNotIn("12-1", text)
            self.assertNotIn("6-1", text)
            self.assertNotIn("Mean IoU", text)
            self.assertNotIn("0.905", text)
            self.assertNotIn("0.823", text)
        self.assertFalse(
            (ROOT / "dikw/wisdom/stsd_tune_experience.md").exists()
        )


class HelperTests(unittest.TestCase):
    def test_load_refine_experience_is_family_only(self):
        from refinement_agent.stsd import load_refine_experience

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            wisdom = root / "dikw/wisdom"
            wisdom.mkdir(parents=True)
            (wisdom / "staggered_tune_experience.md").write_text(
                "# staggered\nlining_side_half_k\n",
                encoding="utf-8",
            )
            text = load_refine_experience(root, "staggered")
            self.assertIn("lining_side_half_k", text)
            self.assertNotIn("stsd_tune_experience", text)

    def test_floor_start_stage_at_least_4(self):
        from refinement_agent.stsd import floor_start_stage

        self.assertEqual(floor_start_stage(1), 4)
        self.assertEqual(floor_start_stage(3), 4)
        self.assertEqual(floor_start_stage(4), 4)
        self.assertEqual(floor_start_stage(5), 5)

    def test_filter_frozen_overrides_drops_stages_1_to_3(self):
        from refinement_agent.stsd import filter_frozen_overrides

        clean = filter_frozen_overrides(
            {
                "parameters_unfolding.json": {"delta": 0.1},
                "parameters_denoising.json": {"mask_r_low": 2.5},
                "parameters_enhancing.json": {"depth_threshold_high": 0.02},
                "parameters_detecting.json": {"hough_threshold_oblique": 55},
                "parameters_sam.json": {"dark_lining_below": -1400},
            }
        )
        self.assertNotIn("parameters_unfolding.json", clean)
        self.assertNotIn("parameters_denoising.json", clean)
        self.assertNotIn("parameters_enhancing.json", clean)
        self.assertEqual(
            clean["parameters_detecting.json"]["hough_threshold_oblique"], 55
        )
        self.assertEqual(clean["parameters_sam.json"]["dark_lining_below"], -1400)
        self.assertNotIn("prompt_logic", clean.get("parameters_detecting.json", {}))

    def test_site_prior_overrides_from_tunnel_meta(self):
        from refinement_agent.stsd import site_prior_overrides

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            meta = root / "configs/meta/tunnel_meta.json"
            meta.parent.mkdir(parents=True)
            meta.write_text(
                json.dumps(
                    {
                        "stsd": {
                            "inner_diameter_m": 5.4,
                            "ring_length_m": 1.5238,
                            "ring_count": 13,
                            "segment_count": 6,
                            "k_layout": "repeating_pattern",
                        }
                    }
                )
                + "\n",
                encoding="utf-8",
            )
            patch = site_prior_overrides(root)
            self.assertEqual(
                patch["parameters_detecting.json"]["ring_spacing_constant"],
                1.5238,
            )
            self.assertEqual(
                patch["parameters_detecting.json"]["vertical_rho_spacing_mm"],
                1523.8,
            )
            self.assertEqual(
                patch["parameters_sam.json"]["segment_width"],
                1523.8,
            )
            self.assertEqual(
                patch["parameters_sam.json"]["segment_order"],
                ["K", "B2", "A3", "A2", "A1", "B1"],
            )
            self.assertNotIn(
                "prompt_logic",
                patch.get("parameters_detecting.json", {}),
            )
            self.assertEqual(set(patch.keys()), {
                "parameters_detecting.json",
                "parameters_sam.json",
            })


def _seed_episode_tree(root: Path) -> None:
    for family in ("staggered", "continuous", "complex"):
        pack = root / "configs" / "families" / family
        pack.mkdir(parents=True)
        for fname in (
            "parameters_unfolding.json",
            "parameters_denoising.json",
            "parameters_enhancing.json",
            "parameters_detecting.json",
            "parameters_sam.json",
            "parameters_family.json",
        ):
            (pack / fname).write_text("{}\n", encoding="utf-8")
    wisdom = root / "dikw/wisdom"
    wisdom.mkdir(parents=True)
    (wisdom / "best.md").write_text(
        "## staggered\n\n- best: 0.922\n\n### Gain\n\n- none\n\n### Pain\n\n- none\n",
        encoding="utf-8",
    )
    for family in ("staggered", "continuous", "complex"):
        body = f"# {family}\nscan 1-1\n"
        if family == "staggered":
            body += "STSD lining_side_half_k pq_reg 0.733 to 0.761\n"
        (wisdom / f"{family}_tune_experience.md").write_text(
            body, encoding="utf-8"
        )
    frozen = root / "data/stsd/12-1/frozen"
    frozen.mkdir(parents=True)
    (frozen / "depth_map.png").write_bytes(b"png")
    (frozen / "state.pkl").write_bytes(b"stub")
    (frozen / "depth_float.npy").write_bytes(b"float")
    expert = root / "data/stsd/12-1/expert_0830"
    (expert / "run").mkdir(parents=True)
    (expert / "params").mkdir(parents=True)
    for name in (
        "depth_map.png",
        "state.pkl",
        "depth_float.npy",
        "only_label.csv",
        "label_map.npy",
    ):
        (expert / "run" / name).write_bytes(b"stub")
    for fname in (
        "parameters_family.json",
        "parameters_detecting.json",
        "parameters_sam.json",
        "parameters_unfolding.json",
        "parameters_denoising.json",
        "parameters_enhancing.json",
    ):
        (expert / "params" / fname).write_text("{}\n", encoding="utf-8")
    scan = root / "data/subsets/stsd_12-1.txt"
    scan.parent.mkdir(parents=True)
    scan.write_text("//X Y Z I Segment Ring\n0 0 0 0 0 0\n", encoding="utf-8")
    cal = root / "data/calibration"
    cal.mkdir(parents=True)
    (cal / "proxy_selection.json").write_text(
        (ROOT / "data/calibration/proxy_selection.json").read_text(encoding="utf-8"),
        encoding="utf-8",
    )
    proxy_dir = root / "data/proxy"
    proxy_dir.mkdir(parents=True)
    (proxy_dir / "formulas.json").write_text(
        (ROOT / "data/proxy/formulas.json").read_text(encoding="utf-8"),
        encoding="utf-8",
    )
    meta = root / "configs/meta/tunnel_meta.json"
    meta.parent.mkdir(parents=True)
    meta.write_text(
        json.dumps(
            {
                "stsd": {
                    "inner_diameter_m": 5.4,
                    "ring_length_m": 1.5238,
                    "ring_count": 13,
                    "orientation_xy": [1.0, 0.0],
                    "segment_count": 6,
                    "k_layout": "repeating_pattern",
                }
            }
        )
        + "\n",
        encoding="utf-8",
    )


class LockedDepthEpisodeTests(unittest.TestCase):
    def test_family_pick_prior_then_max_no_rise(self):
        from refinement_agent.proxy import load_named_formula
        from refinement_agent.stsd import PRIOR_ARM, run_stsd_refinement

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _seed_episode_tree(root)

            pick_calls = {"n": 0}
            prior_calls = {"n": 0}
            try_calls = {"n": 0}
            propose_prompts = []
            prior_overrides_seen = []

            def fake_pick(root_arg, *, model):
                pick_calls["n"] += 1
                return {
                    "family": "staggered",
                    "rationale": "diameter match",
                    "prompt": "",
                    "raw": "",
                }

            def fake_prior(root_arg, *, model, family, parent_params):
                prior_calls["n"] += 1
                return {
                    "apply": True,
                    "rationale": "ring length mismatch",
                    "prompt": "",
                    "raw": "",
                }

            def fake_propose(*args, **kwargs):
                try_calls["n"] += 1
                propose_prompts.append(kwargs.get("experience_text") or "")
                return {
                    "name": f"try_{try_calls['n']}",
                    "overrides": {
                        "parameters_detecting.json": {
                            "hough_threshold_oblique": 60 + try_calls["n"]
                        }
                    },
                    "rationale": "raise",
                }

            # baseline, prior apply (kept), then 5 no-rise proposals
            proxies = [0.70, 0.761, 0.761, 0.760, 0.759, 0.758, 0.757]
            score_i = {"n": 0}

            def fake_score(
                arm_dir, formula, *, frozen=None, depth_threshold_high=0.015
            ):
                idx = min(score_i["n"], len(proxies) - 1)
                score_i["n"] += 1
                return {
                    "proxy": proxies[idx],
                    "features": {
                        "pq_ret": 0.7,
                        "sc_fill": 0.65,
                        "sc_edge": 0.88,
                    },
                }

            def fake_materialize(*args, **kwargs):
                tune_root = args[1]
                arm = args[2]
                dest = Path(tune_root) / arm
                dest.mkdir(parents=True, exist_ok=True)
                (dest / "state.pkl").write_bytes(b"stub")
                (dest / "label_map.npy").write_bytes(b"stub")
                (dest / "depth_map.png").write_bytes(b"png")
                (dest / "depth_float.npy").write_bytes(b"float")
                return dest

            def fake_clone(src, dest, overrides, family=None):
                dest = Path(dest)
                dest.mkdir(parents=True, exist_ok=True)
                for fname in (
                    "parameters_unfolding.json",
                    "parameters_denoising.json",
                    "parameters_enhancing.json",
                    "parameters_detecting.json",
                    "parameters_sam.json",
                    "parameters_family.json",
                ):
                    (dest / fname).write_text("{}\n", encoding="utf-8")
                if overrides:
                    prior_overrides_seen.append(
                        json.loads(json.dumps(overrides, sort_keys=True))
                    )
                return dest

            formula = load_named_formula(ROOT, "pq_reg")

            with mock.patch(
                "refinement_agent.stsd.score_frozen_arm", side_effect=fake_score
            ), mock.patch(
                "refinement_agent.stsd.replay_pipeline",
                side_effect=fake_materialize,
            ), mock.patch(
                "refinement_agent.stsd._run_stage_scripts",
                side_effect=fake_materialize,
            ), mock.patch(
                "refinement_agent.stsd.clone_params", side_effect=fake_clone
            ), mock.patch(
                "refinement_agent.stsd.load_pack",
                return_value={
                    "parameters_enhancing.json": {"depth_threshold_high": 0.015}
                },
            ), mock.patch(
                "refinement_agent.stsd.start_stage_from_overrides", return_value=4
            ), mock.patch(
                "refinement_agent.stsd._ensure_frozen_outlier_state",
                return_value=None,
            ), mock.patch(
                "refinement_agent.stsd.seed_from_frozen",
                side_effect=lambda dest, frozen: (
                    Path(dest).mkdir(parents=True, exist_ok=True),
                    (Path(dest) / "state.pkl").write_bytes(b"stub"),
                    (Path(dest) / "depth_map.png").write_bytes(b"png"),
                    (Path(dest) / "depth_float.npy").write_bytes(b"float"),
                    Path(dest),
                )[-1],
            ), mock.patch(
                "refinement_agent.stsd.score_rings_miou",
                return_value={"miou": 0.262, "classes": {}},
            ):
                summary = run_stsd_refinement(
                    root,
                    model="opus",
                    max_no_rise=5,
                    min_delta=0.001,
                    formula=formula,
                    pick_fn=fake_pick,
                    prior_fn=fake_prior,
                    propose_fn=fake_propose,
                    eval_best=True,
                )

            self.assertEqual(summary["family"], "staggered")
            self.assertEqual(pick_calls["n"], 1)
            self.assertEqual(prior_calls["n"], 1)
            self.assertEqual(summary["proxy_key"], "pq_reg")
            self.assertEqual(summary["max_no_rise"], 5)
            self.assertEqual(summary["no_rise"], 5)
            self.assertEqual(summary["best_proxy"], 0.761)
            prior = summary["history"][1]
            self.assertEqual(prior["arm"], PRIOR_ARM)
            self.assertTrue(prior["kept"])
            self.assertEqual(
                prior["overrides"]["parameters_detecting.json"][
                    "ring_spacing_constant"
                ],
                1.5238,
            )
            self.assertEqual(
                prior["overrides"]["parameters_detecting.json"][
                    "vertical_rho_spacing_mm"
                ],
                1523.8,
            )
            self.assertEqual(
                prior["overrides"]["parameters_sam.json"]["segment_width"],
                1523.8,
            )
            self.assertEqual(
                prior["overrides"]["parameters_sam.json"]["segment_order"],
                ["K", "B2", "A3", "A2", "A1", "B1"],
            )
            self.assertNotIn(
                "prompt_logic",
                prior["overrides"].get("parameters_detecting.json", {}),
            )
            self.assertEqual(try_calls["n"], 5)
            self.assertTrue(
                any("scan 1-1" in text for text in propose_prompts)
            )
            self.assertTrue(
                any("lining_side_half_k" in text for text in propose_prompts)
            )
            self.assertTrue(
                any("pq_reg 0.733 to 0.761" in text for text in propose_prompts)
            )
            ledger = Path(summary["ledger"]).read_text(encoding="utf-8")
            self.assertIn("5 consecutive proxy no-rises", ledger)
            self.assertNotIn("target >", ledger)
            self.assertIn("Proxy: pq_reg", ledger)
            self.assertEqual(summary.get("best_miou"), 0.262)  # mocked rings score
            choice = json.loads(
                (root / "data/stsd/12-1/opus/pq_reg/family_choice.json").read_text(
                    encoding="utf-8"
                )
            )
            self.assertEqual(choice["family"], "staggered")
            meta = json.loads(
                (root / "configs/meta/tunnel_meta.json").read_text(encoding="utf-8")
            )
            self.assertEqual(meta["stsd"]["ring_count"], 13)

    def test_prior_apply_false_keeps_baseline_parent(self):
        from refinement_agent.proxy import load_named_formula
        from refinement_agent.stsd import PRIOR_ARM, run_stsd_refinement

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _seed_episode_tree(root)

            def fake_pick(root_arg, *, model):
                return {
                    "family": "staggered",
                    "rationale": "match",
                    "prompt": "",
                    "raw": "",
                }

            def fake_prior(root_arg, *, model, family, parent_params):
                return {
                    "apply": False,
                    "rationale": "keep pack spacing",
                    "prompt": "",
                    "raw": "",
                }

            try_calls = {"n": 0}

            def fake_propose(*args, **kwargs):
                try_calls["n"] += 1
                return {
                    "name": f"try_{try_calls['n']}",
                    "overrides": {
                        "parameters_sam.json": {"dark_lining_below": -1380}
                    },
                    "rationale": "raise",
                }

            proxies = [0.70] + [0.70] * 6
            score_i = {"n": 0}

            def fake_score(
                arm_dir, formula, *, frozen=None, depth_threshold_high=0.015
            ):
                idx = min(score_i["n"], len(proxies) - 1)
                score_i["n"] += 1
                return {
                    "proxy": proxies[idx],
                    "features": {
                        "pq_ret": 0.7,
                        "sc_fill": 0.65,
                        "sc_edge": 0.88,
                    },
                }

            def fake_materialize(*args, **kwargs):
                tune_root = args[1]
                arm = args[2]
                dest = Path(tune_root) / arm
                dest.mkdir(parents=True, exist_ok=True)
                (dest / "state.pkl").write_bytes(b"stub")
                (dest / "label_map.npy").write_bytes(b"stub")
                (dest / "depth_map.png").write_bytes(b"png")
                (dest / "depth_float.npy").write_bytes(b"float")
                return dest

            def fake_clone(src, dest, overrides, family=None):
                dest = Path(dest)
                dest.mkdir(parents=True, exist_ok=True)
                for fname in (
                    "parameters_unfolding.json",
                    "parameters_denoising.json",
                    "parameters_enhancing.json",
                    "parameters_detecting.json",
                    "parameters_sam.json",
                    "parameters_family.json",
                ):
                    (dest / fname).write_text("{}\n", encoding="utf-8")
                return dest

            formula = load_named_formula(ROOT, "pq_reg")

            with mock.patch(
                "refinement_agent.stsd.score_frozen_arm", side_effect=fake_score
            ), mock.patch(
                "refinement_agent.stsd.replay_pipeline",
                side_effect=fake_materialize,
            ), mock.patch(
                "refinement_agent.stsd._run_stage_scripts",
                side_effect=fake_materialize,
            ), mock.patch(
                "refinement_agent.stsd.clone_params", side_effect=fake_clone
            ), mock.patch(
                "refinement_agent.stsd.load_pack",
                return_value={
                    "parameters_enhancing.json": {"depth_threshold_high": 0.015}
                },
            ), mock.patch(
                "refinement_agent.stsd.start_stage_from_overrides", return_value=4
            ), mock.patch(
                "refinement_agent.stsd._ensure_frozen_outlier_state",
                return_value=None,
            ), mock.patch(
                "refinement_agent.stsd.seed_from_frozen",
                side_effect=lambda dest, frozen: (
                    Path(dest).mkdir(parents=True, exist_ok=True),
                    (Path(dest) / "state.pkl").write_bytes(b"stub"),
                    (Path(dest) / "depth_map.png").write_bytes(b"png"),
                    (Path(dest) / "depth_float.npy").write_bytes(b"float"),
                    Path(dest),
                )[-1],
            ), mock.patch(
                "refinement_agent.stsd.score_rings_miou",
                return_value={"miou": 0.198, "classes": {}},
            ):
                summary = run_stsd_refinement(
                    root,
                    model="opus",
                    max_no_rise=5,
                    min_delta=0.001,
                    formula=formula,
                    pick_fn=fake_pick,
                    prior_fn=fake_prior,
                    propose_fn=fake_propose,
                    eval_best=False,
                )

            prior = summary["history"][1]
            self.assertEqual(prior["arm"], PRIOR_ARM)
            self.assertFalse(prior["kept"])
            self.assertEqual(summary["best_arm"], "baseline")
            self.assertEqual(summary["best_proxy"], 0.70)
            self.assertEqual(try_calls["n"], 5)


class StagedClimbHelperTests(unittest.TestCase):
    def test_lining_gate_overrides_prompt_only(self):
        from refinement_agent.stsd import lining_side_half_k_overrides

        patch = lining_side_half_k_overrides()
        self.assertEqual(
            patch,
            {"parameters_detecting.json": {"prompt_logic": "lining_side_half_k"}},
        )

    def test_clone_pins_segment_order_and_prompt_logic(self):
        from refinement_agent.stsd import clone_stsd_params

        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp) / "base"
            base.mkdir()
            for fname in (
                "parameters_unfolding.json",
                "parameters_denoising.json",
                "parameters_enhancing.json",
                "parameters_detecting.json",
                "parameters_sam.json",
                "parameters_family.json",
            ):
                (base / fname).write_text("{}\n", encoding="utf-8")
            dest = Path(tmp) / "dest"
            clone_stsd_params(
                base,
                dest,
                {
                    "parameters_detecting.json": {
                        "hough_threshold_oblique": 60,
                        "prompt_logic": "lining_side_half_k",
                    },
                    "parameters_sam.json": {
                        "segment_order": ["K", "B2", "A3", "A2", "A1", "B1"],
                        "angle": 7.52,
                    },
                },
                family="staggered",
            )
            detecting = json.loads(
                (dest / "parameters_detecting.json").read_text(encoding="utf-8")
            )
            sam = json.loads(
                (dest / "parameters_sam.json").read_text(encoding="utf-8")
            )
            self.assertEqual(detecting["prompt_logic"], "lining_side_half_k")
            self.assertEqual(detecting["hough_threshold_oblique"], 60)
            self.assertEqual(
                sam["segment_order"], ["K", "B2", "A3", "A2", "A1", "B1"]
            )
            self.assertEqual(sam["angle"], 7.52)

    def test_expert_geometry_skips_prior_keys(self):
        from refinement_agent.stsd import expert_geometry_overrides

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            expert = root / "configs/stsd/expert"
            expert.mkdir(parents=True)
            (expert / "parameters_detecting.json").write_text(
                json.dumps(
                    {
                        "hough_threshold_oblique": 60,
                        "prompt_logic": "lining_side_half_k",
                        "ring_spacing_constant": 1.5238,
                        "K_height": 1060,
                    }
                )
                + "\n",
                encoding="utf-8",
            )
            (expert / "parameters_sam.json").write_text(
                json.dumps(
                    {
                        "segment_order": ["K", "B2", "A3", "A2", "A1", "B1"],
                        "segment_width": 1524,
                        "K_height": 1060,
                        "geometry_profile": "t12",
                    }
                )
                + "\n",
                encoding="utf-8",
            )
            parent = root / "parent"
            parent.mkdir()
            (parent / "parameters_detecting.json").write_text(
                json.dumps(
                    {
                        "hough_threshold_oblique": 50,
                        "prompt_logic": "lining_side_half_k",
                        "ring_spacing_constant": 1.5238,
                        "K_height": 1079.92,
                    }
                )
                + "\n",
                encoding="utf-8",
            )
            (parent / "parameters_sam.json").write_text(
                json.dumps(
                    {
                        "segment_order": ["K", "B2", "A3", "A2", "A1", "B1"],
                        "segment_width": 1523.8,
                        "K_height": 1079.92,
                    }
                )
                + "\n",
                encoding="utf-8",
            )
            for fname in (
                "parameters_unfolding.json",
                "parameters_denoising.json",
                "parameters_enhancing.json",
                "parameters_family.json",
            ):
                (parent / fname).write_text("{}\n", encoding="utf-8")
            patch = expert_geometry_overrides(root, parent)
            self.assertEqual(
                patch["parameters_detecting.json"]["hough_threshold_oblique"], 60
            )
            self.assertEqual(patch["parameters_detecting.json"]["K_height"], 1060)
            self.assertNotIn(
                "prompt_logic", patch.get("parameters_detecting.json", {})
            )
            self.assertNotIn(
                "ring_spacing_constant",
                patch.get("parameters_detecting.json", {}),
            )
            self.assertNotIn(
                "segment_order", patch.get("parameters_sam.json", {})
            )
            self.assertNotIn(
                "segment_width", patch.get("parameters_sam.json", {})
            )
            self.assertEqual(
                patch["parameters_sam.json"]["geometry_profile"], "t12"
            )

    def test_staged_climb_order_seed_lining_expert(self):
        from refinement_agent.proxy import load_named_formula
        from refinement_agent.stsd import (
            GATE_EXPERT_ARM,
            GATE_LINING_ARM,
            SITE_SEGMENT_ORDER,
            run_stsd_staged_climb,
        )

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _seed_episode_tree(root)
            site = root / "data/stsd/12-1/family_prior/site_prior"
            (site / "run").mkdir(parents=True)
            (site / "params").mkdir(parents=True)
            for name in (
                "depth_map.png",
                "state.pkl",
                "depth_float.npy",
                "only_label.csv",
                "label_map.npy",
            ):
                (site / "run" / name).write_bytes(b"stub")
            for fname in (
                "parameters_family.json",
                "parameters_detecting.json",
                "parameters_sam.json",
                "parameters_unfolding.json",
                "parameters_denoising.json",
                "parameters_enhancing.json",
            ):
                payload = {}
                if fname == "parameters_sam.json":
                    payload = {
                        "segment_order": list(SITE_SEGMENT_ORDER),
                        "segment_width": 1523.8,
                    }
                if fname == "parameters_detecting.json":
                    payload = {
                        "ring_spacing_constant": 1.5238,
                        "vertical_rho_spacing_mm": 1523.8,
                    }
                (site / "params" / fname).write_text(
                    json.dumps(payload) + "\n", encoding="utf-8"
                )

            try_calls = {"n": 0}
            gate_names = []

            def fake_propose(*args, **kwargs):
                try_calls["n"] += 1
                return {
                    "name": f"try_{try_calls['n']}",
                    "overrides": {
                        "parameters_detecting.json": {
                            "hough_threshold_oblique": 55
                        }
                    },
                    "rationale": "nudge",
                }

            # baseline + 5 refine + lining + 5 refine + expert + 5 refine
            proxies = (
                [0.70]
                + [0.70] * 5
                + [0.765]
                + [0.765] * 5
                + [0.765]
                + [0.765] * 5
            )
            score_i = {"n": 0}
            miou_i = {"n": 0}
            # prepare baseline, lining gate, expert gate, final eval
            mious = [0.40, 0.708, 0.830, 0.830]

            def fake_score(
                arm_dir, formula, *, frozen=None, depth_threshold_high=0.015
            ):
                idx = min(score_i["n"], len(proxies) - 1)
                score_i["n"] += 1
                return {
                    "proxy": proxies[idx],
                    "features": {
                        "pq_ret": 0.7,
                        "sc_fill": 0.65,
                        "sc_edge": 0.88,
                    },
                }

            def fake_miou(arm_dir, *, frozen=None, ring_lo=2, ring_hi=11):
                idx = min(miou_i["n"], len(mious) - 1)
                miou_i["n"] += 1
                return {"miou": mious[idx], "classes": {}, "scored_rings": [2, 11]}

            def fake_materialize(*args, **kwargs):
                tune_root = args[1]
                arm = args[2]
                dest = Path(tune_root) / arm
                dest.mkdir(parents=True, exist_ok=True)
                (dest / "state.pkl").write_bytes(b"stub")
                (dest / "label_map.npy").write_bytes(b"stub")
                (dest / "depth_map.png").write_bytes(b"png")
                (dest / "depth_float.npy").write_bytes(b"float")
                (dest / "only_label.csv").write_text(
                    "pred_labels\n0\n", encoding="utf-8"
                )
                gate_names.append(arm)
                return dest

            def fake_clone(src, dest, overrides, family=None):
                dest = Path(dest)
                dest.mkdir(parents=True, exist_ok=True)
                for fname in (
                    "parameters_unfolding.json",
                    "parameters_denoising.json",
                    "parameters_enhancing.json",
                    "parameters_detecting.json",
                    "parameters_sam.json",
                    "parameters_family.json",
                ):
                    data = {}
                    src_file = Path(src) / fname
                    if src_file.is_file():
                        data = json.loads(src_file.read_text(encoding="utf-8"))
                    if overrides and fname in overrides:
                        data.update(overrides[fname])
                    (dest / fname).write_text(
                        json.dumps(data) + "\n", encoding="utf-8"
                    )
                return dest

            formula = load_named_formula(ROOT, "pq_reg")
            with mock.patch(
                "refinement_agent.stsd.score_frozen_arm", side_effect=fake_score
            ), mock.patch(
                "refinement_agent.stsd.replay_pipeline",
                side_effect=fake_materialize,
            ), mock.patch(
                "refinement_agent.stsd.clone_params", side_effect=fake_clone
            ), mock.patch(
                "refinement_agent.stsd.load_pack",
                side_effect=lambda path: {
                    "parameters_enhancing.json": {"depth_threshold_high": 0.015},
                    "parameters_detecting.json": json.loads(
                        (Path(path) / "parameters_detecting.json").read_text(
                            encoding="utf-8"
                        )
                    )
                    if (Path(path) / "parameters_detecting.json").is_file()
                    else {},
                    "parameters_sam.json": json.loads(
                        (Path(path) / "parameters_sam.json").read_text(
                            encoding="utf-8"
                        )
                    )
                    if (Path(path) / "parameters_sam.json").is_file()
                    else {},
                },
            ), mock.patch(
                "refinement_agent.stsd.start_stage_from_overrides", return_value=4
            ), mock.patch(
                "refinement_agent.stsd.score_rings_miou", side_effect=fake_miou
            ), mock.patch(
                "refinement_agent.stsd.expert_geometry_overrides",
                return_value={
                    "parameters_detecting.json": {"hough_threshold_vertical": 800}
                },
            ):
                summary = run_stsd_staged_climb(
                    root,
                    model="opus",
                    max_no_rise=5,
                    min_delta=0.001,
                    formula=formula,
                    propose_fn=fake_propose,
                    family="staggered",
                    eval_best=True,
                    rebuild_site_prior=False,
                )

            arms = [row["arm"] for row in summary["history"]]
            self.assertEqual(arms[0], "baseline")
            self.assertIn(GATE_LINING_ARM, arms)
            self.assertIn(GATE_EXPERT_ARM, arms)
            self.assertLess(arms.index(GATE_LINING_ARM), arms.index(GATE_EXPERT_ARM))
            lining = next(
                row for row in summary["history"] if row["arm"] == GATE_LINING_ARM
            )
            expert = next(
                row for row in summary["history"] if row["arm"] == GATE_EXPERT_ARM
            )
            self.assertTrue(lining["kept"])
            self.assertTrue(lining.get("force_promoted"))
            self.assertTrue(expert["kept"])
            self.assertTrue(expert.get("force_promoted"))
            self.assertEqual(summary["climb"], "staged_climb")
            self.assertEqual(try_calls["n"], 15)


if __name__ == "__main__":
    unittest.main()
