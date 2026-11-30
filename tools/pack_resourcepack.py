#!/usr/bin/env python3
"""把 1.21.4+ 资源树打成一个可直接测试的资源包 zip。

B 线（1.21.4 – 26.3）没有任何 Java 代码，所以不用等 Gradle：把它丢进
.minecraft/resourcepacks/ 就能开游戏验证动画。

主 assets/ 与内置兼容包 resourcepacks/supporteatinganimation/assets/ 会合并成一个包，
同名文件以主 assets 为准。

用法：
  python tools/pack_resourcepack.py --src out/1.21.4/resources \
                                    --out out/EatingAnimation-Unite-1.21.4plus.zip
"""

from __future__ import annotations

import argparse
import json
import zipfile
from pathlib import Path

PACK_FORMAT = 46          # 1.21.4 的资源包格式
SUPPORTED_MAX = 999       # 往上放行，覆盖 26.x

DESCRIPTION = "§c§lEating Animation Unite §r§7(1.21.4+)"


def asset_roots(src: Path) -> list[Path]:
    roots = []
    if (src / "assets").is_dir():
        roots.append(src / "assets")
    for pack in sorted((src / "resourcepacks").glob("*/assets")) if (src / "resourcepacks").is_dir() else []:
        roots.append(pack)
    return roots


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--pack-format", type=int, default=PACK_FORMAT)
    args = ap.parse_args()

    src, out = Path(args.src), Path(args.out)
    roots = asset_roots(src)
    if not roots:
        print(f"[error] {src} 下没有 assets/")
        return 2

    out.parent.mkdir(parents=True, exist_ok=True)
    written: set[str] = set()
    count = 0
    skipped = 0

    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zf:
        meta = {
            "pack": {
                "pack_format": args.pack_format,
                "supported_formats": [args.pack_format, SUPPORTED_MAX],
                "description": DESCRIPTION,
            }
        }
        zf.writestr("pack.mcmeta", json.dumps(meta, ensure_ascii=False, indent=2))

        for root in roots:
            for path in sorted(root.rglob("*")):
                if not path.is_file():
                    continue
                rel = "assets/" + path.relative_to(root).as_posix()
                if rel in written:
                    skipped += 1
                    continue
                zf.write(path, rel)
                written.add(rel)
                count += 1

    size = out.stat().st_size / 1024
    print(f"完成：{out}  ({size:.0f} KB, {count} 个文件, 跳过重名 {skipped} 个)")
    print(f"pack_format={args.pack_format}, supported_formats=[{args.pack_format}, {SUPPORTED_MAX}]")
    print("\n测试方式：把这个 zip 放进 .minecraft/resourcepacks/，进游戏启用，")
    print("然后吃个苹果，看快捷栏图标三帧变化。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
