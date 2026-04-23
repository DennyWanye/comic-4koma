#!/usr/bin/env python3
import argparse
import json
import re
from pathlib import Path

from utils import build_global_style, ensure_dir, first_sentence, infer_title, make_run_id, save_json


def has_cjk(text: str) -> bool:
    return bool(re.search(r"[\u4e00-\u9fff]", text))


def build_panel_texts(hero_name: str, chinese: bool) -> list[dict]:
    if chinese:
        return [
            {
                "narration": "新的舞台，新的故事开始了。",
                "dialogue": [f"{hero_name}：先看看这个世界给了我什么开局。"],
            },
            {
                "narration": "意外来得比剧情更快。",
                "dialogue": ["有人喊道：抓小偷！", f"{hero_name}：来活了。"],
            },
            {
                "narration": "英雄时刻，刚好降临。",
                "dialogue": ["柳如烟：谢谢你，真的帮大忙了。", f"{hero_name}：小事。"],
            },
            {
                "narration": "就在指尖相触之前，时间停住了。",
                "dialogue": [f"{hero_name}：等等……这是什么情况？"],
            },
        ]

    return [
        {
            "narration": "A new stage. A new story begins.",
            "dialogue": [f"{hero_name}: Let's see what kind of start this world gave me."],
        },
        {
            "narration": "Trouble arrives before the script can settle.",
            "dialogue": ["Someone: Stop that thief!", f"{hero_name}: Got it."],
        },
        {
            "narration": "The hero moment lands right on cue.",
            "dialogue": ["Liu Ruyan: Thank you, you saved me.", f"{hero_name}: It was nothing."],
        },
        {
            "narration": "Just before their hands meet, time freezes.",
            "dialogue": [f"{hero_name}: Wait... what is happening?"],
        },
    ]


def load_panel_texts(path: Path) -> list[dict]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, list) or len(payload) != 4:
        raise SystemExit("--panel-texts-file must contain a JSON array with exactly 4 panel entries.")

    normalized = []
    for idx, item in enumerate(payload, start=1):
        if not isinstance(item, dict):
            raise SystemExit(f"Panel text entry {idx} must be an object.")
        narration = str(item.get("narration", "")).strip()
        dialogue = item.get("dialogue", [])
        if not isinstance(dialogue, list):
            raise SystemExit(f"Panel text entry {idx} dialogue must be an array of strings.")
        normalized.append(
            {
                "narration": narration,
                "dialogue": [str(line).strip() for line in dialogue if str(line).strip()],
            }
        )
    return normalized


