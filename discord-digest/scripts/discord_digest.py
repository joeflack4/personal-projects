#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = ["pyobjc-framework-Vision>=10", "pyobjc-framework-Quartz>=10"]
# ///
"""discord-digest: OCR Discord channel screenshots into a de-duplicated transcript.

Screenshots are taken while scrolling UP from the newest message, so file
names sort newest-first (0001 = newest). `ocr` reverses them into chronological
order, OCRs each one with Apple Vision, and stitches them by dropping the lines
that overlap between consecutive screenshots.
"""
from __future__ import annotations

import argparse
import datetime as dt
import difflib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
STATE = DATA / "state.json"
# Message pane of the Discord window as fractions of the image (x0, y0, x1, y1),
# origin top-left: skips the server/channel sidebars, member list, header and composer.
DEFAULT_ROI = (0.17, 0.07, 0.83, 0.935)
IMG_EXT = {".png", ".jpg", ".jpeg"}


# ---------- OCR ----------
def ocr_image(path: Path, roi=DEFAULT_ROI, languages=("en-US",)) -> list[str]:
    import Quartz
    import Vision
    from Foundation import NSURL

    src = Quartz.CGImageSourceCreateWithURL(NSURL.fileURLWithPath_(str(path)), None)
    if src is None:
        raise RuntimeError(f"cannot read image {path}")
    img = Quartz.CGImageSourceCreateImageAtIndex(src, 0, None)
    req = Vision.VNRecognizeTextRequest.alloc().init()
    req.setRecognitionLevel_(Vision.VNRequestTextRecognitionLevelAccurate)
    req.setUsesLanguageCorrection_(True)
    req.setRecognitionLanguages_(list(languages))
    x0, y0, x1, y1 = roi
    # Vision's ROI origin is bottom-left.
    req.setRegionOfInterest_(((x0, 1 - y1), (x1 - x0, y1 - y0)))
    handler = Vision.VNImageRequestHandler.alloc().initWithCGImage_options_(img, None)
    ok, err = handler.performRequests_error_([req], None)
    if not ok:
        raise RuntimeError(f"OCR failed on {path}: {err}")
    obs = []
    for o in req.results() or []:
        cand = o.topCandidates_(1)
        if not cand:
            continue
        bb = o.boundingBox()  # normalized within ROI, bottom-left origin
        top = 1 - (bb.origin.y + bb.size.height)
        obs.append((round(top, 3), bb.origin.x, cand[0].string()))
    # Group observations on the same visual row, then order left to right.
    obs.sort(key=lambda t: (t[0], t[1]))
    rows: list[list[tuple]] = []
    for o in obs:
        if rows and abs(rows[-1][0][0] - o[0]) < 0.008:
            rows[-1].append(o)
        else:
            rows.append([o])
    return ["  ".join(t[2] for t in sorted(r, key=lambda t: t[1])).strip() for r in rows]


def _norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", s.lower())


def stitch(pages: list[list[str]], min_overlap: int = 2) -> list[str]:
    """Join chronologically ordered pages, dropping lines repeated at page joins."""
    out: list[str] = []
    for lines in pages:
        if not out:
            out.extend(lines)
            continue
        tail = [_norm(x) for x in out[-max(len(lines) + 10, 60):]]
        new = [_norm(x) for x in lines]
        sm = difflib.SequenceMatcher(None, tail, new, autojunk=False)
        start = 0
        for blk in sm.get_matching_blocks():
            if blk.size >= min_overlap and blk.a + blk.size >= len(tail) - 3:
                start = max(start, blk.b + blk.size)
        out.extend(lines[start:])
    return out


def list_images(folder: Path) -> list[Path]:
    return sorted(p for p in folder.iterdir() if p.suffix.lower() in IMG_EXT)


def cmd_ocr(a):
    folder = Path(a.shots)
    imgs = list_images(folder)
    if not imgs:
        sys.exit(f"no images in {folder}")
    if not a.chronological:
        imgs.reverse()  # captured newest-first
    roi = tuple(float(x) for x in a.roi.split(",")) if a.roi else DEFAULT_ROI
    pages = []
    for i, p in enumerate(imgs, 1):
        cache = p.with_suffix(".lines.json")
        pages.append(json.loads(cache.read_text()) if cache.exists() and not a.roi else ocr_image(p, roi))
        print(f"\rOCR {i}/{len(imgs)}", end="", file=sys.stderr)
    print(file=sys.stderr)
    lines = pages and stitch(pages)
    dest = Path(a.out) if a.out else folder.parent / f"{folder.name}.txt"
    header = f"# transcript of {folder.name} ({len(imgs)} screenshots, OCR {dt.datetime.now():%Y-%m-%d %H:%M})\n"
    dest.write_text(header + "\n".join(lines) + "\n")
    print(dest)


# ---------- capture ----------
MONTHS = "January|February|March|April|May|June|July|August|September|October|November|December"
DATE_RE = re.compile(rf"\b({MONTHS}) (\d{{1,2}}), (\d{{4}})\b")


