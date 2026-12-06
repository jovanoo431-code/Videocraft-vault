#!/usr/bin/env python3
"""Safe disk hygiene script: removes scratch previews, heavy intermediates & legacy debug screenshot dumps."""
import argparse
import shutil
import sys
from pathlib import Path
from typing import List, Tuple

ENGINE_DIR = Path(__file__).resolve().parent
REPO_ROOT = ENGINE_DIR.parent

# Never delete top-level user source/reference videos unless explicitly prefixed as scratch
SCRATCH_PREFIXES = ("_tmp_", "onboard_", "smoke_")


def collect_targets(include_legacy_qc: bool = False) -> Tuple[List[Path], List[Path]]:
    files: List[Path] = []
    dirs: List[Path] = []

    # 1. Clean tmp/ scratch previews, audio extractions & intermediate grids while keeping source MP4s
    tmp_dir = REPO_ROOT / "tmp"
    if tmp_dir.exists():
        for p in tmp_dir.iterdir():
            if p.name.endswith(("_transcript.json", "_transcript.txt", "_cache.json", "_scout.tsv")):
                continue
            if p.is_dir():
                if p.name.startswith(("deconstruct_", "smoke_")):
                    dirs.append(p)
            else:
                if p.suffix.lower() in (".jpg", ".png", ".wav", ".mp3", ".log") or p.name.startswith(SCRATCH_PREFIXES):
                    files.append(p)

    # 2. Intermediate heavy render files in 05_PROJECTS/**/out/
    proj_root = REPO_ROOT / "05_PROJECTS"
    if proj_root.exists():
        for out_dir in proj_root.rglob("out"):
            if not out_dir.is_dir():
                continue
            for item in out_dir.iterdir():
                if item.is_file():
                    if item.name.startswith("final_"):
                        continue
                    if item.name.startswith(("_", "overlay_alpha", "base_cut")) or item.suffix.lower() in (".mov", ".wav", ".m4a", ".log"):
                        files.append(item)
                elif item.is_dir() and include_legacy_qc:
                    if item.name.startswith(("frames", "qc")):
                        dirs.append(item)

    return files, dirs


def path_size(p: Path) -> int:
    if p.is_file():
        return p.stat().st_size
    return sum(f.stat().st_size for f in p.rglob("*") if f.is_file())


def main() -> int:
    parser = argparse.ArgumentParser(description="Clean temporary media, previews, and optional legacy debug screenshot dumps.")
    parser.add_argument("--dry-run", action="store_true", help="Report reclaimable disk space without deleting files")
    parser.add_argument("--include-legacy-qc", action="store_true", help="Also delete legacy out/qc* and out/frames* screenshot folders")
    args = parser.parse_args()

    files, dirs = collect_targets(include_legacy_qc=args.include_legacy_qc)
    total_bytes = sum(path_size(f) for f in files) + sum(path_size(d) for d in dirs)

    if args.dry_run:
        print(f"DRY_RUN: {len(files)} file(s), {len(dirs)} dir(s), reclaimable={total_bytes / (1024*1024):.2f} MB")
        for d in dirs:
            print(f"  DIR : {d.relative_to(REPO_ROOT)}")
        for f in files[:25]:
            print(f"  FILE: {f.relative_to(REPO_ROOT)} ({f.stat().st_size / 1024:.1f} KB)")
        if len(files) > 25:
            print(f"  ... (+{len(files) - 25} more files)")
    else:
        for f in files:
            f.unlink(missing_ok=True)
        for d in dirs:
            shutil.rmtree(d, ignore_errors=True)
        print(f"CLEANED: removed {len(files)} file(s) and {len(dirs)} dir(s), freed {total_bytes / (1024*1024):.2f} MB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
