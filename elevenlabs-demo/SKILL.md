---
name: elevenlabs-demo
description: Create a short captioned demo video, with an optional ElevenLabs voiceover and a cover thumbnail, from a prototype, app, repo, class or meeting recording, screenshots or a plain description. Use whenever the user asks for a demo video, product demo, quick demo, walkthrough video, explainer or showcase clip, a video for LinkedIn or YouTube, a voiceover or narration on a demo, a video thumbnail, or wants changes to a demo video made earlier with this skill.
compatibility: Needs a shell with Node, Playwright with Chromium, ffmpeg and Python 3 with numpy and Pillow. The voiceover needs the ElevenLabs connector.
---

# ElevenLabs Demo

Real screens become stills; an HTML timeline animates them; every frame is rendered. Never screen-record.

Read `memory.md` first: it holds lessons from earlier films.

## 1. Brief

Ask, in one round, only what the request leaves open. Defaults when you cannot ask:

| Question | Default |
|---|---|
| Viewer and takeaway | The audience named; the user's own one-line claim |
| Length | 20 to 30 s from a few screenshots; 60 to 100 s from a full product or recordings |
| Shape | Square for a social feed, 16:9 for a site or YouTube |
| Voice | Captions only |
| Product name and address | The name on the screens; no address |

List every default you used in the hand-over.

## 2. Facts

Read every source first. Give each recording transcript to its own subagent, asking for: what was built, narrated screens, verbatim lines, reactions, numbers said aloud, failures, and anything private. The user's own words outrank every other source.

Write `facts.md`: claim, source, label (real, rebuilt or illustrative).

## 3. Shots

Write `shots.md` by [references/craft-rules.md](references/craft-rules.md), shaped like `examples/product-builder-kit.md`. For motion and layout ideas, browse https://ui-feed.dev before you plan the shots; borrow the pattern, never another product's look. Show it to the user first when the brief asks for review.

## 4. Stills

Capture a runnable product's screens by the Screens rules; use screenshots as given, never redrawn. Then measure:

```bash
python3 scripts/measure.py img/*.png --json regions.json
```

It prints content blocks and what changed between stills, in the units `zoomTo` and `kf` take.

## 5. Film

Copy `assets/film-template.html`; its comments document the helpers. Give each element one `vis` and each variable one `kf` or `zoomTo` call, or they cancel. Keep scene boundaries in `S`; the voiceover reads them.

```bash
node scripts/stills.js film.html 0 2.5 4.7 ...   # frame zero, each scene's middle, 0.3 s before each cut
node scripts/render.js film.html captions.mp4
```

Read every contact sheet before the full render.

## 6. Voice

Only if the brief asks. Follow [references/voiceover.md](references/voiceover.md). Ship only when `voiceover.py verify` says `ok` on every line.

## 7. Thumbnail

Fill `assets/thumb-template.html` by the Thumbnail rules, then `node scripts/thumb.js thumb.html thumbnail.jpg`. Read the 360 px preview it writes.

## 8. Grade

A fresh agent gets only frame zero, the contact sheets, the captions, the thumbnail and preview, the `voiceover.py` output, `facts.md`, `shots.md` and `evals.md`. Fix every fail; re-grade with a new agent.

## 9. Deliver and learn

- Send the files with the real, rebuilt and illustrative list, and what you could not verify or hear.
- If the user posts from a content repo, push there with a manifest: file, use, length, upload title and description.
- Revise only what the user names.
- Add what the review taught to `memory.md`. A lesson that holds for three films moves into craft-rules.md or `evals.md`.
