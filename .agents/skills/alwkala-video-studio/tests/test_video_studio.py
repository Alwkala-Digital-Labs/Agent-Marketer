#!/usr/bin/env python3
"""Deterministic unit tests for alwkala-video-studio scripts."""
from __future__ import annotations

import importlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

check_shots = importlib.import_module("check_shots")
env_utils = importlib.import_module("env_utils")
video_engine = importlib.import_module("video_engine")


class TestEnvUtils(unittest.TestCase):
    def test_load_structured_yaml_and_json(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)
            yp = p / "brand.yaml"
            yp.write_text("theme: dark\nfont: Cairo\n", encoding="utf-8")
            jp = p / "brand.json"
            jp.write_text(json.dumps({"theme": "light", "font": "Tmanya Display"}), encoding="utf-8")
            self.assertEqual(env_utils.load_structured(yp)["font"], "Cairo")
            self.assertEqual(env_utils.load_structured(jp)["theme"], "light")


class TestCheckShots(unittest.TestCase):
    def test_validate_shots_pass_and_fail(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)
            csv_ok = p / "ok.csv"
            csv_ok.write_text("id,duration,type,method,assets,vo\nS01,4,gen,Kling,,مرحبا بكم\n", encoding="utf-8")
            count, total, problems = check_shots.validate_shots(csv_ok)
            self.assertEqual((count, total, problems), (1, 4.0, []))

            csv_bad = p / "bad.csv"
            csv_bad.write_text("id,duration,type,method,assets,vo\nS01,2,gen,,,واحد اثنان ثلاثة اربعة خمسة ستة سبعة\n", encoding="utf-8")
            _, _, bad_probs = check_shots.validate_shots(csv_bad, wps=2.5)
            self.assertTrue(any("no method" in x for x in bad_probs))
            self.assertTrue(any("voice-over" in x for x in bad_probs))


class TestVideoEngine(unittest.TestCase):
    def test_retime_and_group_words(self) -> None:
        words = [{"w": "مرحبا", "start": 1.0, "end": 1.4}, {"w": "بكم", "start": 5.0, "end": 5.4}]
        segs = [{"start": 0.5, "end": 2.0}]
        retimed = video_engine.retime_words(words, segs, fps=30)
        self.assertEqual(len(retimed), 1)
        self.assertAlmostEqual(retimed[0]["start"], 0.5, places=2)
        groups = video_engine.group_words(retimed, 3, 0.8, 24)
        self.assertEqual(len(groups), 1)

    def test_validate_plan_catches_missing_files_and_short_segments(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            src = base / "talk.mp4"
            src.write_bytes(b"")
            plan = {
                "source": "talk.mp4",
                "segments": [
                    {"start": 0.0, "end": 0.3, "layout": "full"},
                    {"start": 1.0, "end": 3.0, "layout": "unknown"},
                ],
            }
            issues = video_engine.validate_plan(plan, base)
            self.assertTrue(any("below 0.6s" in x for x in issues))
            self.assertTrue(any("unknown layout" in x for x in issues))


if __name__ == "__main__":
    unittest.main()
