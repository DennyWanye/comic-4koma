#!/usr/bin/env python3
import argparse
from pathlib import Path

from utils import load_json, save_json, save_text


def build_character_prompt(plan: dict) -> str:
    character = plan["character"]
    style = plan["page_style"]["global_style_prompt"]
    return (
        f"{style}, full character reference sheet, single character only, "
        f"name: {character['name']}, {character['appearance_lock']}, "
        f"{character['outfit_lock']}, {character['prop_lock']}, "
        "clear silhouette, neutral pose, clean reference presentation, no duplicate character"
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Create character lock artifacts from a comic plan.")
    parser.add_argument("--plan", type=Path, required=True, help="Path to plan.json")
    args = parser.parse_args()

    plan = load_json(args.plan)
    run_dir = args.plan.parent
    prompt = build_character_prompt(plan)

    lock = {
        "schema_version": "1.0",
        "run_id": plan["run_id"],
        "character_name": plan["character"]["name"],
        "appearance_lock": plan["character"]["appearance_lock"],
        "outfit_lock": plan["character"]["outfit_lock"],
        "prop_lock": plan["character"]["prop_lock"],
        "render_backend": "codex-image2",
        "character_sheet_prompt_file": str((run_dir / "character-sheet-prompt.txt").name),
        "character_sheet_image": "character-sheet.png",
    }

    save_json(run_dir / "character-lock.json", lock)
    save_text(run_dir / "character-sheet-prompt.txt", prompt)
    print(run_dir / "character-lock.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

