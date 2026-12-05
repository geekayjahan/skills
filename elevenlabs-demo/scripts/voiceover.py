#!/usr/bin/env python3
"""Fit one narration take to a film timeline, mix a music bed under it, verify the result.

  voiceover.py build  --film film.html --lines lines.txt --take take.mp3 --scenes 0,4.5,9.5,...,95
                      [--words words.json] [--replace 2=line.mp3] [--drop 17] [--min 0=4.3]
                      [--music bed.wav] [--out-dir vo]
  voiceover.py verify --plan vo/plan.json --media final.mp4

build
  lines.txt   one narration line per scene, in order; a line may be blank for a silent scene.
  take.mp3    the whole script generated as one take, one line per paragraph.
  --scenes    the film's scene boundaries in its own seconds: one more value than there are lines.
  --words     the take's word timings, as JSON [{"text","start","end"}, ...]. ElevenLabs returns
              them as `words` in the generation's status. With them, lines are cut between the
              last word of one line and the first of the next, which works even when the voice
              leaves no pause. Without them, the take is cut at the pause nearest each line end.
  --replace   use a separately generated file for line N (a re-recorded sentence).
  --drop      make scene N silent (e.g. a cut call to action); the scene keeps its picture.
  --min       give scene N at least this many seconds (reading time for quotes or an end card).
  --music     a bed to mix under the voice. Without it a plain ambient bed is composed.
Writes film-vo.html beside the film (with a time warp so each scene lasts as long as its
line), <out-dir>/mix.wav and <out-dir>/plan.json. Render film-vo.html, then mux mix.wav onto it.

verify
  Compares every placed line's loudness envelope with the same span of the final media and
  prints one row per line. Any line marked SHORT was truncated: do not ship it.
"""
import argparse, json, re, subprocess, sys, wave
from pathlib import Path
import numpy as np

SR = 44100
PAD = 0.55          # seconds of air after each line before the next scene starts
LEAD = 0.25         # line starts this long after its scene starts
VOICE_LUFS = -15    # spoken-word loudness for social video
MUSIC_GAP_DB = 15   # music must sit at least this far below the voice (evals.md check 10)


def ff(*args):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *args], check=True)


def load(path):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(path), "-ac", "2", "-ar", str(SR),
                          "-f", "s16le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32).reshape(-1, 2) / 32768


def save(path, x):
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())


def duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                          str(path)], capture_output=True, text=True, check=True).stdout
    return float(out)


def pauses(path):
    err = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-af", "silencedetect=noise=-38dB:d=0.25",
                          "-f", "null", "-"], capture_output=True, text=True).stderr
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", err)]
    durs = [float(x) for x in re.findall(r"silence_duration: ([\d.]+)", err)]
    return list(zip(starts, durs))


def cut_points(take, lines):
    """Pick the pause nearest each line's expected end, by its share of characters."""
    total = duration(take)
    found = pauses(take)
    spoken = [len(l) for l in lines]
    cum, expected = 0, []
    for n in spoken[:-1]:
        cum += n
        expected.append(cum / sum(spoken) * total)
    cuts, used, last = [0.0], set(), 0.0
    for e in expected:
        options = [(abs(s - e), i) for i, (s, d) in enumerate(found) if i not in used and s > last]
        if not options:
            sys.exit(f"No pause left near {e:.1f}s. Regenerate the take with a paragraph break after every line.")
        _, i = min(options)
        used.add(i)
        s, d = found[i]
        cuts.append(s + d / 2)
        last = s
    cuts.append(total)
    return cuts


def cut_points_from_words(words_file, lines, total):
    """Cut midway between the last word of each line and the first word of the next."""
    words, inside = [], False
    for w in json.load(open(words_file)):          # skip direction tags such as [confident, measured pace]
        t = w["text"]
        if t.startswith("["):
            inside = True
        if not inside:
            words.append(w)
        if t.endswith("]"):
            inside = False
    counts = [len(re.findall(r"\S+", l)) for l in lines]
    if sum(counts) != len(words):
        sys.exit(f"The take has {len(words)} spoken words but lines.txt has {sum(counts)}. "
                 "Make lines.txt match the generated script word for word, or drop --words.")
    cuts, i = [0.0], 0
    for n in counts[:-1]:
        i += n
        cuts.append((words[i - 1]["end"] + words[i]["start"]) / 2)
    cuts.append(total)
    return cuts


