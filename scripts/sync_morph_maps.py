#!/usr/bin/env python3
"""Keep Python package maps and JS decoder maps in sync from one JSON source.

Source of truth:
    src/sp_morph_decoder/data/morph_maps.json

Usage:
    python scripts/sync_morph_maps.py          # rewrite JS map blocks
    python scripts/sync_morph_maps.py --check  # exit 1 if JS maps diverge
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAPS_PATH = ROOT / "src" / "sp_morph_decoder" / "data" / "morph_maps.json"
JS_TARGETS = [
    ROOT / "javascript" / "SP-Morph-decode.html",
    ROOT / "docs" / "index.html",
]

# Order matters for POS: longer/more-specific prefixes first (same as JSON key order).
MAP_VAR_NAMES = {
    "pos": "posMap",
    "case": "caseMap",
    "number": "numberMap",
    "gender": "genderMap",
    "tense": "tenseMap",
    "voice": "voiceMap",
    "mood": "moodMap",
    "person": "personMap",
    "verb_extra": "verbExtraMap",
    "suffix": "suffixMap",
}


def load_maps() -> dict:
    return json.loads(MAPS_PATH.read_text(encoding="utf-8"))


def js_object_literal(mapping: dict[str, str], indent: str = "            ") -> str:
    lines = ["{"]
    items = list(mapping.items())
    for i, (key, value) in enumerate(items):
        comma = "," if i < len(items) - 1 else ""
        lines.append(f'{indent}    "{key}": "{value}"{comma}')
    lines.append(f"{indent}}}")
    return "\n".join(lines)


def render_js_maps_block(maps: dict) -> str:
    """Render the full generated maps section used inside the HTML <script>."""
    comments = {
        "pos": "// Main Part of Speech mapping (generated from morph_maps.json)",
        "case": "// grammatical case mapping (generated)",
        "number": "// grammatical number mapping (generated)",
        "gender": "// grammatical gender mapping (generated)",
        "tense": "// verb tense mapping (generated)",
        "voice": "// verb voice mapping (generated)",
        "mood": "// verb mood mapping (generated)",
        "person": "// grammatical person mapping (generated)",
        "verb_extra": "// extra verb info mapping (generated)",
        "suffix": "// suffix mapping (generated)",
    }
    chunks: list[str] = []
    for key, var_name in MAP_VAR_NAMES.items():
        comment = comments[key]
        literal = js_object_literal(maps[key])
        chunks.append(f"        {comment}\n        const {var_name} = {literal};")
    return "\n\n".join(chunks) + "\n\n"


# Matches from the first map comment/const through the last suffixMap closing brace.
MAPS_BLOCK_RE = re.compile(
    r"// Main Part of Speech mapping.*?"
    r"const suffixMap = \{.*?\};",
    re.DOTALL,
)


def extract_js_maps(html: str) -> dict[str, dict[str, str]]:
    """Parse embedded JS object literals for parity checking."""
    result: dict[str, dict[str, str]] = {}
    for json_key, var_name in MAP_VAR_NAMES.items():
        pattern = re.compile(
            r"const "
            + re.escape(var_name)
            + r"\s*=\s*(\{.*?\});",
            re.DOTALL,
        )
        match = pattern.search(html)
        if not match:
            raise ValueError(f"Could not find {var_name} in HTML")
        literal = match.group(1)
        # Strip // line comments that appear in hand-written map blocks
        cleaned = re.sub(r"//.*?$", "", literal, flags=re.MULTILINE)
        # Quote bare identifier / numeric keys:
        # { V: "Vocative" } or { 1: "First Person" } -> JSON object keys
        cleaned = re.sub(
            r'([\{\,]\s*)([A-Za-z_][A-Za-z0-9_]*|\d+)(\s*:)',
            r'\1"\2"\3',
            cleaned,
        )
        result[json_key] = json.loads(cleaned)
    return result


def update_html(path: Path, maps: dict) -> None:
    text = path.read_text(encoding="utf-8")
    new_block = render_js_maps_block(maps)
    match = MAPS_BLOCK_RE.search(text)
    if not match:
        raise SystemExit(f"Could not locate maps block in {path}")
    updated = text[: match.start()] + new_block + text[match.end() :]
    path.write_text(updated, encoding="utf-8")


def maps_equal(a: dict, b: dict) -> bool:
    """Compare maps including the key order inside each section.

    Decoding relies on first-prefix-match ordering (for example ``N-PRI``
    must precede ``N-``), so two maps with identical entries in a different
    order are not equivalent. Section order is not compared because
    ``render_js_maps_block`` emits sections in ``MAP_VAR_NAMES`` order
    regardless of the JSON order.
    """
    if set(a) != set(b):
        return False
    return all(list(a[key].items()) == list(b[key].items()) for key in a)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="Do not write files; exit with status 1 if targets diverge from JSON",
    )
    args = parser.parse_args()

    if not MAPS_PATH.is_file():
        print(f"Missing source of truth: {MAPS_PATH}", file=sys.stderr)
        return 2

    maps = load_maps()
    changed = False
    for target in JS_TARGETS:
        if not target.is_file():
            print(f"Skipping missing file: {target}")
            continue
        html = target.read_text(encoding="utf-8")
        try:
            embedded = extract_js_maps(html)
        except ValueError as exc:
            print(f"{target}: {exc}", file=sys.stderr)
            return 2
        if not maps_equal(embedded, maps):
            changed = True
            if args.check:
                print(f"OUT OF SYNC: {target} maps differ from {MAPS_PATH}")
            else:
                update_html(target, maps)
                print(f"Updated maps in {target.relative_to(ROOT)}")
        else:
            print(f"OK: {target.relative_to(ROOT)}")

    if args.check and changed:
        print(
            "Run `python scripts/sync_morph_maps.py` to regenerate JS maps "
            "from src/sp_morph_decoder/data/morph_maps.json",
            file=sys.stderr,
        )
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
