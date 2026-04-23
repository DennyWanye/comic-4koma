---
name: comic-4koma
description: Generate 4-panel manga or comic pages with a stable protagonist, panel-by-panel prompts, character locking, and final 2x2 page assembly. Use when Codex needs to turn a short story, scene idea, or concept into a four-panel comic, especially for full-color manga pages, consistent character design across panels, selective single-panel reruns, or final page composition with Codex image2 as the image generation backend.
---

# Comic 4koma

Generate a four-panel comic as a small pipeline instead of a one-shot page prompt. Preserve character identity, keep reruns local to a panel when possible, and treat `Codex image2` as the fixed rendering backend.

Important boundary:

- `Codex image2` is a Codex-native image generation capability.
- The scripts in this skill do not replace that native rendering capability.
- Use the scripts to prepare prompts, track artifacts, and assemble pages.
- Use Codex itself to generate the actual images from the prompt files.

## Workflow

### 1. Create a run plan

Run:

```bash
python scripts/plan_4koma.py --input "your story or comic idea"
```

This creates a per-run folder under `outputs/runs/<run_id>/` and writes `plan.json`.

If the user already gave a clear protagonist, title, or style, pass those explicitly:

```bash
python scripts/plan_4koma.py \
  --input "A ruined city warrior fights a giant monster and survives." \
  --title "Ruins Duel" \
  --hero-name "Kael"
```

Read `references/panel_schema.json` if you need the exact planning contract.
Read `references/native-image2-playbook.md` before native rendering if the run depends on strong panel-to-panel identity consistency.
If the user wants strong fidelity to the source text, provide `--panel-texts-file` with exact narration and dialogue for all four panels instead of relying on generic defaults.

### 2. Lock the character

Run:

```bash
python scripts/gen_character_sheet.py --plan outputs/runs/<run_id>/plan.json
```

This writes:

- `character-lock.json`
- `character-sheet-prompt.txt`

Use both for reruns. Do not rely on prose memory alone.

### 3. Build panel prompts

Run one panel at a time:

```bash
python scripts/gen_panel.py --plan outputs/runs/<run_id>/plan.json --panel 1
python scripts/gen_panel.py --plan outputs/runs/<run_id>/plan.json --panel 2
python scripts/gen_panel.py --plan outputs/runs/<run_id>/plan.json --panel 3
python scripts/gen_panel.py --plan outputs/runs/<run_id>/plan.json --panel 4
```

Each panel directory receives:

- `prompt.txt`
- `metadata.json`

Each planned panel now also carries:

- `narration`
- `dialogue`
- `expression_intensity`
- `motion_intensity`
- `camera_energy`
- `performance_direction`

### 4. Render with Codex image2

`Codex image2` is the required backend, and this render step is performed by Codex natively, not by a local Python script.

Use the prompt files produced by the scripts and ask Codex to generate:

- one character sheet from `character-sheet-prompt.txt`
- one panel image per `panels/panel-*/prompt.txt`

Save each generated image into the matching run directory.

Read `scripts/render_with_image2.py` as a bookkeeping boundary, not a rendering client. Its job is to record:

- which image file was produced
- which attempt it belongs to
- what review status it currently has

Do not let the bookkeeping step rewrite the story plan or page assembly rules.

### 5. Assemble the page

After the four panel images exist and have been recorded in panel metadata, run:

```bash
python scripts/assemble_page.py --run-dir outputs/runs/<run_id>
```

This writes:

- `assembled-page.png`
- `contact-sheet.png`
- `manifest.json`

## Execution Template

Use this execution order when the skill is active:

1. Run `plan_4koma.py` to create `plan.json`.
2. Read `plan.json` and confirm the 4-beat arc is coherent.
3. Run `gen_character_sheet.py` to create the character lock artifacts.
4. Use Codex native image generation to create the character sheet from `character-sheet-prompt.txt`.
5. Save the generated character image as `character-sheet.png` inside the run directory.
6. Run `gen_panel.py` separately for panels 1 through 4.
7. For each panel:
   - read `panels/panel-<n>/prompt.txt`
   - use Codex native image generation to produce exactly one panel image
   - save the image into that same panel directory using the expected attempt filename
   - run `render_with_image2.py` to register the image path and review status
8. After all four panels are present and approved enough to assemble, run `assemble_page.py`.
9. Review `assembled-page.png`, `contact-sheet.png`, and `manifest.json` together before calling the run complete.

## Native Image2 Usage Pattern

When using Codex native image generation during this skill:

- treat each generated image as a run artifact, not a disposable preview
- save it into the run directory immediately
- keep one character sheet and one image per panel attempt
- preserve failed or superseded attempts instead of overwriting them blindly

For character generation:

- use only `character-sheet-prompt.txt`
- generate one reference image
- save it as `character-sheet.png`

For panel generation:

- use only the relevant `panels/panel-<n>/prompt.txt`
- generate one image for that panel attempt
- save it as `panel-<n>-attempt-<k>.png`