def trimmed(src, dst):
    ff("-i", str(src), "-af", "silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
       "silenceremove=start_periods=1:start_threshold=-45dB,areverse,apad=pad_dur=0.2", str(dst))
    return dst


def compose_bed(seconds, path):
    """A quiet four-chord ambient bed with a soft arpeggio. Royalty-free because it is made here."""
    bpm, t = 92, np.arange(int(SR * seconds)) / SR
    beat, bar = 60 / bpm, 4 * 60 / bpm
    out = np.zeros((2, len(t)))
    hz = lambda n: 440 * 2 ** ((n - 69) / 12)
    prog = [[57, 60, 64, 67], [53, 57, 60, 64], [48, 55, 60, 64], [55, 59, 62, 67]]
    for b in range(int(seconds / bar) + 1):
        ch, s = prog[b % 4], int(b * bar * SR)
        e = min(len(t), s + int((bar + 1.2) * SR)); n = e - s
        if n <= 0:
            break
        tt = np.arange(n) / SR
        env = np.clip(np.minimum(tt / 1.1, 1) * np.minimum((n / SR - tt) / 1.2, 1), 0, 1)
        for m in ch:
            for det, pan in ((-0.004, 0.35), (0.004, 0.65)):
                w = np.sin(2 * np.pi * hz(m) * (1 + det) * tt) + 0.25 * np.sin(4 * np.pi * hz(m) * (1 + det) * tt)
                out[0, s:e] += w * env * 0.05 * (1 - pan); out[1, s:e] += w * env * 0.05 * pan
        out[:, s:e] += np.sin(2 * np.pi * hz(ch[0] - 24) * tt) * env * 0.10
        for i in range(8):
            m = ch[[0, 2, 1, 3, 2, 1, 3, 2][i]] + 12
            ps = s + int(i * beat / 2 * SR); pe = min(len(t), ps + int(0.9 * SR)); pn = pe - ps
            if pn <= 0:
                continue
            pt = np.arange(pn) / SR
            w = (np.sin(2 * np.pi * hz(m) * pt) + 0.3 * np.sin(4 * np.pi * hz(m) * pt)) * np.exp(-pt * 5.5) * 0.06
            pan = 0.3 + 0.4 * (i % 2)
            out[0, ps:pe] += w * (1 - pan); out[1, ps:pe] += w * pan
    save(path, (out / (np.abs(out).max() * 1.15)).T)
    return path


def rms_db(x):
    return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)


