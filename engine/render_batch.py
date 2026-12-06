#!/usr/bin/env python3
"""Batch offline queue renderer for multiple clips or Hook A/B variants (zero AI tokens)."""
import argparse
import json
import sys
from pathlib import Path
from typing import List

ENGINE_DIR = Path(__file__).resolve().parent
if str(ENGINE_DIR) not in sys.path:
    sys.path.insert(0, str(ENGINE_DIR))

from render_clip import render_clip  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Batch render multiple clips or A/B hook variants.")
    parser.add_argument("clips", nargs="+", help="One or more clip directories containing clip.json")
    parser.add_argument("--variants", help="Comma-separated hook variant IDs (reuses base_cut automatically)")
    parser.add_argument("--campaign-dir", help="Explicit campaign folder override")
    parser.add_argument("--allow-short", action="store_true")
    parser.add_argument("--update-tracker", action="store_true")
    args = parser.parse_args()

    variants: List[str] = [v.strip() for v in args.variants.split(",") if v.strip()] if args.variants else []
    results = []
    all_ok = True

    for clip_str in args.clips:
        clip_dir = Path(clip_str)
        if not variants:
            res = render_clip(clip_dir, allow_short=args.allow_short, campaign_dir_arg=args.campaign_dir, should_update_tracker=args.update_tracker)
            results.append(res)
            if res["verdict"] != "READY_FOR_WHOP":
                all_ok = False
        else:
            for i, var_id in enumerate(variants):
                is_first = i == 0
                is_last = i == len(variants) - 1
                res = render_clip(
                    clip_dir,
                    variant=var_id,
                    skip_base=not is_first,
                    keep_base=not is_last,
                    allow_short=args.allow_short,
                    campaign_dir_arg=args.campaign_dir,
                    should_update_tracker=args.update_tracker,
                )
                results.append(res)
                if res["verdict"] != "READY_FOR_WHOP":
                    all_ok = False

    print(json.dumps({"status": "pass" if all_ok else "fail", "rendered": len(results), "results": results}, indent=2))
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
