# Native Image2 Playbook

Use this guide when `comic-4koma` is active and Codex is about to generate images with its native image capability.

The purpose of this file is not to replace the run pipeline. It is to improve consistency and reduce avoidable reruns when using native image generation panel by panel.

## Core Principle

Do not treat four-panel generation as four unrelated image requests.

Treat it as one shared visual system with:

- one protagonist identity
- one page-level visual language
- one story arc
- four distinct but related beats

## Generation Order

Use this order unless the user has a strong reason to do otherwise:

1. character sheet
2. panel 1
3. panel 2
4. panel 3
5. panel 4

Why:

- the character sheet gives you a stable anchor
- panel 1 establishes environment and proportions
- panels 2 and 3 carry the highest action drift risk
- panel 4 should reflect the accumulated identity and aftermath cleanly

## Character Consistency Strategy

Before generating any panel, lock these five attributes mentally and textually:

- face structure
- hairstyle
- outfit silhouette
- body proportions
- signature weapon or prop

Do not vary these fields between panels unless the story explicitly requires a transformation.

When reading a panel prompt, actively check whether those five locks are still present. If they are weak, reinforce them before rendering.

## What To Preserve Across All Panels

Keep these stable at the page level:

- same protagonist
- same age impression
- same outfit family
- same weapon shape
- same page-level color treatment
- same overall realism/stylization level
- same acting language for the protagonist

Allow these to vary panel by panel:

- camera distance
- camera angle
- action intensity
- background composition
- emotional beat
- pose
- exaggeration level within the planned dramatic arc

## Prompt Handling Rules

When using the generated prompt files:

- start from the saved prompt file, not from memory
- avoid rewriting the whole prompt unless the panel truly failed
- if you must adjust, make the smallest useful change
- preserve the identity locks verbatim when possible

Good adjustments are narrow:

- strengthen face consistency
- strengthen shot type
- shorten or simplify text placement
- preserve original source wording while simplifying balloon layout
- remove extra figures
- fix anatomy
- reduce crop tightness

Bad adjustments are broad:

- rewriting the full scene from scratch
- changing the protagonist description mid-run
- changing the visual style halfway through the page

## Panel-Specific Guidance

### Character Sheet

Goal:

- create the cleanest possible identity anchor

Prefer:

- neutral pose
- clear silhouette
- readable clothing
- visible weapon or signature prop

Avoid:

- dramatic perspective
- heavy motion
- cluttered environment
- duplicated views unless explicitly needed

### Panel 1

Goal:

- establish the world and scale
- make the protagonist's personality immediately legible

Prefer:

- strong environment readability
- clear protagonist silhouette
- enough space to understand the scene

Common failure:

- making the panel too action-heavy too early

### Panel 2

Goal:

- escalate danger
- make the reaction feel explosive rather than merely descriptive

Prefer:

- readable motion direction
- strong threat clarity
- preserved protagonist identity despite motion

Common failure:

- motion causes face and body drift

### Panel 3

Goal:

- deliver the peak action beat
- sell the heroic performance with bold acting and pose design

Prefer:

- decisive pose
- readable point of impact
- locked protagonist features even under dynamic perspective

Common failure:

- anatomy breaks
- weapon shape changes
- weak focal point

### Panel 4

Goal:

- show aftermath and closure
- land the emotional twist with a memorable expression change

Prefer:

- calmer composition
- strong silhouette
- emotional clarity

Common failure:

- accidental re-escalation instead of resolution

## Review Checklist Before Accepting A Panel

Check these questions:

- does this still look like the same protagonist?
- is the shot type correct for this beat?
- does the panel advance the intended story function?
- is the narration/dialogue readable without crowding the art?
- does the text still sound like the source material rather than generic filler?
- are the expressions, pose, and gesture language dramatic enough for manga storytelling?
- is the anatomy acceptable?
- are there unwanted extra characters?
- is there any unwanted logo or watermark?
- will this panel assemble cleanly into a 2x2 page?

If the answer to any of these is "no", mark the panel `needs-rerun`.

## Rerun Decision Rules

Rerun only the failed unit.

### Rerun only the panel when:

- anatomy is broken
- shot type is wrong
- there are duplicate protagonists
- crop is unusable
- local identity drift appears in one panel

### Rerun the character sheet first when:

- the protagonist drifts across multiple panels
- face identity is unstable from the start
- the outfit or prop is not visually distinctive enough

### Reassemble only when:

- the page layout is weak
- the gutters or balance feel off
- the panels are individually acceptable but the page rhythm is weak

Do not rerender approved panels by reflex.

## How To Give Native Image2 Feedback

When a panel fails, feedback should be short and specific.

Good feedback:

- "Keep the same face and hairstyle as the previous panel. Fix the right hand anatomy."
- "Same protagonist and same weapon. Wider framing. Remove extra background figures."
- "Preserve the character design from the established panels. Make this clearly the resolution beat, not another attack pose."

Bad feedback:

- "Try again."
- "Make it better."
- "Redo everything in a cooler style."

## Preferred Correction Types

Apply corrections in this order:

1. identity correction
2. anatomy correction
3. composition correction
4. beat clarity correction
5. background polish

This keeps reruns focused on what matters most.

## Anti-Patterns

Avoid these common mistakes:

- generating all four panels before checking panel 1 quality
- changing the protagonist description mid-run
- changing manga style wording between panels
- accepting a weak character sheet and hoping later panels will stabilize
- fixing a panel by adding unnecessary detail that changes the page style
- rerunning all panels when one panel is the only failure

## Recommended Working Rhythm

Use this rhythm:

1. generate
2. inspect
3. register
4. continue

Do not batch all generation first and review later unless the user explicitly asks for speed over control.

## Completion Standard

A page is ready for assembly approval when:

- the character sheet is stable enough to explain the protagonist design
- each panel has a usable approved image
- the four beats read in sequence
- no panel obviously breaks style or identity
- the final page reads as one comic instead of four unrelated images
