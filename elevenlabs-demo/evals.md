# Evals - elevenlabs-demo

Binary checks, cap 12. Grade with a fresh agent that sees only frame zero (extracted with `ffmpeg -i film.mp4 -vframes 1 frame0.jpg`), the check stills, the caption script, the thumbnail and its 360 px preview, the `voiceover.py` output, `facts.md`, `shots.md` and this file. A caption is text in the caption band; type slides and the end card are not captions. Checks 6 and 10 apply only when the film has a voice.

1. Does every caption trace to a line in `facts.md`, with no invented number, quote or outcome?
2. Is every scene labelled real, rebuilt or illustrative in `shots.md`?
3. Is every caption one whole sentence of 16 words or fewer, free of em dashes, and different in wording from any type slide shown with it?
4. While each caption is on screen, is the thing it claims visible in the picture? (A caption saying "every stage" fails if only two stages are shown.)
5. Is every frame free of chrome the film added beyond captions, type slides and the end card, and free of text cut off at the stage edge?
6. Does narration address the viewer as "you", never "I", unless the voice is a clone of the requester?
7. Is the film free of any spoken or written call to action, calendar date, "sign up" or "link in the post", unless the requester asked for one?
8. Does the end card's product name match, character for character, the name on the product's live page, or on its own screen when no page was given?
9. Does frame zero show the opening picture and the first caption, both fully drawn?
10. Does `voiceover.py verify` report `ok` on every line, and `build` report the music at least 15 dB under the voice?
11. Is the thumbnail one sentence on a plain background, in at most two text colours, with no label, tag or illustration, readable in the 360 px preview, and does its accent colour mean the same as in the film (green for what works, red for the problem)?
12. Are the film and thumbnail free of real people's names, faces and voices not cleared by the requester, and of any visible inbox, email address or secret value?
