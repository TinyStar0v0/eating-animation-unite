#!/usr/bin/env python3
"""Generate 1.21.4+ item model definitions (items/*.json).

Input: a pre-1.21.4 resource root (assets/<ns>/models/item/*.json with override predicates).
Output: the same tree, except that
  - every item carrying eat/drink predicates gets assets/<ns>/items/<item>.json
  - the original models/item/<item>.json loses its overrides (the field was removed in 1.21.4)
  - everything else (textures, frame models, lang) is copied untouched

Mapping rules, one-to-one with the upstream predicate semantics:
  predicate.eating / drinking == 1        -> minecraft:condition / minecraft:using_item
  predicate.eat / drink = 0.35/0.70/0.90  -> minecraft:range_dispatch / minecraft:use_duration
  upstream eat = (maxUseTime - useTimeLeft) / 30.0 -> scale = 1/30, thresholds unchanged

Usage:
  python tools/gen_item_definitions.py --src <upstream resources> --dst <out dir>
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

NUMERIC_KEYS = ("eat", "drink")
BOOLEAN_KEYS = ("eating", "drinking")
SCALE = 1.0 / 30.0  # matches upstream (maxUseTime - useTimeLeft) / 30.0

# Potion liquid colour: 1.21.4+ expresses it as a tint source; this is vanilla's default
POTION_DEFAULT_COLOR = -13083194


def to_model_ref(ns: str, path: str) -> dict:
    """'item/apple' -> {'type': 'minecraft:model', 'model': 'minecraft:item/apple'}"""
    ref = path if ":" in path else f"{ns}:{path}"
    return {"type": "minecraft:model", "model": ref}


def split_predicate(pred: dict) -> tuple[float, dict] | None:
    """Split into the numeric and boolean predicates; anything else returns None."""
    numeric = None
    boolean = {}
    for k, v in pred.items():
        if k in NUMERIC_KEYS:
            numeric = float(v)
        elif k in BOOLEAN_KEYS:
            boolean[k] = v
        else:
            return None  # mixed with other predicates (custom_model_data etc.): leave alone
    if numeric is None:
        return None
    return numeric, boolean


def build_definition(ns: str, item: str, entries: list[tuple[float, str]], tinted: bool) -> dict:
    """Build the contents of items/<item>.json."""
    base_ref = {"type": "minecraft:model", "model": f"{ns}:item/{item}"}

    def frame(model_path: str) -> dict:
        ref = to_model_ref(ns, model_path)
        if tinted:
            ref["tints"] = [{"type": "minecraft:potion", "default": POTION_DEFAULT_COLOR}]
        return ref

    on_true = {
        "type": "minecraft:range_dispatch",
        "property": "minecraft:use_duration",
        "scale": round(SCALE, 7),
        "entries": [
            {"threshold": threshold, "model": frame(model_path)}
            for threshold, model_path in sorted(entries, key=lambda e: e[0])
        ],
        "fallback": frame(f"item/{item}"),
    }

    return {
        "model": {
            "type": "minecraft:condition",
            "property": "minecraft:using_item",
            "on_true": on_true,
            "on_false": frame(f"item/{item}"),
        }
    }


def process_tree(src_root: Path, dst_root: Path) -> dict:
    stats = {"definitions": 0, "rewritten_models": 0, "copied": 0, "skipped_mixed": 0}

    if dst_root.exists():
        shutil.rmtree(dst_root)
    shutil.copytree(src_root, dst_root)

    for model_file in sorted(dst_root.glob("assets/*/models/item/*.json")):
        ns = model_file.parts[-4]  # assets/<ns>/models/item/x.json
        item = model_file.stem
        try:
            data = json.loads(model_file.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            print(f"[warn] skipping unparsable model {model_file}: {exc}", file=sys.stderr)
            continue

        overrides = data.get("overrides")
        if not overrides:
            stats["copied"] += 1
            continue

        entries: list[tuple[float, str]] = []
        mixed = False
        for entry in overrides:
            parsed = split_predicate(entry.get("predicate", {}))
            if parsed is None:
                mixed = True
                break
            numeric, _boolean = parsed
            entries.append((numeric, entry["model"]))

        if mixed or not entries:
            stats["skipped_mixed"] += 1
            continue

        tinted = "potion" in item or any("potion_overlay" in m for _, m in entries)

        # 1) strip overrides from the original model, leaving a plain model
        base_model = {k: v for k, v in data.items() if k != "overrides"}
        model_file.write_text(json.dumps(base_model, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        stats["rewritten_models"] += 1

        # 2) emit the item model definition
        definition = build_definition(ns, item, entries, tinted)
        items_dir = dst_root / "assets" / ns / "items"
        items_dir.mkdir(parents=True, exist_ok=True)
        (items_dir / f"{item}.json").write_text(
            json.dumps(definition, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        stats["definitions"] += 1
        if tinted:
            print(f"[tint] {ns}:{item} gets a potion tint source")

    return stats


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True, help="pre-1.21.4 resource root (contains assets/)")
    ap.add_argument("--dst", required=True, help="output directory (will be cleared)")
    args = ap.parse_args()

    src, dst = Path(args.src), Path(args.dst)
    if not (src / "assets").is_dir():
        print(f"[error] no assets/ under {src}", file=sys.stderr)
        return 2

    stats = process_tree(src, dst)
    print(
        f"done: {stats['definitions']} definitions, {stats['rewritten_models']} models rewritten, "
        f"{stats['copied']} copied, {stats['skipped_mixed']} skipped (mixed predicates)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
