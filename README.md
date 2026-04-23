# comic-4koma

`comic-4koma` is a Codex skill for generating 4-panel comics with a stable protagonist, panel-by-panel planning, source-faithful narration/dialogue, dramatic staging, and final 2x2 page assembly.

![comic-4koma preview](examples/assets/chapter1-preview.png)

It is designed around a fixed rendering constraint:

- image generation is done with Codex native `image2`
- local scripts prepare prompts, record artifacts, and assemble the final page
- the skill favors panel-by-panel generation over one-shot full-page prompting

## Highlights

- Fixed backend contract: Codex native `image2`
- Source-faithful narration and dialogue support
- Stronger default manga acting and cinematic staging
- Single-panel rerun workflow
- Final 2x2 page assembly with manifest output

## Preview

The repository includes a sample preview generated from a chapter excerpt workflow:

- Preview image: [`examples/assets/chapter1-preview.png`](examples/assets/chapter1-preview.png)
- Example notes: [`examples/README.md`](examples/README.md)

## What It Does

- Converts a short story or scene into a structured 4-panel plan
- Locks character identity before panel rendering
- Supports exact source-text narration and dialogue via `--panel-texts-file`
- Defaults to stronger manga-style acting: bigger expressions, clearer poses, stronger cinematic staging
- Supports rerunning a single failed panel instead of regenerating the whole page
- Assembles approved panels into a final 2x2 page

## Quick Start

```bash
python scripts/plan_4koma.py \
  --input "A hero arrives, a thief runs, the hero intervenes, and time suddenly stops." \
  --title "Station Time Stop" \
  --hero-name "Xiao Jie"

python scripts/gen_character_sheet.py --plan outputs/runs/<run_id>/plan.json

python scripts/gen_panel.py --plan outputs/runs/<run_id>/plan.json --panel 1
python scripts/gen_panel.py --plan outputs/runs/<run_id>/plan.json --panel 2
python scripts/gen_panel.py --plan outputs/runs/<run_id>/plan.json --panel 3
python scripts/gen_panel.py --plan outputs/runs/<run_id>/plan.json --panel 4
```

Then render with Codex native `image2`, register the panel outputs, and assemble the final page:

```bash
python scripts/render_with_image2.py \
  --metadata outputs/runs/<run_id>/panels/panel-1/metadata.json \
  --image-path /absolute/path/to/panel-1-attempt-1.png \
  --review-status approved

python scripts/assemble_page.py --run-dir outputs/runs/<run_id>
```

## Directory Layout

```text
comic-4koma/
├── SKILL.md
├── README.md
├── .gitignore
├── agents/
│   └── openai.yaml
├── scripts/
│   ├── assemble_page.py
│   ├── gen_character_sheet.py
│   ├── gen_panel.py
│   ├── plan_4koma.py
│   ├── render_with_image2.py
│   └── utils.py
├── templates/
│   ├── character_consistency.md
│   ├── manga_bw_style.md
│   └── story_to_4panel.md
├── references/
│   ├── chapter1-faithful-panel-texts.json
│   ├── failure_modes.md
│   ├── native-image2-playbook.md
│   ├── panel_schema.json
│   ├── prompt_checklist.md
│   └── run_manifest_schema.json
└── outputs/
    ├── reviews/.gitkeep
    └── runs/.gitkeep
```

## Workflow

### 1. Create a run plan

```bash
python scripts/plan_4koma.py \
  --input "A hero arrives, a thief runs, the hero intervenes, and time suddenly stops." \
  --title "Station Time Stop" \
  --hero-name "Xiao Jie"
```

This writes `outputs/runs/<run_id>/plan.json`.

If you need source-faithful text, provide exact panel narration/dialogue:

```bash
python scripts/plan_4koma.py \
  --input-file /path/to/story.txt \
  --title "Source-Faithful Test" \
  --hero-name "Xiao Jie" \
  --panel-texts-file references/chapter1-faithful-panel-texts.json
```

### 2. Create the character lock

```bash
python scripts/gen_character_sheet.py --plan outputs/runs/<run_id>/plan.json
```

Artifacts:

- `character-lock.json`
- `character-sheet-prompt.txt`

### 3. Generate panel prompts

```bash
python scripts/gen_panel.py --plan outputs/runs/<run_id>/plan.json --panel 1
python scripts/gen_panel.py --plan outputs/runs/<run_id>/plan.json --panel 2
python scripts/gen_panel.py --plan outputs/runs/<run_id>/plan.json --panel 3
python scripts/gen_panel.py --plan outputs/runs/<run_id>/plan.json --panel 4
```

Each panel gets:

- `prompt.txt`
- `metadata.json`

### 4. Render with Codex native `image2`

The scripts do not call `image2` directly.

Use Codex native image generation with:

- `character-sheet-prompt.txt`
- each panel `prompt.txt`

Save outputs into the run tree.

### 5. Register rendered panel images

```bash
python scripts/render_with_image2.py \
  --metadata outputs/runs/<run_id>/panels/panel-1/metadata.json \
  --image-path /absolute/path/to/panel-1-attempt-1.png \
  --review-status approved
```

Repeat for all 4 panels.

### 6. Assemble the final page

```bash
python scripts/assemble_page.py --run-dir outputs/runs/<run_id>
```

Outputs:

- `assembled-page.png`
- `contact-sheet.png`
- `manifest.json`

## Design Principles

- Keep the protagonist visually stable across all panels
- Prefer panel-by-panel generation over one-shot page generation
- Preserve source wording when the user requests faithfulness
- Push dramatic acting by default: expressive faces, stronger gestures, clearer emotion peaks
- Treat `render_with_image2.py` as bookkeeping only, not a renderer

## Repository Notes

- `README.md` is the public entrypoint for GitHub visitors
- `SKILL.md` is the operational entrypoint for Codex
- `outputs/` is intentionally kept empty in git except for `.gitkeep`
- generated runs should stay local unless you intentionally add sample fixtures

## Important Limitation

This skill assumes Codex native `image2` is available in the execution environment. The local scripts prepare and track work, but they do not replace the native image generation capability.

## Verification

Minimum local verification:

```bash
python -m py_compile scripts/*.py
```

Recommended manual verification:

- confirm `plan.json` contains 4 panels
- confirm each panel has prompt, metadata, narration, and dialogue
- confirm panel prompts preserve character locks
- confirm final page assembly uses the exact approved panel outputs

## Suggested Repo Use

This skill works best as a standalone repository so it can be distributed independently without relying on files outside the skill directory.