def build(a):
    out = Path(a.out_dir); out.mkdir(parents=True, exist_ok=True)
    lines = [l.rstrip("\n") for l in open(a.lines, encoding="utf-8")]
    old = [float(x) for x in a.scenes.split(",")]
    if len(old) != len(lines) + 1:
        sys.exit(f"--scenes needs {len(lines) + 1} boundaries for {len(lines)} lines, got {len(old)}.")
    replace = {int(k): v for k, v in (r.split("=", 1) for r in a.replace)}
    drop = set(a.drop)
    mins = {int(k): float(v) for k, v in (m.split("=", 1) for m in a.min)}

    spoken = [i for i, l in enumerate(lines) if l.strip()]
    said = [lines[i] for i in spoken]
    cuts = cut_points_from_words(a.words, said, duration(a.take)) if a.words else cut_points(a.take, said)
    clips = {i: (str(a.take), cuts[k], cuts[k + 1]) for k, i in enumerate(spoken)}
    for i, f in replace.items():
        t = trimmed(f, out / f"line{i:02d}.wav")
        clips[i] = (str(t), 0.0, duration(t))
    for i in drop:
        clips.pop(i, None)

    new = [0.0]
    for i in range(len(lines)):
        length = (clips[i][2] - clips[i][1] + PAD) if i in clips else 0
        new.append(round(new[-1] + max(length, mins.get(i, 0), old[i + 1] - old[i] if i not in clips else 0), 3))
    end = new[-1]

    voice = np.zeros((int((end + 1) * SR), 2), np.float32)
    plan = []
    for i, (f, s, e) in sorted(clips.items()):
        c = out / f"c{i:02d}.wav"
        ff("-i", f, "-ss", str(s), "-to", str(e), "-af", "afade=t=in:d=0.03,areverse,afade=t=in:d=0.05,areverse", str(c))
        x = load(c); o = int((new[i] + LEAD) * SR)
        if o + len(x) > len(voice):
            sys.exit(f"Line {i} runs past the end of the film. Raise its --min or shorten the line.")
        voice[o:o + len(x)] += x
        plan.append({"line": i, "clip": str(c), "at": round(new[i] + LEAD, 3), "seconds": round(len(x) / SR, 3)})
    save(out / "voice-raw.wav", voice[:int(end * SR)])
    ff("-i", str(out / "voice-raw.wav"), "-af", f"loudnorm=I={VOICE_LUFS}:TP=-1.5:LRA=11", "-ar", str(SR), str(out / "voice.wav"))
    v = load(out / "voice.wav")

    bed = a.music or compose_bed(end + 2, out / "bed.wav")
    m = load(bed)
    if len(m) < len(v):
        m = np.tile(m, (len(v) // len(m) + 1, 1))
    m = m[:len(v)]
    voiced = np.abs(v).max(axis=1) > 0.02
    gain = 10 ** ((rms_db(v[voiced]) - MUSIC_GAP_DB - 3 - rms_db(m)) / 20)
    t = np.arange(len(v)) / SR
    fade = np.minimum(np.minimum(t / 1.5, 1), np.clip((end - t) / 3, 0, 1))[:, None]
    mix = v + m * gain * fade
    mix /= max(1.0, np.abs(mix).max() / 0.95)
    save(out / "mix.wav", mix)
    gap = rms_db(v[voiced]) - rms_db(m * gain)

    html = Path(a.film).read_text(encoding="utf-8")
    hook = "window.setT=t=>{ for(const f of A) f(t);"
    if hook not in html:
        sys.exit("The film has no `window.setT=t=>{ for(const f of A) f(t);` line. Start from assets/film-template.html.")
    warp = (f"const OLD={json.dumps(old)}, NEW={json.dumps(new)};\n"
            "const warp=t=>{ if(t<=0) return t; for(let i=1;i<NEW.length;i++) if(t<=NEW[i]) "
            "return OLD[i-1]+(t-NEW[i-1])/(NEW[i]-NEW[i-1])*(OLD[i]-OLD[i-1]); return OLD[OLD.length-1]; };\n"
            "window.setT=tt=>{ const t=warp(tt); for(const f of A) f(t);")
    html = html.replace(hook, warp)
    html = re.sub(r"window\.END\s*=\s*[^;]+;", f"window.END={end};", html, count=1)
    vo_film = Path(a.film).with_name("film-vo.html")   # beside the film, so its image paths still resolve
    vo_film.write_text(html, encoding="utf-8")
    json.dump({"end": end, "old": old, "new": new, "lines": plan}, open(out / "plan.json", "w"), indent=1)
    print(f"{len(plan)} lines placed, film {end:.2f}s, music {gap:.1f} dB under voice")
    print(f"next: render {vo_film}, mux {out / 'mix.wav'}, then run verify")


def envelope(path, start, seconds, step=0.25):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", str(start), "-t", str(seconds), "-i", str(path),
                          "-ac", "1", "-ar", "8000", "-f", "s16le", "-"], capture_output=True).stdout
    x = np.frombuffer(raw, np.int16).astype(float) / 32768
    n = max(1, int(seconds / step))
    return [20 * np.log10(np.sqrt(np.mean(c ** 2)) + 1e-9) for c in np.array_split(x, n)]


def verify(a):
    plan = json.load(open(a.plan))
    bad = 0
    print("line  at(s)   clip-voiced  final-voiced  verdict")
    for p in plan["lines"]:
        clip = envelope(p["clip"], 0, p["seconds"])
        final = envelope(a.media, p["at"], p["seconds"])
        loud = max(clip)
        cv = sum(1 for d in clip if d > loud - 20)
        fv = sum(1 for c, f in zip(clip, final) if c > loud - 20 and f > loud - 24)
        ok = fv >= cv - 1
        bad += not ok
        print(f"{p['line']:>4}  {p['at']:>6.2f}  {cv:>11}  {fv:>12}  {'ok' if ok else 'SHORT'}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("--film", required=True); b.add_argument("--lines", required=True)
    b.add_argument("--take", required=True); b.add_argument("--scenes", required=True)
    b.add_argument("--words"); b.add_argument("--replace", action="append", default=[]); b.add_argument("--drop", action="append", type=int, default=[])
    b.add_argument("--min", action="append", default=[]); b.add_argument("--music")
    b.add_argument("--out-dir", default="vo")
    v = sub.add_parser("verify")
    v.add_argument("--plan", required=True); v.add_argument("--media", required=True)
    args = ap.parse_args()
    build(args) if args.cmd == "build" else verify(args)
