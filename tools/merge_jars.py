#!/usr/bin/env python3
"""把 Fabric 产物和 NeoForge 产物合并成一个 universal jar。

前提：两边入口类互不引用——Fabric 只加载 fabric.mod.json 声明的类，
NeoForge 只加载 @Mod 标注的类。共享类（common）不含任何 MC 类型，字节码一致。

用法：
  python tools/merge_jars.py --fabric fabric/build/libs/xxx.jar \
                             --neoforge neoforge/build/libs/xxx.jar \
                             --out dist/EatingAnimation-universal.jar \
                             --version 2.0.0+1.21.1
"""

from __future__ import annotations

import argparse
import hashlib
import sys
import zipfile
from pathlib import Path

SKIP = {"META-INF/MANIFEST.MF"}


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()[:12]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--fabric", required=True)
    ap.add_argument("--neoforge", required=True)
    ap.add_argument("--forge", help="可选的 Forge 1.21.1 产物（第三个加载器）")
    ap.add_argument("--out", required=True)
    ap.add_argument("--version", default="2.0.0+1.21.1")
    args = ap.parse_args()

    fabric, neoforge, out = Path(args.fabric), Path(args.neoforge), Path(args.out)
    jars = [fabric, neoforge]
    if args.forge:
        jars.append(Path(args.forge))
    for p in jars:
        if not p.is_file():
            print(f"[error] 找不到 {p}", file=sys.stderr)
            return 2

    out.parent.mkdir(parents=True, exist_ok=True)
    seen: dict[str, str] = {}
    conflicts: list[str] = []
    written = 0

    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as dst:
        for jar in jars:
            with zipfile.ZipFile(jar) as src:
                for entry in src.infolist():
                    if entry.is_dir() or entry.filename in SKIP:
                        continue
                    data = src.read(entry.filename)
                    h = digest(data)
                    if entry.filename in seen:
                        if seen[entry.filename] != h:
                            conflicts.append(f"{entry.filename} ({jar.name})")
                        continue
                    seen[entry.filename] = h
                    dst.writestr(entry.filename, data)
                    written += 1

        manifest = (
            "Manifest-Version: 1.0\r\n"
            "Implementation-Title: Eating Animation\r\n"
            f"Implementation-Version: {args.version}\r\n"
            "Created-By: eating-animation-multiloader\r\n\r\n"
        )
        dst.writestr("META-INF/MANIFEST.MF", manifest)

    size = out.stat().st_size / 1024
    print(f"合并完成：{out}  ({size:.0f} KB, {written} 个条目)")

    has_fabric = "fabric.mod.json" in seen
    has_neoforge = "META-INF/neoforge.mods.toml" in seen
    print(f"  含 fabric.mod.json: {has_fabric}")
    print(f"  含 neoforge.mods.toml: {has_neoforge}")
    if not (has_fabric and has_neoforge):
        print("[error] 缺一侧的元数据，这个 jar 只有一个加载器能认", file=sys.stderr)
        return 1

    if conflicts:
        print(f"\n[warn] {len(conflicts)} 个同名但内容不同的条目（已保留先出现的）：")
        for c in conflicts[:20]:
            print("  - " + c)
        print("  如果是共享类，说明两边编译进了不同字节码，需要查 common 是否引用了 MC 类型。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