def build_plan(
    story: str,
    title: str | None,
    hero_name: str,
    appearance_lock: str,
    outfit_lock: str,
    prop_lock: str,
    style_hint: str,
    color_mode: str,
    panel_texts_override: list[dict] | None,
) -> dict:
    summary = first_sentence(story)
    resolved_title = title or infer_title(summary)
    global_style = build_global_style(style_hint, color_mode=color_mode)
    panel_texts = panel_texts_override or build_panel_texts(hero_name, has_cjk(story))

    panels = [
        {
            "id": 1,
            "purpose": "setup",
            "shot": "wide",
            "prompt": (
                f"Panel 1, setup. Introduce {hero_name} and the world. "
                f"Story context: {summary}. Use a clear establishing shot with strong depth and atmosphere."
            ),
            "narration": panel_texts[0]["narration"],
            "dialogue": panel_texts[0]["dialogue"],
            "expression_intensity": "high",
            "motion_intensity": "medium",
            "camera_energy": "medium",
            "performance_direction": (
                f"Push a theatrical entrance beat for {hero_name}: confident grin, expressive eyes, "
                "showy posture, slightly larger hand gestures, and a self-satisfied presence that reads instantly."
            ),
        },
        {
            "id": 2,
            "purpose": "conflict",
            "shot": "action",
            "prompt": (
                f"Panel 2, conflict. Escalate pressure on {hero_name}. "
                f"Story context: {summary}. Show danger, motion, and urgency."
            ),
            "narration": panel_texts[1]["narration"],
            "dialogue": panel_texts[1]["dialogue"],
            "expression_intensity": "high",
            "motion_intensity": "very high",
            "camera_energy": "high",
            "performance_direction": (
                f"Stage {hero_name} with explosive reaction speed: aggressive forward lean, wide dynamic limbs, "
                "clear urgency in the face, and a composition that feels like the action bursts out of the panel."
            ),
        },
        {
            "id": 3,
            "purpose": "climax",
            "shot": "dynamic",
            "prompt": (
                f"Panel 3, climax. Show {hero_name} making the decisive move. "
                f"Story context: {summary}. Push impact, focus, and emotional intensity."
            ),
            "narration": panel_texts[2]["narration"],
            "dialogue": panel_texts[2]["dialogue"],
            "expression_intensity": "very high",
            "motion_intensity": "very high",
            "camera_energy": "very high",
            "performance_direction": (
                f"Treat this as the hero shot for {hero_name}: exaggerated heroic body language, impactful pose, "
                "strong emotional contrast, visibly heightened crowd reaction, and glamorous first-impression staging."
            ),
        },
        {
            "id": 4,
            "purpose": "resolution",
            "shot": "medium wide",
            "prompt": (
                f"Panel 4, resolution. Show the aftermath around {hero_name}. "
                f"Story context: {summary}. Make the ending visually clear and emotionally resolved."
            ),
            "narration": panel_texts[3]["narration"],
            "dialogue": panel_texts[3]["dialogue"],
            "expression_intensity": "very high",
            "motion_intensity": "high",
            "camera_energy": "very high",
            "performance_direction": (
                f"Make the emotional turn oversized and memorable: freeze the whole world around {hero_name}, "
                "push shock into the eyes and mouth, keep the pose tense and suspended, and let the surreal stillness feel operatic."
            ),
        },
    ]

    return {
        "schema_version": "1.0",
        "run_id": make_run_id(),
        "generation_backend": "codex-image2",
        "title": resolved_title,
        "story_summary": summary,
        "character": {
            "name": hero_name,
            "appearance_lock": appearance_lock,
            "outfit_lock": outfit_lock,
            "prop_lock": prop_lock,
        },
        "page_style": {
            "layout": "2x2 clean grid",
            "color": "full color" if color_mode == "full-color" else "black and white",
            "text": True,
            "text_mode": "short-dialogue-and-caption",
            "global_style_prompt": global_style,
        },
        "panels": panels,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Create a normalized 4-panel comic plan.")
    parser.add_argument("--input", help="Story or concept text for the comic.")
    parser.add_argument("--input-file", type=Path, help="Optional file containing the story or concept text.")
    parser.add_argument("--title", help="Optional explicit page title.")
    parser.add_argument("--hero-name", default="the protagonist", help="Hero name to use in prompts.")
    parser.add_argument("--appearance-lock", default="same face, same hairstyle, same body proportions")
    parser.add_argument("--outfit-lock", default="same outfit in every panel")
    parser.add_argument("--prop-lock", default="same signature weapon or prop in every panel")
    parser.add_argument("--style-hint", default="", help="Additional style hint appended to the global style prompt.")
    parser.add_argument(
        "--panel-texts-file",
        type=Path,
        help="Optional JSON file with exact narration/dialogue for the 4 panels.",
    )
    parser.add_argument(
        "--color-mode",
        choices=["full-color", "black-and-white"],
        default="full-color",
        help="Page color mode. Defaults to full-color.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("outputs/runs"),
        help="Base directory for generated run artifacts.",
    )
    args = parser.parse_args()

    story = (args.input or "").strip()
    if args.input_file:
        story = args.input_file.read_text(encoding="utf-8").strip()
    if not story:
        raise SystemExit("Provide --input or --input-file.")
    panel_texts_override = load_panel_texts(args.panel_texts_file) if args.panel_texts_file else None

    plan = build_plan(
        story=story,
        title=args.title,
        hero_name=args.hero_name,
        appearance_lock=args.appearance_lock,
        outfit_lock=args.outfit_lock,
        prop_lock=args.prop_lock,
        style_hint=args.style_hint,
        color_mode=args.color_mode,
        panel_texts_override=panel_texts_override,
    )

    run_dir = ensure_dir(args.output_dir / plan["run_id"])
    plan_path = run_dir / "plan.json"
    save_json(plan_path, plan)
    print(plan_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