def find_window(owner="Discord") -> int:
    import Quartz
    wins = Quartz.CGWindowListCopyWindowInfo(Quartz.kCGWindowListOptionAll, Quartz.kCGNullWindowID)
    best = None
    for w in wins:
        if w.get("kCGWindowOwnerName") == owner and w.get("kCGWindowLayer") == 0:
            b = w.get("kCGWindowBounds", {})
            area = b.get("Width", 0) * b.get("Height", 0)
            if best is None or area > best[0]:
                best = (area, int(w["kCGWindowNumber"]))
    if not best:
        sys.exit(f"no {owner} window found")
    return best[1]


def page_dates(lines: list[str]) -> list[dt.date]:
    out = []
    for l in lines:
        # Only Discord's day dividers: a line that is just "Month D, YYYY" (not dates in message text).
        m = DATE_RE.fullmatch(l.strip().replace("NEW", "").strip())
        if m:
            try:
                d = dt.datetime.strptime(" ".join(m.groups()), "%B %d %Y").date()
            except ValueError:
                continue
            if d.year >= 2015:  # Discord-era; guards OCR year misreads
                out.append(d)
    today = dt.date.today()
    if any(re.search(r"\bYesterday at\b", l) for l in lines):
        out.append(today - dt.timedelta(days=1))
    if any(re.search(r"\bToday at\b", l) for l in lines):
        out.append(today)
    return out


def cmd_capture(a):
    """Screenshot the Discord window into the next numbered file; print one status line."""
    import subprocess
    folder = Path(a.folder)
    folder.mkdir(parents=True, exist_ok=True)
    wid = a.window or find_window()
    imgs = list_images(folder)
    n = len(imgs) + 1
    dest = folder / f"{n:04d}.png"
    subprocess.run(["screencapture", "-x", "-o", "-l", str(wid), str(dest)], check=True)
    lines = ocr_image(dest)
    prev = folder / f"{n - 1:04d}.lines.json"
    if prev.exists() and json.loads(prev.read_text()) == lines:
        dest.unlink()
        print(f"SAME as {n - 1:04d} (not saved): loading or at the top")
        return
    (folder / f"{n:04d}.lines.json").write_text(json.dumps(lines))
    dates = page_dates(lines)
    earliest = min(dates).isoformat() if dates else "-"
    stop = ""
    if a.since and dates and min(dates) < dt.date.fromisoformat(a.since):
        stop = "  STOP: reached a date before --since"
    if any("Welcome to #" in l or "This is the start of the #" in l for l in lines):
        stop = "  STOP: channel start"
    print(f"{n:04d} saved  lines={len(lines)}  earliest_date={earliest}{stop}")


# ---------- state ----------
def load_state() -> dict:
    return json.loads(STATE.read_text()) if STATE.exists() else {}


def cmd_state(a):
    st = load_state()
    if a.action == "get":
        if a.channel:
            print(st.get("channels", {}).get(a.channel, {}).get("last_run", st.get("default_since", "")))
        else:
            print(json.dumps(st, indent=2))
    else:  # set
        date = a.date or dt.date.today().isoformat()
        dt.date.fromisoformat(date)
        st.setdefault("channels", {}).setdefault(a.channel, {})["last_run"] = date
        DATA.mkdir(exist_ok=True)
        STATE.write_text(json.dumps(st, indent=2) + "\n")
        print(f"{a.channel}: last_run = {date}")


def cmd_newrun(a):
    """Create and print an empty screenshot folder for a channel run."""
    stamp = dt.datetime.now().strftime("%Y-%m-%d_%H%M")
    d = DATA / "screenshots" / f"{stamp}_{a.channel}"
    d.mkdir(parents=True, exist_ok=True)
    print(d)


def main():
    ap = argparse.ArgumentParser(prog="discord-digest", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    o = sub.add_parser("ocr", help="OCR a folder of screenshots into one transcript")
    o.add_argument("shots", help="folder of screenshots (sorted newest-first by name)")
    o.add_argument("-o", "--out", help="output .txt (default: <folder>.txt next to it)")
    o.add_argument("--roi", help="crop as fractions x0,y0,x1,y1 (default message pane)")
    o.add_argument("--chronological", action="store_true", help="names already sort oldest-first")
    o.set_defaults(func=cmd_ocr)
    s = sub.add_parser("state", help="read or record the last-run date per channel")
    s.add_argument("action", choices=["get", "set"])
    s.add_argument("channel", nargs="?")
    s.add_argument("--date", help="YYYY-MM-DD (default today)")
    s.set_defaults(func=cmd_state)
    c = sub.add_parser("capture", help="screenshot the Discord window into the next file (no image output)")
    c.add_argument("folder")
    c.add_argument("--since", help="YYYY-MM-DD: say STOP once an older date divider is visible")
    c.add_argument("--window", type=int, help="CGWindowID (default: largest Discord window)")
    c.set_defaults(func=cmd_capture)
    n = sub.add_parser("new-run", help="make a screenshot folder for a channel")
    n.add_argument("channel")
    n.set_defaults(func=cmd_newrun)
    a = ap.parse_args()
    if a.cmd == "state" and a.action == "set" and not a.channel:
        ap.error("state set needs a channel")
    a.func(a)


if __name__ == "__main__":
    main()
