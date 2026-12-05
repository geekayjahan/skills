---
name: elevenlabs-demo
description: Create a short captioned demo video, with an optional ElevenLabs voiceover and a cover thumbnail, from a prototype, app, repo, class or meeting recording, screenshots or a plain description. Use whenever the user asks for a demo video, product demo, quick demo, walkthrough video, explainer or showcase clip, a video for LinkedIn or YouTube, a voiceover or narration on a demo, a video thumbnail, or wants changes to a demo video made earlier with this skill.
compatibility: Needs a shell with Node, Playwright with Chromium, ffmpeg and Python 3 with numpy. The voiceover needs the ElevenLabs connector.
---

# ElevenLabs Demo

A demo film sells one idea to one viewer in under two minutes. It is generated, never screen-recorded: real screens become stills, a timeline written as HTML animates them, and every frame is rendered and encoded.

Read `memory.md` before starting. It holds this user's corrections from earlier films.

## Workflow

### 1. Brief

Ask only what the request leaves open, in one round: the viewer and what they should take away, one film or a series and the length (default one film, 60 to 100 seconds), the shape (square for a social feed, 16:9 for a site or YouTube) and the narration (captions only, or captions plus a voice).

Produces: four answers.

### 2. Facts sheet

Read every source before writing a line of script.

- Repo or app: read the README and the real UI files; its colours, fonts and copy become the film's design system.
- Recordings: give each transcript to its own subagent and ask for what was built, a timeline, each narrated screen, the presenter's verbatim lines, audience reactions, numbers said aloud, what went wrong and what is private.
- Screenshots and the user's own description: use as given. The user's description outranks every other source.

Produces: a table of claim, source, timestamp or file, and a label of real, rebuilt or illustrative.

### 3. Shot list

Write the story and captions by [references/craft-rules.md](references/craft-rules.md). Shape the list like `examples/product-builder-kit.md`: one row per scene with picture, caption and source label.

Produces: the shot list. Show it to the user before building when the film is a series or the brief asks for review.

### 4. Stills

Capture the product's real screens in each state the story needs, following the Screens rules in craft-rules.md.

Produces: one image per state, plus a small JSON of element positions for pans.

### 5. Film

Copy `assets/film-template.html` and write the timeline. `window.setT(t)` applies every animation as a function of time, so any frame renders in any order.

- `vis` shows an element between two times, `stag` staggers a group, `tw` tweens a CSS variable, `type` types text, `on` toggles a class, `cap` adds a caption.
- An element visible in two separate windows needs one combined function; two `vis` calls on it cancel each other.

Then check and render:

```bash
node scripts/stills.js film.html 0 4.5 13 25 ...   # about twenty times; read every sheet
node scripts/render.js film.html captions.mp4
```

Produces: the captions-only MP4.

### 6. Voiceover

Only when the brief includes a voice. Follow [references/voiceover.md](references/voiceover.md).

Produces: the voiced MP4, with `voiceover.py verify` reporting `ok` on every line.

### 7. Thumbnail

One image, by the Thumbnail rules in craft-rules.md. Render it from an HTML page with the film's fonts and palette.

Produces: a JPEG cover.

### 8. Grade

Launch a fresh agent with only the stills, the caption script, the thumbnail, the `verify` output, the facts sheet and `evals.md`. Fix every fail and re-grade with a new agent until all checks pass.

### 9. Deliver and learn

- Send the MP4s and the thumbnail, with the real, rebuilt and illustrative list and anything you could not verify or hear.
- If the user keeps a content repo, push the files there with a manifest (file, use, length, upload title and description) so their posting tools read the latest cut.
- On each revision, change only what the user named and re-deliver.
- Append what the review taught to `memory.md`, then run the pruning pass: a lesson that has held for three films moves into craft-rules.md or `evals.md` and leaves memory.
