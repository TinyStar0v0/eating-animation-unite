#!/usr/bin/env python3
"""Validate generated assets: model references resolve, thresholds ascend, overrides are gone.

Usage: python tools/validate_assets.py --root out/1.21.4/resources
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

MODEL_TYPES = {
    "minecraft:model",
    "minecraft:condition",
    "minecraft:range_dispatch",
    "minecraft:select",
    "minecraft:composite",
}


def resolve(root: Path, ref: str) -> Path | None:
    """'minecraft:item/apple' -> assets/minecraft/models/item/apple.json"""
    if ":" in ref:
        ns, path = ref.split(":", 1)
    else:
        ns, path = "minecraft", ref
    if not path.startswith("item/"):
        return None
    return root / "assets" / ns / "models" / f"{path}.json"


def walk(node, out: list[str]) -> None:
    if isinstance(node, dict):
        node_type = node.get("type")
        if node_type in MODEL_TYPES and isinstance(node.get("model"), str):
            out.append(node["model"])
        for key in ("on_true", "on_false", "fallback", "model"):
            if key in node and isinstance(node[key], dict):
                walk(node[key], out)
        for entry in node.get("entries", []) or []:
            walk(entry.get("model"), out)
    elif isinstance(node, list):
        for item in node:
            walk(item, out)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    args = ap.parse_args()
    root = Path(args.root)

    errors: list[str] = []
    definitions = 0
    refs = 0

    for definition_file in sorted(root.glob("assets/*/items/*.json")):
        definitions += 1
        data = json.loads(definition_file.read_text(encoding="utf-8"))
        found: list[str] = []
        walk(data.get("model"), found)
        refs += len(found)
        for ref in found:
            target = resolve(root, ref)
            if target is not None and not target.exists():
                errors.append(f"{definition_file.relative_to(root)}: references missing model {ref}")

        # thresholds must ascend, otherwise range_dispatch never reaches the later entries
        stack = [data.get("model")]
        while stack:
            node = stack.pop()
            if isinstance(node, dict):
                if node.get("type") == "minecraft:range_dispatch":
                    thresholds = [e.get("threshold") for e in node.get("entries", [])]
                    if thresholds != sorted(thresholds):
                        errors.append(f"{definition_file.relative_to(root)}: thresholds not ascending {thresholds}")
                for key in ("on_true", "on_false", "fallback", "model"):
                    if isinstance(node.get(key), dict):
                        stack.append(node[key])
                stack.extend(e.get("model") for e in node.get("entries", []) or [])

    leftovers = [
        p for p in root.glob("assets/*/models/item/*.json")
        if '"overrides"' in p.read_text(encoding="utf-8")
    ]
    for path in leftovers:
        errors.append(f"{path.relative_to(root)}: still has an overrides field (unknown field on 1.21.4+)")

    print(f"{definitions} definition files, {refs} model references, {len(leftovers)} leftover overrides")
    if errors:
        print(f"\n{len(errors)} problem(s) found:", file=sys.stderr)
        for err in errors[:40]:
            print("  - " + err, file=sys.stderr)
        return 1
    print("validation passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
