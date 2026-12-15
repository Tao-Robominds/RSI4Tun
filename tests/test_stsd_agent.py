from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "agents"))

from refinement_agent.episode import proxy_kept
from stsd_agent.blueprint import (
    CASE_DESCRIPTIONS,
    FAMILIES,
    SITE_PRIOR,
    TUNNEL_META,
    family_pack_dir,
    frozen_depth_dir,
    hypothesis_for_family,
    load_family_experience,
    validate_hypothesis,
)
from stsd_agent.propose import (
    build_pick_prompt,
    build_try_prompt,
    parse_family_choice,
    parse_try_proposal,
)


class BlueprintTests(unittest.TestCase):
    def test_hypothesis_matches_case_description(self):
        for family in FAMILIES:
            hypo = hypothesis_for_family(family)
            validate_hypothesis(family, hypo)
            case = CASE_DESCRIPTIONS[family]
            self.assertEqual(hypo["inner_diameter_m"], case["inner_diameter_m"])
            self.assertEqual(hypo["ring_length_m"], case["ring_length_m"])
            self.assertEqual(hypo["segment_count"], case["segment_count"])
            self.assertEqual(hypo["k_layout"], case["k_layout"])
            self.assertEqual(hypo["ring_count"], SITE_PRIOR["ring_count"])

    def test_case_descriptions_carry_design_numbers(self):
        self.assertEqual(CASE_DESCRIPTIONS["staggered"]["inner_diameter_m"], 5.5)
        self.assertEqual(CASE_DESCRIPTIONS["staggered"]["ring_length_m"], 1.2)
        self.assertEqual(CASE_DESCRIPTIONS["continuous"]["inner_diameter_m"], 5.9)
        self.assertEqual(CASE_DESCRIPTIONS["complex"]["inner_diameter_m"], 7.5)

    def test_family_pack_is_configs_families(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for family in FAMILIES:
                path = root / "configs" / "families" / family
                path.mkdir(parents=True)
                (path / "parameters_sam.json").write_text("{}\n", encoding="utf-8")
                self.assertEqual(family_pack_dir(root, family), path)

    def test_frozen_depth_requires_png_without_npy(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            frozen = root / "data" / "stsd" / "12-1" / "frozen"
            frozen.mkdir(parents=True)
            (frozen / "depth_map.png").write_bytes(b"png")
            (frozen / "state.pkl").write_bytes(b"stub")
            self.assertEqual(frozen_depth_dir(root), frozen)
            (frozen / "depth_map.npy").write_bytes(b"npy")
            with self.assertRaises(FileNotFoundError):
                frozen_depth_dir(root)

    def test_load_family_experience_injects_other_families(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            wisdom = root / "dikw" / "wisdom"
            wisdom.mkdir(parents=True)
            for family in FAMILIES:
                (wisdom / f"{family}_tune_experience.md").write_text(
                    f"{family} notes\n", encoding="utf-8"
                )
            stsd = root / "data" / "stsd"
            stsd.mkdir(parents=True)
            (stsd / "experiences.md").write_text("stsd proxy notes\n", encoding="utf-8")
            text = load_family_experience(root, "staggered")
            self.assertIn("picked family", text)
            self.assertIn("staggered notes", text)
            self.assertIn("continuous notes", text)
            self.assertIn("complex notes", text)
            self.assertIn("stsd proxy notes", text)
            self.assertLess(text.find("staggered notes"), text.find("continuous notes"))


class PromptTests(unittest.TestCase):
    def test_pick_prompt_has_site_prior_not_experience(self):
        prompt = build_pick_prompt()
        self.assertIn("Name one lining family", prompt)
        self.assertIn(f"inner_diameter_m={SITE_PRIOR['inner_diameter_m']}", prompt)
        self.assertIn("### staggered", prompt)
        self.assertIn("### continuous", prompt)
        self.assertIn("### complex", prompt)
        self.assertNotIn("wisdom", prompt)
        self.assertNotIn("experiences.md", prompt)
        self.assertNotIn("best.md", prompt)

    def test_parse_family_choice(self):
        self.assertEqual(
            parse_family_choice('{"family":"continuous","rationale":"diameter"}'),
            "continuous",
        )
        with self.assertRaises(ValueError):
            parse_family_choice('{"family":"other","rationale":"x"}')

    def test_try_prompt_has_family_experience(self):
        prompt = build_try_prompt(
            family="staggered",
            experience_text=(
                "## staggered tune experience\nPrefer dark_lining_below.\n\n"
                "## STSD four-feature proxy experience\nUse pq_reg.\n"
            ),
            parent_params={"parameters_sam.json": {"dark_lining_below": -1380}},
            parent_proxy=0.71,
            parent_features={"pq_ret": 0.7, "sc_fill": 0.6, "sc_edge": 0.8},
            tried=[],
            k_layout="repeating_pattern",
        )
        self.assertIn(
            "Experience (picked staggered first, then other families + STSD)",
            prompt,
        )
        self.assertIn("Do not splice another family's pack", prompt)
        self.assertIn("Prefer dark_lining_below", prompt)
        self.assertIn("Use pq_reg", prompt)
        self.assertIn("proxy=0.710000", prompt)
        self.assertIn("staggered", prompt)
        self.assertIn("Depth is frozen", prompt)
        self.assertIn("Only parameters_sam.json overrides take effect", prompt)
        self.assertIn("segment_width", prompt)
        self.assertIn("processing.y_bounds", prompt)
        self.assertNotIn("best.md", prompt)

    def test_parse_try_rejects_other_family(self):
        with self.assertRaises(ValueError):
            parse_try_proposal(
                '{"name":"x","family":"complex","overrides":'
                '{"parameters_sam.json":{"dark_lining_below":-1350}},'
                '"rationale":"switch"}',
                family="staggered",
            )

    def test_parse_try_rejects_splice_marker(self):
        with self.assertRaises(ValueError):
            parse_try_proposal(
                '{"name":"x","overrides":{"parameters_sam.json":{"dark_lining_below":-1350}},'
                '"rationale":"ok","splice":true}',
                family="staggered",
            )

    def test_parse_try_accepts_same_family(self):
        proposal = parse_try_proposal(
            '{"name":"dark_up","overrides":{"parameters_sam.json":{"dark_lining_below":-1350}},'
            '"rationale":"raise dark cut"}',
            family="staggered",
        )
        self.assertEqual(proposal["name"], "dark_up")
        self.assertEqual(
            proposal["overrides"]["parameters_sam.json"]["dark_lining_below"],
            -1350,
        )


class KeepAndSelectTests(unittest.TestCase):
    def test_min_delta_rejects_tie(self):
        self.assertFalse(proxy_kept(0.80, 0.80, min_delta=0.001))
        self.assertFalse(proxy_kept(0.8005, 0.80, min_delta=0.001))
        self.assertTrue(proxy_kept(0.802, 0.80, min_delta=0.001))

    def test_highest_kept_wins_stage6(self):
        from stsd_agent.episode import highest_kept

        history = [
            {"arm": "anchor", "proxy": 0.70, "kept": True},
            {"arm": "try_a", "proxy": 0.71, "kept": True},
            {"arm": "try_b", "proxy": 0.90, "kept": False},
            {"arm": "try_c", "proxy": 0.75, "kept": True},
        ]
        best = highest_kept(history)
        self.assertEqual(best["arm"], "try_c")
        self.assertEqual(best["proxy"], 0.75)

    def test_highest_kept_falls_back_to_anchor(self):
        from stsd_agent.episode import highest_kept

        history = [
            {"arm": "anchor", "proxy": 0.70, "kept": True},
            {"arm": "try_a", "proxy": 0.69, "kept": False},
        ]
        best = highest_kept(history)
        self.assertEqual(best["arm"], "anchor")


class SuperviseTests(unittest.TestCase):
    def test_finished_ledger_stop_no_miou_chase(self):
        from stsd_agent.supervise import is_finished_subset

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ledger = root / "data" / "stsd" / "opus" / "pq_reg" / "stsd.md"
            ledger.parent.mkdir(parents=True)
            ledger.write_text(
                "# STSD\n\nStop: 5 consecutive proxy no-rises (limit 5). "
                "Tries so far: 8.\n",
                encoding="utf-8",
            )
            self.assertTrue(is_finished_subset(root, "opus", "pq_reg"))
            ledger.write_text("# STSD\n\nmid-run notes\n", encoding="utf-8")
            self.assertFalse(is_finished_subset(root, "opus", "pq_reg"))

    def test_crash_restart_when_ledger_unfinished(self):
        from stsd_agent import supervise as supervise_mod

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ledger = root / "data" / "stsd" / "opus" / "sc3" / "stsd.md"
            ledger.parent.mkdir(parents=True)
            calls = {"n": 0}

            def fake_run_one(*args, **kwargs):
                calls["n"] += 1
                if calls["n"] == 1:
                    ledger.write_text("# mid crash\n", encoding="utf-8")
                    return 1
                ledger.write_text(
                    "Stop: 5 consecutive proxy no-rises (limit 5).\n",
                    encoding="utf-8",
                )
                return 0

            with mock.patch.object(
                supervise_mod, "run_one", side_effect=fake_run_one
            ), mock.patch.object(supervise_mod.time, "sleep", return_value=None):
                code = supervise_mod.supervise_model(
                    root,
                    "opus",
                    max_restarts=5,
                    idle_poll_s=0.0,
                    proxy_key="sc3",
                )
            self.assertEqual(code, 0)
            self.assertEqual(calls["n"], 2)


class EpisodeWireTests(unittest.TestCase):
    def test_apply_anchor_uses_family_pack(self):
        from stsd_agent.episode import resolve_anchor_params

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            pack = root / "configs" / "families" / "continuous"
            pack.mkdir(parents=True)
            (pack / "parameters_sam.json").write_text("{}\n", encoding="utf-8")
            path = resolve_anchor_params(root, "continuous")
            self.assertEqual(path, pack)

    def test_staggered_warmstart_overrides(self):
        from stsd_agent.episode import experience_warmstart_overrides

        patch = experience_warmstart_overrides("staggered")
        self.assertEqual(
            patch["parameters_sam.json"]["dark_lining_below"],
            -1380,
        )
        self.assertTrue(patch["parameters_sam.json"]["mirror_k_geometry"])
        self.assertEqual(patch["parameters_sam.json"]["proud_radius_m"], 0.1)
        self.assertEqual(patch["parameters_sam.json"]["proud_residual_mm"], 6.0)

    def test_family_pick_then_warmstart_then_max_no_rise(self):
        from stsd_agent.episode import WARMSTART_ARM, run_stsd_episode

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for family in FAMILIES:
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
            (root / "dikw/wisdom").mkdir(parents=True)
            for family in FAMILIES:
                (root / "dikw/wisdom" / f"{family}_tune_experience.md").write_text(
                    f"# {family}\n", encoding="utf-8"
                )
            stsd_exp = root / "data/stsd"
            stsd_exp.mkdir(parents=True)
            (stsd_exp / "experiences.md").write_text("# stsd\n", encoding="utf-8")
            frozen = stsd_exp / "12-1" / "frozen"
            frozen.mkdir(parents=True)
            (frozen / "depth_map.png").write_bytes(b"png")
            (frozen / "state.pkl").write_bytes(b"stub")
            expert = stsd_exp / "12-1" / "expert_0830"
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
            scan.write_text(
                "//X Y Z I Segment Ring\n0 0 0 0 0 0\n", encoding="utf-8"
            )
            cal = root / "data/calibration"
            cal.mkdir(parents=True)
            (cal / "proxy_selection.json").write_text(
                (ROOT / "data/calibration/proxy_selection.json").read_text(
                    encoding="utf-8"
                ),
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
            meta.write_text("{}\n", encoding="utf-8")

            pick_calls = {"n": 0}
            try_calls = {"n": 0}
            propose_order = []

            def fake_pick(root_arg, *, model):
                pick_calls["n"] += 1
                return {
                    "family": "staggered",
                    "rationale": "diameter match",
                    "prompt": "",
                    "raw": "",
                }

            def fake_propose(*args, **kwargs):
                try_calls["n"] += 1
                propose_order.append(
                    [row.get("arm") for row in (kwargs.get("tried") or [])]
                )
                return {
                    "name": "dark_up",
                    "overrides": {
                        "parameters_sam.json": {"dark_lining_below": -1350}
                    },
                    "rationale": "raise",
                }

            # anchor, warmstart, then LLM tries
            proxies = [0.70, 0.72, 0.71, 0.73, 0.71, 0.71, 0.71, 0.71, 0.71]
            score_i = {"n": 0}

            def fake_score(
                arm_dir, formula, *, frozen=None, depth_threshold_high=0.015
            ):
                idx = min(score_i["n"], len(proxies) - 1)
                score_i["n"] += 1
                return {
                    "proxy": proxies[idx],
                    "features": {
                        "pq_ret": 0.6,
                        "sc_fill": 0.55,
                        "sc_edge": 0.9,
                    },
                }

            def fake_stage_scripts(*args, **kwargs):
                shared = args[1]
                arm = args[2]
                dest = Path(shared) / arm
                dest.mkdir(parents=True, exist_ok=True)
                (dest / "state.pkl").write_bytes(b"stub")
                (dest / "label_map.npy").write_bytes(b"stub")
                (dest / "depth_map.png").write_bytes(b"png")
                return dest

            def fake_replay(*args, **kwargs):
                tune_root = args[1]
                arm = args[2]
                dest = Path(tune_root) / arm
                dest.mkdir(parents=True, exist_ok=True)
                (dest / "state.pkl").write_bytes(b"stub")
                (dest / "label_map.npy").write_bytes(b"stub")
                (dest / "depth_map.png").write_bytes(b"png")
                return dest

            def fake_eval(*args, **kwargs):
                return {
                    "arm": kwargs.get("best_arm") or "try_1",
                    "mIoU": 0.81,
                    "classes": {},
                }

            with mock.patch(
                "stsd_agent.episode.score_frozen_arm", side_effect=fake_score
            ), mock.patch(
                "stsd_agent.episode._run_stage_scripts",
                side_effect=fake_stage_scripts,
            ), mock.patch(
                "stsd_agent.episode.replay_pipeline", side_effect=fake_replay
            ), mock.patch(
                "stsd_agent.episode.evaluate_best_arm", side_effect=fake_eval
            ), mock.patch(
                "stsd_agent.episode.clone_params",
                side_effect=lambda src, dest, overrides, family=None: (
                    dest.mkdir(parents=True, exist_ok=True),
                    dest,
                )[1],
            ), mock.patch(
                "stsd_agent.episode.load_pack",
                return_value={
                    "parameters_enhancing.json": {"depth_threshold_high": 0.015}
                },
            ), mock.patch(
                "stsd_agent.episode.start_stage_from_overrides", return_value=5
            ):
                summary = run_stsd_episode(
                    root,
                    model="opus",
                    max_no_rise=5,
                    min_delta=0.001,
                    eval_best=True,
                    pick_fn=fake_pick,
                    propose_fn=fake_propose,
                )
            self.assertEqual(summary["family"], "staggered")
            self.assertEqual(pick_calls["n"], 1)
            self.assertEqual(try_calls["n"], 7)
            self.assertEqual(summary["n_evals"], 8)
            self.assertEqual(summary["no_rise"], 5)
            self.assertEqual(summary["max_no_rise"], 5)
            self.assertIsNotNone(summary["best_miou"])
            self.assertGreater(summary["best_proxy"], summary["anchor_proxy"])
            self.assertEqual(summary["best_arm"], "dark_up_3")
            warm = summary["history"][1]
            self.assertEqual(warm["arm"], WARMSTART_ARM)
            self.assertEqual(
                warm["overrides"]["parameters_sam.json"]["dark_lining_below"],
                -1380,
            )
            self.assertTrue(warm["kept"])
            self.assertEqual(propose_order[0][0], WARMSTART_ARM)
            choice = json.loads(
                (root / "data/stsd/12-1/opus/pq_reg/family_choice.json").read_text(
                    encoding="utf-8"
                )
            )
            self.assertEqual(choice["family"], "staggered")
            self.assertEqual(summary.get("proxy_key"), "pq_reg")
            meta_data = json.loads(
                (root / "configs/meta/tunnel_meta.json").read_text(encoding="utf-8")
            )
            self.assertEqual(
                meta_data["stsd"]["inner_diameter_m"],
                TUNNEL_META["inner_diameter_m"],
            )
            self.assertEqual(
                meta_data["stsd"]["ring_length_m"],
                TUNNEL_META["ring_length_m"],
            )
            ledger = (root / "data/stsd/12-1/opus/pq_reg/stsd.md").read_text(
                encoding="utf-8"
            )
            self.assertIn("Stop:", ledger)
            self.assertIn("consecutive proxy no-rises", ledger)
            self.assertIn("Proxy: pq_reg", ledger)


if __name__ == "__main__":
    unittest.main()
