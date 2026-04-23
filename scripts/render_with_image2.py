#!/usr/bin/env python3
"""
Record the output of a Codex-native image2 render.

This script does not call Codex image2 directly.
Its job is to register the image file produced by Codex and update panel metadata.
"""
import argparse
from pathlib import Path

from utils import load_json, save_json


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Record a rendered image path and review status for a panel after Codex image2 generates it."
    )
    parser.add_argument("--metadata", type=Path, required=True, help="Path to metadata.json for a panel.")
    parser.add_argument("--image-path", type=Path, required=True, help="Path to the rendered image file.")
    parser.add_argument("--review-status", default="draft", choices=["draft", "needs-rerun", "approved"])
    args = parser.parse_args()

    metadata = load_json(args.metadata)
    metadata["image_path"] = str(args.image_path)
    metadata["review_status"] = args.review_status
    metadata["render_recorded_via"] = "codex-image2"
    save_json(args.metadata, metadata)
    print(args.metadata)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
