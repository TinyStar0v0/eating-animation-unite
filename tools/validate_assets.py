#!/usr/bin/env python3
"""校验生成结果：模型引用是否存在、阈值是否升序、旧的 overrides 是否清干净。

用法：python tools/validate_assets.py --root out/1.21.4/resources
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
            if key in node and isinstance(node[key], (dict,)):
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
                errors.append(f"{definition_file.relative_to(root)}: 引用了不存在的模型 {ref}")

        # 阈值必须升序，否则 range_dispatch 选不中后面的档
        stack = [data.get("model")]
        while stack:
            node = stack.pop()
            if isinstance(node, dict):
                if node.get("type") == "minecraft:range_dispatch":
                    thresholds = [e.get("threshold") for e in node.get("entries", [])]
                    if thresholds != sorted(thresholds):
                        errors.append(f"{definition_file.relative_to(root)}: 阈值未按升序排列 {thresholds}")
                for key in ("on_true", "on_false", "fallback", "model"):
                    if isinstance(node.get(key), dict):
                        stack.append(node[key])
                stack.extend(e.get("model") for e in node.get("entries", []) or [])

    leftovers = [
        p for p in root.glob("assets/*/models/item/*.json")
        if '"overrides"' in p.read_text(encoding="utf-8")
    ]
    for path in leftovers:
        errors.append(f"{path.relative_to(root)}: 仍残留 overrides 字段（1.21.4+ 会报未知字段）")

    print(f"定义文件 {definitions} 个，模型引用 {refs} 处，残留 overrides {len(leftovers)} 个")
    if errors:
        print(f"\n发现 {len(errors)} 个问题：", file=sys.stderr)
        for err in errors[:40]:
            print("  - " + err, file=sys.stderr)
        return 1
    print("校验通过")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
