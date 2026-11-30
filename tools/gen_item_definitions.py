#!/usr/bin/env python3
"""生成 1.21.4+ 的物品模型定义（items/*.json）。

输入：1.21.3 及以前的资源根（assets/<ns>/models/item/*.json，含 overrides 谓词）。
输出：同一棵资源树，但
  - 每个含 eat/drink 谓词的物品，生成 assets/<ns>/items/<item>.json
  - 原 models/item/<item>.json 去掉 overrides（1.21.4 起该字段已移除）
  - 其余文件（贴图、逐帧模型、lang）原样复制

映射规则（对上游谓词语义的一一对应）：
  predicate.eating / drinking == 1        -> minecraft:condition / minecraft:using_item
  predicate.eat / drink = 0.35/0.70/0.90  -> minecraft:range_dispatch / minecraft:use_duration
  上游 eat = (maxUseTime - useTimeLeft) / 30.0 -> scale = 1/30，threshold 原样保留

用法：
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
SCALE = 1.0 / 30.0  # 与上游 (maxUseTime - useTimeLeft) / 30.0 对齐

# 药水液体颜色：1.21.4+ 用 tint source 表达，-13083194 是原版药水的默认色
POTION_DEFAULT_COLOR = -13083194


def to_model_ref(ns: str, path: str) -> dict:
    """'item/apple' -> {'type': 'minecraft:model', 'model': 'minecraft:item/apple'}"""
    ref = path if ":" in path else f"{ns}:{path}"
    return {"type": "minecraft:model", "model": ref}


def split_predicate(pred: dict) -> tuple[float, dict] | None:
    """拆出数值谓词与布尔谓词；不是本模组关心的一律返回 None。"""
    numeric = None
    boolean = {}
    for k, v in pred.items():
        if k in NUMERIC_KEYS:
            numeric = float(v)
        elif k in BOOLEAN_KEYS:
            boolean[k] = v
        else:
            return None  # 混入其它谓词（如 custom_model_data）的不动
    if numeric is None:
        return None
    return numeric, boolean


def build_definition(ns: str, item: str, entries: list[tuple[float, str]], tinted: bool) -> dict:
    """生成 items/<item>.json 的内容。"""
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
            print(f"[warn] 跳过无法解析的模型 {model_file}: {exc}", file=sys.stderr)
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

        # 1) 原模型去掉 overrides，成为纯模型
        base_model = {k: v for k, v in data.items() if k != "overrides"}
        model_file.write_text(json.dumps(base_model, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        stats["rewritten_models"] += 1

        # 2) 生成物品模型定义
        definition = build_definition(ns, item, entries, tinted)
        items_dir = dst_root / "assets" / ns / "items"
        items_dir.mkdir(parents=True, exist_ok=True)
        (items_dir / f"{item}.json").write_text(
            json.dumps(definition, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        stats["definitions"] += 1
        if tinted:
            print(f"[tint] {ns}:{item} 加上药水着色")

    return stats


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True, help="1.21.3 资源根（含 assets/）")
    ap.add_argument("--dst", required=True, help="输出目录（会被清空）")
    args = ap.parse_args()

    src, dst = Path(args.src), Path(args.dst)
    if not (src / "assets").is_dir():
        print(f"[error] {src} 下没有 assets/", file=sys.stderr)
        return 2

    stats = process_tree(src, dst)
    print(
        f"完成：定义 {stats['definitions']} 个，改写模型 {stats['rewritten_models']} 个，"
        f"原样复制 {stats['copied']} 个，跳过混合谓词 {stats['skipped_mixed']} 个"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
