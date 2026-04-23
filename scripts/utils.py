#!/usr/bin/env python3
import json
import re
from datetime import datetime, timezone
from pathlib import Path


def utc_timestamp() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")


def make_run_id(prefix: str = "run") -> str:
    return f"{prefix}-{utc_timestamp()}"


def slugify(text: str, fallback: str = "untitled") -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9]+", "-", text.strip().lower()).strip("-")
    return cleaned or fallback


def ensure_dir(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    return path


def save_json(path: Path, payload: dict) -> None:
    ensure_dir(path.parent)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def save_text(path: Path, text: str) -> None:
    ensure_dir(path.parent)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def infer_title(source: str) -> str:
    words = [w for w in re.split(r"\s+", source.strip()) if w]
    if not words:
        return "Untitled Four-Panel Comic"
    trimmed = " ".join(words[:6])
    return trimmed[:80].strip() or "Untitled Four-Panel Comic"


def first_sentence(text: str) -> str:
    parts = re.split(r"(?<=[.!?。！？])\s+", text.strip())
    return parts[0].strip() if parts and parts[0].strip() else text.strip()


def build_global_style(style_hint: str = "", color_mode: str = "full-color") -> str:
    if color_mode == "black-and-white":
        baseline = (
            "seinen manga page, black and white, monochrome, high contrast, "
            "heavy ink, cross hatching, screentone, cinematic composition, "
            "visual storytelling, clean 2x2 grid intent, no watermark, no logo"
        )
    else:
        baseline = (
            "seinen manga page, full color, vivid cinematic lighting, rich environmental color, "
            "clean color separation, high detail, cinematic composition, visual storytelling, "
            "clean 2x2 grid intent, no watermark, no logo"
        )
    return f"{baseline}, {style_hint}".strip(", ")
