#!/usr/bin/env python3
import argparse
from pathlib import Path

from utils import ensure_dir, load_json, save_json, save_text


def build_panel_prompt(plan: dict, character_lock: dict, panel: dict) -> str:
    style = plan["page_style"]["global_style_prompt"]
    performance_block = (
        "Default dramatic staging for this panel: "
        f"expression intensity {panel.get('expression_intensity', 'high')}, "
        f"motion intensity {panel.get('motion_intensity', 'high')}, "
        f"camera energy {panel.get('camera_energy', 'high')}. "
        f"{panel.get('performance_direction', '')} "
        "Use more expressive facial acting, stronger hand gestures, clearer body language, more forceful silhouettes, "
        "and more exaggerated cinematic posing than a neutral illustration. "
        "Avoid flat staging, avoid restrained expressions, and avoid static character acting. "
    )
    text_block = ""
    if plan["page_style"].get("text"):
        dialogue = panel.get("dialogue", [])
        dialogue_text = " | ".join(dialogue) if dialogue else "none"
        text_block = (
            "Include readable comic text in this panel with elegant placement and strong dramatic rhythm. "
            f"Narration/caption: {panel.get('narration', '')}. "
            f"Dialogue lines: {dialogue_text}. "
            "Use the supplied wording faithfully and preserve the original emotional emphasis and punctuation whenever possible. "
            "Prefer fewer, cleaner speech bubbles and caption boxes instead of paraphrasing or cluttering the panel. "
        )
    return (
        f"{style}. "
        f"Keep the same protagonist in every panel: "
        f"{character_lock['appearance_lock']}, "
        f"{character_lock['outfit_lock']}, "
        f"{character_lock['prop_lock']}. "
        f"{performance_block}"
        f"{text_block}"
        f"{panel['prompt']} "
        "No duplicate protagonist, no extra characters unless required by the story, "
        "no logo, no watermark."
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate a prompt and metadata for one comic panel.")
    parser.add_argument("--plan", type=Path, required=True, help="Path to plan.json")
    parser.add_argument("--panel", type=int, required=True, choices=[1, 2, 3, 4], help="Panel id")
    parser.add_argument("--attempt", type=int, default=1, help="Attempt number for this panel.")
    args = parser.parse_args()

    plan = load_json(args.plan)
    run_dir = args.plan.parent
    character_lock = load_json(run_dir / "character-lock.json")
    panel = next(item for item in plan["panels"] if item["id"] == args.panel)

    panel_dir = ensure_dir(run_dir / "panels" / f"panel-{args.panel}")
    prompt = build_panel_prompt(plan, character_lock, panel)
    metadata = {
        "schema_version": "1.0",
        "run_id": plan["run_id"],
        "panel_id": args.panel,
        "attempt": args.attempt,
        "purpose": panel["purpose"],
        "shot": panel["shot"],
        "narration": panel.get("narration", ""),
        "dialogue": panel.get("dialogue", []),
        "expression_intensity": panel.get("expression_intensity", "high"),
        "motion_intensity": panel.get("motion_intensity", "high"),
        "camera_energy": panel.get("camera_energy", "high"),
        "performance_direction": panel.get("performance_direction", ""),
        "render_backend": "codex-image2",
        "review_status": "draft",
        "prompt_file": "prompt.txt",
        "expected_image": f"panel-{args.panel}-attempt-{args.attempt}.png",
    }

    save_text(panel_dir / "prompt.txt", prompt)
    save_json(panel_dir / "metadata.json", metadata)
    print(panel_dir / "prompt.txt")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
