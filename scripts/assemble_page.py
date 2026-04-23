#!/usr/bin/env python3
import argparse
from pathlib import Path

from PIL import Image, ImageOps, ImageDraw

from utils import ensure_dir, load_json, save_json


def load_panel_image(path: Path, size: tuple[int, int]) -> Image.Image:
    image = Image.open(path).convert("RGB")
    fitted = ImageOps.fit(image, size, method=Image.Resampling.LANCZOS)
    return fitted


def build_contact_sheet(panel_paths: list[Path], size: tuple[int, int], output: Path) -> None:
    thumb_w, thumb_h = size
    contact = Image.new("RGB", (thumb_w * 2, thumb_h * 2), color=(255, 255, 255))
    draw = ImageDraw.Draw(contact)

    for idx, panel_path in enumerate(panel_paths):
        row, col = divmod(idx, 2)
        x, y = col * thumb_w, row * thumb_h
        panel = load_panel_image(panel_path, size)
        contact.paste(panel, (x, y))
        draw.rectangle([x, y, x + thumb_w - 1, y + thumb_h - 1], outline=(0, 0, 0), width=4)

    ensure_dir(output.parent)
    contact.save(output)


def build_page(panel_paths: list[Path], output: Path, panel_size: tuple[int, int], gutter: int, border: int) -> None:
    panel_w, panel_h = panel_size
    page_w = panel_w * 2 + gutter + border * 2
    page_h = panel_h * 2 + gutter + border * 2
    page = Image.new("RGB", (page_w, page_h), color=(255, 255, 255))

    for idx, panel_path in enumerate(panel_paths):
        row, col = divmod(idx, 2)
        x = border + col * (panel_w + gutter)
        y = border + row * (panel_h + gutter)
        page.paste(load_panel_image(panel_path, panel_size), (x, y))

    draw = ImageDraw.Draw(page)
    draw.rectangle([0, 0, page_w - 1, page_h - 1], outline=(0, 0, 0), width=border)
    ensure_dir(output.parent)
    page.save(output)


def main() -> int:
    parser = argparse.ArgumentParser(description="Assemble a 2x2 comic page from panel images.")
    parser.add_argument("--run-dir", type=Path, required=True, help="Run directory containing plan and panels.")
    parser.add_argument("--panel-width", type=int, default=1024)
    parser.add_argument("--panel-height", type=int, default=1024)
    parser.add_argument("--gutter", type=int, default=32)
    parser.add_argument("--border", type=int, default=24)
    args = parser.parse_args()

    plan = load_json(args.run_dir / "plan.json")
    panel_paths = []
    manifest_panels = []
    for panel_id in range(1, 5):
        metadata = load_json(args.run_dir / "panels" / f"panel-{panel_id}" / "metadata.json")
        image_path = metadata.get("image_path")
        if not image_path:
            raise SystemExit(f"Panel {panel_id} has no recorded image_path.")
        panel_paths.append(Path(image_path))
        manifest_panels.append(
            {
                "panel_id": panel_id,
                "image_path": image_path,
                "review_status": metadata.get("review_status", "draft"),
                "attempt": metadata.get("attempt", 1),
            }
        )

    assembled_path = args.run_dir / "assembled-page.png"
    contact_path = args.run_dir / "contact-sheet.png"
    panel_size = (args.panel_width, args.panel_height)

    build_page(panel_paths, assembled_path, panel_size, args.gutter, args.border)
    build_contact_sheet(panel_paths, (args.panel_width // 2, args.panel_height // 2), contact_path)

    manifest = {
        "schema_version": "1.0",
        "run_id": plan["run_id"],
        "generation_backend": "codex-image2",
        "title": plan["title"],
        "panels": manifest_panels,
        "assembled_page": str(assembled_path),
        "contact_sheet": str(contact_path),
        "review_result": "draft",
    }
    save_json(args.run_dir / "manifest.json", manifest)
    print(assembled_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