Do not regenerate all four panels just because one panel failed.

## Rerun Template

When only one panel needs regeneration:

1. Keep the existing run directory.
2. Increment the attempt number when regenerating the prompt metadata:

```bash
python scripts/gen_panel.py --plan outputs/runs/<run_id>/plan.json --panel 3 --attempt 2
```

3. Use Codex native image generation on the updated `prompt.txt`.
4. Save the new image as `panel-3-attempt-2.png` in the same panel directory.
5. Register it:

```bash
python scripts/render_with_image2.py \
  --metadata outputs/runs/<run_id>/panels/panel-3/metadata.json \
  --image-path /absolute/path/to/outputs/runs/<run_id>/panels/panel-3/panel-3-attempt-2.png \
  --review-status approved
```

6. Re-run page assembly.

Only rerun the character sheet when the drift problem is systematic across multiple panels.

## Example End-To-End Session

Example idea:

- "A lone warrior in a ruined city encounters a giant monster, barely survives the attack, counterattacks, and stands over the aftermath."

Suggested execution:

```bash
python scripts/plan_4koma.py \
  --input "A lone warrior in a ruined city encounters a giant monster, barely survives the attack, counterattacks, and stands over the aftermath." \
  --title "Ruins Duel" \
  --hero-name "Kael"
```

Then:

```bash
python scripts/gen_character_sheet.py --plan outputs/runs/<run_id>/plan.json
python scripts/gen_panel.py --plan outputs/runs/<run_id>/plan.json --panel 1
python scripts/gen_panel.py --plan outputs/runs/<run_id>/plan.json --panel 2
python scripts/gen_panel.py --plan outputs/runs/<run_id>/plan.json --panel 3
python scripts/gen_panel.py --plan outputs/runs/<run_id>/plan.json --panel 4
```

Then use Codex native image generation five times:

- once for `character-sheet-prompt.txt`
- once for each panel `prompt.txt`

Then register the four panel outputs and assemble the page:

```bash
python scripts/render_with_image2.py --metadata outputs/runs/<run_id>/panels/panel-1/metadata.json --image-path /absolute/path/to/panel-1-attempt-1.png --review-status approved
python scripts/render_with_image2.py --metadata outputs/runs/<run_id>/panels/panel-2/metadata.json --image-path /absolute/path/to/panel-2-attempt-1.png --review-status approved
python scripts/render_with_image2.py --metadata outputs/runs/<run_id>/panels/panel-3/metadata.json --image-path /absolute/path/to/panel-3-attempt-1.png --review-status approved
python scripts/render_with_image2.py --metadata outputs/runs/<run_id>/panels/panel-4/metadata.json --image-path /absolute/path/to/panel-4-attempt-1.png --review-status approved
python scripts/assemble_page.py --run-dir outputs/runs/<run_id>
```

## Operating Rules

- Generate panels individually by default.
- Keep one protagonist consistent across all four panels.
- Default to a clean 2x2 layout.
- Default to full-color manga styling unless the user explicitly asks for black-and-white.
- Default to short narration and dialogue in each panel unless the user explicitly wants a silent comic.
- Default to heightened dramatic staging: stronger expressions, bigger gestures, more active poses, and clearer emotional peaks.
- If a panel fails, rerun only that panel when possible.
- Preserve prior attempts instead of overwriting the only known-good output.
- Keep all artifacts inside the skill directory.
- Prefer absolute image paths when registering rendered outputs.
- Keep prompts and registered image files in the same run tree.

## Review Gate

Before calling a page complete, verify:

- exactly four panels exist
- the protagonist is visually consistent across panels
- the page reads clearly from setup to resolution
- dialogue and narration are readable and not overcrowded
- the acting is expressive enough to read instantly at a glance
- there is no unwanted watermark or logo
- anatomy is acceptable
- the manifest points to the exact images used for final assembly

Use these review statuses in panel metadata and run manifests:

- `draft`
- `needs-rerun`
- `approved`

## Resources

### `scripts/`

- `plan_4koma.py`: create a normalized four-panel plan
- `gen_character_sheet.py`: derive the character lock artifact and prompt
- `gen_panel.py`: create one panel prompt and metadata
- `render_with_image2.py`: record the result of a native `Codex image2` render
- `assemble_page.py`: assemble four panel images into the final page
- `utils.py`: shared helpers

### `templates/`

- `story_to_4panel.md`: beat mapping for setup, conflict, climax, resolution
- `character_consistency.md`: fields that must stay locked
- `manga_bw_style.md`: reusable full-color manga style language

### `references/`

- `panel_schema.json`: planning schema
- `run_manifest_schema.json`: run manifest schema
- `prompt_checklist.md`: pre-render prompt checks
- `failure_modes.md`: rerun and rejection guidance
- `native-image2-playbook.md`: native rendering guidance for consistency, reruns, and review
