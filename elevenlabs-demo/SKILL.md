---
name: elevenlabs-demo
description: Create a short captioned demo video, with an optional ElevenLabs voiceover and a cover thumbnail, from a prototype, app, repo, class or meeting recording, screenshots or a plain description. Use whenever the user asks for a demo video, product demo, quick demo, walkthrough video, explainer or showcase clip, a video for LinkedIn or YouTube, a voiceover or narration on a demo, a video thumbnail, or wants changes to a demo video made earlier with this skill.
compatibility: Needs a shell with Node, Playwright with Chromium, ffmpeg and Python 3 with numpy and Pillow. The voiceover needs the ElevenLabs connector.
---

# ElevenLabs Demo

A demo film sells one idea to one viewer in under two minutes. It is generated, never screen-recorded: real screens become stills, a timeline written as HTML animates them, and every frame is rendered and encoded.

Read `memory.md` before starting. It holds this user's corrections from earlier films.

## Workflow

### 1. Brief

Ask only what the request leaves open, in one round:

| Question | Default when the user cannot be asked |
|---|---|
| Who is watching, and what should they take away? | The audience named in the request; the takeaway is the user's own one-line claim |
| How long, and one film or a series? | One film; 20 to 30 seconds from a few screenshots, 60 to 100 from a full product or recordings |
| What shape? | Square for a social feed, 16:9 for a site or YouTube |
| Captions only, or captions plus a voice? | Captions only |
| What is the product called, and where does it live? | The name on the screens; no address on the end card |

Produces: five answers. List any default you used in the hand-over.

### 2. Facts sheet

Read every source before writing a line of script.

- Repo or app: read the README and the real UI files; its colours, fonts and copy become the film's design system.
- Recordings: give each transcript to its own subagent and ask for what was built, a timeline, each narrated screen, the presenter's verbatim lines, audience reactions, numbers said aloud, what went wrong and what is private.
- Screenshots and the user's own description: use as given. The user's description outranks every other source.

Produces: `facts.md`, a table of claim, source, timestamp or file, and a label of real, rebuilt or illustrative.

### 3. Shot list

Write the story and captions by [references/craft-rules.md](references/craft-rules.md). Shape the list like `examples/product-builder-kit.md`: one row per scene with picture, caption and source label.

Produces: `shots.md`. Show it to the user before building when the film is a series or the brief asks for review.

### 4. Stills

- **A product you can run:** capture its real screens in each state the story needs, by the Screens rules in craft-rules.md.
- **Screenshots only:** use them as the stills. They are real; never redraw them.

Either way, measure them so pans and zooms come from numbers:

```bash
python3 scripts/measure.py img/*.png --json regions.json
```

It prints each content block and the area that changed between consecutive stills, in the units the template's `zoomTo` and `kf` take.

Produces: one image per state and `regions.json`.

### 5. Film

Copy `assets/film-template.html` and write the timeline. `window.setT(t)` applies every animation as a function of time, so any frame renders in any order.

- `vis` shows an element between two times, `visM` in several windows, `stag` staggers a group, `kf` keyframes a CSS variable, `zoomTo` frames a measured region, `type` types text, `on` toggles a class, `cap` adds a caption.
- Give each element one `vis` and each element-variable pair one `kf`. Two calls on the same target cancel each other; use `visM` or more keyframes.
- Keep the scene boundaries in the `S` array. The voiceover step reads the same numbers.

Then check and render:

```bash
node scripts/stills.js film.html 0 2.5 4.7 ...    # frame zero, then the middle of every scene and 0.3 s before each cut; read every sheet
node scripts/render.js film.html captions.mp4
```

Produces: the captions-only MP4.

### 6. Voiceover

Only when the brief includes a voice. Follow [references/voiceover.md](references/voiceover.md).

Produces: the voiced MP4, with `voiceover.py verify` reporting `ok` on every line.

### 7. Thumbnail

Copy `assets/thumb-template.html`, put in the sentence by the Thumbnail rules in craft-rules.md, and render:

```bash
node scripts/thumb.js thumb.html thumbnail.jpg
```

Read the 360 px preview it writes. The sentence must read at a glance there.

Produces: a JPEG cover.

### 8. Grade

Launch a fresh agent with only the stills, the caption script, the thumbnail, the `verify` output, the facts sheet and `evals.md`. Fix every fail and re-grade with a new agent until all checks pass.

### 9. Deliver and learn

- Send the MP4s and the thumbnail, with the real, rebuilt and illustrative list and anything you could not verify or hear.
- If the user keeps a content repo, push the files there with a manifest (file, use, length, upload title and description) so their posting tools read the latest cut.
- On each revision, change only what the user named and re-deliver.
- Append what the review taught to `memory.md`, then run the pruning pass: a lesson that has held for three films moves into craft-rules.md or `evals.md` and leaves memory.
