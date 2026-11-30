#!/usr/bin/env python3
"""Merge the per-loader jars into one universal jar.

Precondition: the entrypoint classes of each loader never reference each other. Fabric only
loads the class named in fabric.mod.json, NeoForge only the @Mod class, Forge likewise. The
shared common classes contain no Minecraft types, so both bytecode copies behave identically.

Usage:
  python tools/merge_jars.py --fabric fabric/build/libs/x.jar \
                             --neoforge neoforge/build/libs/y.jar \
                             --forge forge/build/libs/z.jar \
                             --out dist/EatingAnimation-Unite-universal.jar \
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
    ap.add_argument("--forge", help="optional Forge 1.21.1 artifact (third loader)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--version", default="2.0.0+1.21.1")
    args = ap.parse_args()

    fabric, neoforge, out = Path(args.fabric), Path(args.neoforge), Path(args.out)
    jars = [fabric, neoforge]
    if args.forge:
        jars.append(Path(args.forge))
    for p in jars:
        if not p.is_file():
            print(f"[error] missing {p}", file=sys.stderr)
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
            "Implementation-Title: Eating Animation Unite\r\n"
            f"Implementation-Version: {args.version}\r\n"
            "Created-By: eating-animation-unite\r\n\r\n"
        )
        dst.writestr("META-INF/MANIFEST.MF", manifest)

    size = out.stat().st_size / 1024
    print(f"merged: {out}  ({size:.0f} KB, {written} entries)")

    has_fabric = "fabric.mod.json" in seen
    has_neoforge = "META-INF/neoforge.mods.toml" in seen
    has_forge = "META-INF/mods.toml" in seen
    print(f"  fabric.mod.json: {has_fabric}")
    print(f"  META-INF/neoforge.mods.toml: {has_neoforge}")
    print(f"  META-INF/mods.toml: {has_forge}")
    if not (has_fabric and has_neoforge):
        print("[error] metadata missing for at least one loader", file=sys.stderr)
        return 1

    if conflicts:
        print(f"\n[warn] {len(conflicts)} path(s) exist in more than one jar with different bytes "
              f"(first copy kept):")
        for c in conflicts[:20]:
            print("  - " + c)
        print("  A shared class here means the copies compiled differently; check whether "
              "common/ references Minecraft types.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
