#!/usr/bin/env python3
"""Measure screenshots so pans and zooms can be set from numbers.

  measure.py shot1.png [shot2.png ...] [--stage-width 984] [--json regions.json]

For each image prints its size, the scale that fits it to the stage width, and the blocks
of content it finds (cards, panels, rows), each as x,y,w,h in STAGE pixels: the units
zoomTo() and kf() take in the film template. With two or more images of the same size it
also prints the region that changed between each pair, which is where the viewer should look.
"""
import argparse, json, sys
from pathlib import Path
import numpy as np
from PIL import Image


def bands(mask, min_len, min_gap):
    """Runs of True in a 1-D mask, merging gaps shorter than min_gap."""
    runs, start = [], None
    for i, v in enumerate(list(mask) + [False]):
        if v and start is None:
            start = i
        elif not v and start is not None:
            runs.append([start, i]); start = None
    merged = []
    for r in runs:
        if merged and r[0] - merged[-1][1] < min_gap:
            merged[-1][1] = r[1]
        else:
            merged.append(r)
    return [r for r in merged if r[1] - r[0] >= min_len]


def blocks(img):
    a = np.asarray(img.convert("RGB")).astype(int)
    h, w, _ = a.shape
    edge = np.concatenate([a[:4].reshape(-1, 3), a[-4:].reshape(-1, 3), a[:, :4].reshape(-1, 3), a[:, -4:].reshape(-1, 3)])
    bg = np.median(edge, axis=0)
    fg = np.abs(a - bg).sum(axis=2) > 24
    out = []
    for y0, y1 in bands(fg.mean(axis=1) > 0.02, max(12, h // 60), max(8, h // 90)):
        cols = fg[y0:y1].mean(axis=0) > 0.02
        xs = np.where(cols)[0]
        if len(xs):
            out.append((int(xs[0]), y0, int(xs[-1] - xs[0] + 1), y1 - y0))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("images", nargs="+"); ap.add_argument("--stage-width", type=float, default=984)
    ap.add_argument("--json")
    a = ap.parse_args()
    report, prev = [], None
    for path in a.images:
        img = Image.open(path)
        k = a.stage_width / img.width
        st = lambda b: [round(v * k) for v in b]
        found = [st(b) for b in blocks(img)]
        entry = {"file": Path(path).name, "pixels": [img.width, img.height], "scale": round(k, 4),
                 "stage_height": round(img.height * k), "blocks": found}
        print(f"\n{entry['file']}  {img.width}x{img.height}  scale {k:.3f}  stage height {entry['stage_height']}")
        for i, b in enumerate(found):
            print(f"  block {i}: x={b[0]} y={b[1]} w={b[2]} h={b[3]}")
        if prev is not None and prev.size == img.size:
            d = np.abs(np.asarray(img.convert("RGB")).astype(int) - np.asarray(prev.convert("RGB")).astype(int)).sum(axis=2) > 30
            ys, xs = np.where(d)
            if len(ys):
                c = st((xs.min(), ys.min(), xs.max() - xs.min() + 1, ys.max() - ys.min() + 1))
                entry["changed_from_previous"] = c
                print(f"  changed since previous: x={c[0]} y={c[1]} w={c[2]} h={c[3]}")
            else:
                print("  identical to previous")
        elif prev is not None:
            print("  size differs from previous: no change region")
        report.append(entry); prev = img
    if a.json:
        json.dump(report, open(a.json, "w"), indent=1)
        print(f"\nwrote {a.json}")


if __name__ == "__main__":
    main()
