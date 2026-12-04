"""Ensure morphology maps stay shared between JSON source, Python, and JS HTML."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

from sp_morph_decoder import decoder as py_decoder

ROOT = Path(__file__).resolve().parents[1]
MAPS_PATH = ROOT / "src" / "sp_morph_decoder" / "data" / "morph_maps.json"
JS_TARGETS = [
    ROOT / "javascript" / "SP-Morph-decode.html",
    ROOT / "docs" / "index.html",
]


class MorphMapParityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.maps = json.loads(MAPS_PATH.read_text(encoding="utf-8"))

    def test_json_source_exists_and_has_expected_sections(self) -> None:
        expected = {
            "pos",
            "case",
            "number",
            "gender",
            "tense",
            "voice",
            "mood",
            "person",
            "verb_extra",
            "suffix",
        }
        self.assertEqual(set(self.maps), expected)

    def test_python_maps_match_json(self) -> None:
        self.assertEqual(dict(py_decoder.POS_MAP), self.maps["pos"])
        self.assertEqual(dict(py_decoder.CASE_MAP), self.maps["case"])
        self.assertEqual(dict(py_decoder.NUMBER_MAP), self.maps["number"])
        self.assertEqual(dict(py_decoder.GENDER_MAP), self.maps["gender"])
        self.assertEqual(dict(py_decoder.TENSE_MAP), self.maps["tense"])
        self.assertEqual(dict(py_decoder.VOICE_MAP), self.maps["voice"])
        self.assertEqual(dict(py_decoder.MOOD_MAP), self.maps["mood"])
        self.assertEqual(dict(py_decoder.PERSON_MAP), self.maps["person"])
        self.assertEqual(dict(py_decoder.VERB_EXTRA_MAP), self.maps["verb_extra"])
        self.assertEqual(dict(py_decoder.SUFFIX_MAP), self.maps["suffix"])

    def test_js_html_maps_match_json(self) -> None:
        # Import helper from the sync script without requiring install of scripts/
        import importlib.util

        spec = importlib.util.spec_from_file_location(
            "sync_morph_maps",
            ROOT / "scripts" / "sync_morph_maps.py",
        )
        module = importlib.util.module_from_spec(spec)
        assert spec.loader is not None
        spec.loader.exec_module(module)

        for target in JS_TARGETS:
            if not target.is_file():
                continue
            embedded = module.extract_js_maps(target.read_text(encoding="utf-8"))
            self.assertEqual(
                embedded,
                self.maps,
                msg=f"Maps in {target} diverge from {MAPS_PATH}",
            )


if __name__ == "__main__":
    unittest.main()
