# Evals - elevenlabs-demo

Binary checks, cap ~12. Grade with a fresh agent that sees only the check stills, the caption script, the thumbnail, the `voiceover.py verify` output, the facts sheet and this file. Checks 5, 9 and 10 apply only when the film has a voice.

1. Does every caption trace to a line on the facts sheet, with no invented number, quote or outcome?
2. Is every scene labelled real, rebuilt or illustrative in the hand-over?
3. Is every caption written for the film one whole sentence of 16 words or fewer, free of em dashes? (Text inside the product's own screens is not a caption.)
4. Is the frame free of chrome the film added: no brand strip, stage markers, progress pips or labels outside the product's screens?
5. Does narration address the viewer as "you", never "I", unless the voice is a clone of the user?
6. Is the film free of any spoken or written call to action, calendar date, "sign up" or "link in the post", unless the user asked for one?
7. Does the end card's product name match, character for character, the name on the product's live page, or on its own screen when no page was given?
8. Is frame zero a finished frame, with picture and first caption visible?
9. Does `voiceover.py verify` report `ok` for every narration line in the final file?
10. Does `voiceover.py build` report the music at least 15 dB under the voice?
11. Is the thumbnail one sentence on a plain background with at most two text colours and no small label, corner tag or illustration?
12. Are the film and thumbnail free of real people's names, faces and voices not cleared by the user, and of any visible inbox, email address or secret value?
