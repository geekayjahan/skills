# Craft rules

The base rules for story, screens, type, captions, end card and thumbnail. Version V0, set from the first film's review rounds. Read before writing the shot list (step 3) and again before the thumbnail (step 7).

## Contents

- [Story](#story)
- [Facts](#facts)
- [Screens](#screens)
- [Type and captions](#type-and-captions)
- [End card](#end-card)
- [Thumbnail](#thumbnail)
- [People and privacy](#people-and-privacy)
- [Revisions](#revisions)

## Story

- Open on a failure the viewer has had themselves, shown on screen. When no source shows the failure, open on a type slide that states it in the user's own words, and label it illustrative. Do not draw a made-up screen.
- Budget scenes by length, at 4 to 6 seconds a caption:

  | Film length | Captions | Shape |
  |---|---|---|
  | 20 to 30 s | 3 | problem, product, proof, then the end card |
  | 45 to 60 s | 8 to 10 | problem, claim, three product scenes, proof, then the end card |
  | 90 to 105 s | 16 to 18 | as `examples/product-builder-kit.md` |
- Follow one example from first frame to last. A second example halves the attention each gets.
- Spend the most seconds on the screens that prove the claim: live dashboards, a red fail with its evidence, a check flipping green.
- Reuse the presenter's own phrases from the sources. When the user gives a line, use it word for word.
- One idea per scene. If a scene needs two captions to explain, split it.
- Show what each caption claims, while it is on screen. If the caption says "every stage", the picture shows every stage; otherwise narrow the caption.
- A type slide and its caption never say the same thing. The slide states the claim; the caption adds the next fact.
- Close on proof (a result or a reaction), then the end card.

## Facts

- Every caption traces to a facts-sheet line with its source and timestamp or file.
- Label each on-screen element: **real** (from a source as it stands), **rebuilt** (a real screen or event redrawn because no clean capture exists) or **illustrative** (filler such as list rows). Keep illustrative content minimal and never present it as a result.
- Check the product's title and subtitle against its live page before the end card is drawn. A recording's meeting title is often stale.
- If a source contradicts a promise in the script, drop the promise.

## Screens

- Capture the product's real screens from a copy in a scratch folder, with staged data. Never stage files in the user's working repo.
- Viewport about 600 px wide at device scale 2, so text reads at 20 px or more in a 1080 frame on a phone.
- Wide screenshots make text too small. Zoom to the block the caption names, using a region from `measure.py`, until its text reaches about 20 px.
- Show change. A screen that sits in one state for a whole scene is dead time: cut between states, and frame the area that changed.
- Take fonts and colours from the product's CSS when you have it. From screenshots alone, sample the colours and say in the hand-over that the fonts are a match by eye.
- Each state is its own still. Cutting between stills is how a dashboard appears to light up.
- Pages that poll never go network-idle: wait for `load`, then a fixed delay.
- Cut hard between stills whose layouts differ; a crossfade ghosts.
- When a still is shorter than the stage after a pan, set that scene's background to the board colour so no white strip shows.
- Remove every edge element that is not part of the story: brand strips, stage markers, progress pips, version labels. The stage and the caption are the whole frame.
- Leave the product's own screens untouched. Edits apply to the film's chrome, never to what the product shows.

## Type and captions

- Captions: one whole sentence, 16 words or fewer, 4 to 6 seconds on screen.
- Captions on the user's own post may say "I" and "my". Once a stock voice reads them, captions and voice both switch to "you".
- Caption type: 500 weight, about 38 px on a 1080 frame, line height about 1.3. Heavier type reads as shouting and tires the eye over 90 seconds.
- Highlight at most one phrase per caption, in the accent colour (good) or the warning colour (failure), at the caption's own weight.
- Colours keep one meaning across film and thumbnail: accent for what works, warning for the problem.
- No text may be cut off at the stage edge. Frame or zoom so a block of product text is whole, and its smallest text reaches about 20 px in the 1080 frame.
- Type slides: light weight (500, not 700), about 74 px on 1080, uppercase allowed. Two short lines beat one heavy block.
- No em dashes, no fragments that only work as billboards, no "not X but Y".
- Frame zero is a finished frame: start the opening scene and its caption at `t = -1`.

## End card

- Product name and subtitle exactly as the live page states them, and the page address. With no page, use the name on the product's own screen, leave the address off, and use the user's one-line claim as the subtitle or leave the subtitle out.
- No call to action, no "sign up", no "link in the post", no "on <platform>", no date, unless the user asks. The film gets reused, and promo lines read as noise.
- Silent under the narration: let the viewer read it with the music alone.

## Thumbnail

- One sentence, the user's own words.
- Plain background in the film's palette; cream or white text with the key words highlighted. Two colours at most: the accent if the key words name the fix, the warning colour if they name the problem.
- No small label above the title, no corner tag, no illustration, no screenshot collage. Each competes with the sentence.
- Check it at 360 px: the sentence must read in one glance.

## People and privacy

- Quotes from attendees or customers appear as text without names unless the user confirms consent for names, faces or voices.
- Leave out private conversations, inboxes, email addresses, keys and `.env` files.

## Revisions

- Change only what the user named. Re-record only the affected line; re-render only what the change touches; report what stayed the same.
- When a direction is rejected twice, stop producing variants of it and make the simplest version of the user's words.
