#!/usr/bin/env python3
"""Pack the 1.21.4+ asset tree into a resource pack zip that can be tested immediately.

The 1.21.4+ line has no Java at all, so no Gradle round-trip is needed: drop the zip into
.minecraft/resourcepacks/ and the animation works.

The main assets/ tree and the bundled compat pack's assets/ are merged into one pack;
on a name clash the main tree wins.

Usage:
  python tools/pack_resourcepack.py --src out/1.21.4/resources \
                                    --out out/EatingAnimation-Unite-1.21.4plus.zip
"""

from __future__ import annotations

import argparse
import json
import zipfile
from pathlib import Path

PACK_FORMAT = 46          # resource pack format for 1.21.4
SUPPORTED_MAX = 999       # keep accepting newer formats, covers 26.x

DESCRIPTION = "§c§lEating Animation Unite §r§7(1.21.4+)"


def asset_roots(src: Path) -> list[Path]:
    roots = []
    if (src / "assets").is_dir():
        roots.append(src / "assets")
    pack_dir = src / "resourcepacks"
    if pack_dir.is_dir():
        for pack in sorted(pack_dir.glob("*/assets")):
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
        print(f"[error] no assets/ under {src}")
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
    print(f"done: {out}  ({size:.0f} KB, {count} files, {skipped} duplicates skipped)")
    print(f"pack_format={args.pack_format}, supported_formats=[{args.pack_format}, {SUPPORTED_MAX}]")
    print("\nTo test: put the zip in .minecraft/resourcepacks/, enable it, eat an apple")
    print("and watch the hotbar icon.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
