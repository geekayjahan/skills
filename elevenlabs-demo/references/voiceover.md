# Voiceover with ElevenLabs

Read when the brief includes narration (step 6). The script that does the fitting and checking is `scripts/voiceover.py`.

## Contents

- [Script and voice](#script-and-voice)
- [Generate](#generate)
- [Fit, mix and verify](#fit-mix-and-verify)
- [Changing one line later](#changing-one-line-later)
- [When ElevenLabs refuses](#when-elevenlabs-refuses)

## Script and voice

- The narration is the caption text, one line per scene, in a `lines.txt` file. Captions and voice say the same thing so a muted viewer loses nothing.
- A stock voice speaks to the viewer as "you", never "I". A stranger's voice telling the user's story sounds false. First person is only for a clone of the user's own voice, made from their sample.
- Pick the voice with `creative_list_voices`, filtered by the accent and tone the user asked for. For British and confident, Lily (`pFZP5JQG7iQjIQuC4Bku`) worked for the first film.
- Spell out what the voice may misread: "C.V." for CV, "per cent", "slash build" for `/build`.
- Leave silent the scenes that are for reading (quotes, end card): write a blank line for them.

## Generate

1. `creative_create_flow` first, so every take lands on one flow.
2. `creative_generate_speech` with model `eleven_v4`, the whole script as one prompt with a blank line between lines, and a short direction in brackets at the start, such as `[confident, bold, measured pace]`. One take keeps one tone across the film.
3. Poll `creative_get_flow_run_status` until `all_completed`.
4. Download the take. The `content_url` host may be blocked by the network proxy; the history endpoint is not: `curl -H "xi-api-key: dummy" https://api.elevenlabs.io/v1/history/<historyItemId>/audio`, where `historyItemId` is in the media item's `product_link.url`. The proxy injects the real key.

## Fit, mix and verify

Save the `words` array from the final `creative_get_flow_run_status` call as `words.json`. It holds each word's start and end time, and lets the script cut between lines even when the voice leaves no pause between them. `lines.txt` must then match the generated script word for word (the bracketed direction is skipped).

```bash
python3 scripts/voiceover.py build --film film.html --lines lines.txt --take take.mp3 --words words.json \
  --scenes 0,4.5,9.5,...,95 --min 16=5 --min 17=6.5 --out-dir vo
node scripts/render.js film-vo.html silent.mp4     # written beside film.html
ffmpeg -i silent.mp4 -i vo/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 160k -shortest final.mp4
python3 scripts/voiceover.py verify --plan vo/plan.json --media final.mp4
```

- `build` cuts the take between lines using the word timings (or, without them, at the pause nearest each line's expected end), stretches each scene to its line plus half a second, writes each line's samples straight into one buffer, normalises the voice to -15 LUFS and sets the music 18 dB below it. It never uses ffmpeg `amix` across many delayed clips: that silently truncated the closing line of the first film.
- `verify` compares each line's loudness envelope with the same span of the final file. Ship only when every row says `ok`. You cannot hear the result, so also ask the user to listen once.
- Without `--music`, `build` composes a plain ambient bed. Use a track the user owns or has licensed if they want something better.

## Changing one line later

Generate only that line as its own take, then rebuild with `--replace N=line.mp3`. Remove a line with `--drop N`; its scene keeps its picture and its `--min` length. The rest of the take stays as the user heard it.

## When ElevenLabs refuses

- **"Free generations are busy"**: nothing was charged. Do not retry in the same turn. Set a reminder a few minutes out and retry once.
- **Direct API 401 "unusual activity"** on a free plan: the connector still works. Generate through the connector and download through the history endpoint.
- **Credits**: the free plan has 10,000 characters a month. A 100-second script is about 1,350, so re-record single lines instead of whole takes.
