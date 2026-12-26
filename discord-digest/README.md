# discord-digest

Summaries of busy Discord channels without a bot. A Claude Code skill
(`discord-digest`) reads the Discord desktop app in the background with computer
use, saves overlapping screenshots while scrolling up, and this tool OCRs them
into a de-duplicated transcript that Claude then summarizes.

Channels: **Darkshapes → #home** and **#ai**.
Schedule: weekly, Saturday 2:00 PM (local Claude desktop scheduled task).
Period: always the last 7 days (start date = run date minus 7), even after skipped
or failed runs.

## Why screenshots + OCR
- No bot: one would have to be installed on the server.
- Copying text needs the clipboard (takes over the screen); Discord's accessibility
  tree is truncated before it reaches message text.
- Exporters that use a user token break Discord's terms and risk a ban.

OCR uses Apple's Vision framework (on-device, free, very accurate on Discord's dark theme).

## Layout
```
discord-digest/
  discord-digest              CLI wrapper (runs scripts/discord_digest.py with uv)
  scripts/discord_digest.py   OCR, stitching, run state
  data/                       gitignored: never commit
    state.json                last run date per channel
    screenshots/<stamp>_<channel>/0001.png ...   0001 = newest (+ .lines.json OCR cache)
    screenshots/<stamp>_<channel>.txt            transcript from `ocr`
    summaries/<date>.md                           digests
```

## Commands
Requires macOS and [uv](https://docs.astral.sh/uv/) (dependencies install on first run).

```bash
./discord-digest new-run home                 # make + print a screenshot folder for a run
./discord-digest capture <dir> --since 2026-11-20   # screenshot Discord window to next file
./discord-digest ocr data/screenshots/<dir>   # OCR -> data/screenshots/<dir>.txt
./discord-digest state get                    # all channel state
./discord-digest state get home               # last run date for one channel
./discord-digest state set home --date 2026-12-20   # record a run (default: today)
```

### Command reference
| Command | Arguments | What it does |
|---|---|---|
| `new-run <channel>` | | Creates `data/screenshots/<YYYY-MM-DD_HHMM>_<channel>/` and prints the path. |
| `capture <folder>` | `--since YYYY-MM-DD` print STOP once an older date divider is visible<br>`--window ID` CGWindowID (default: largest Discord window) | Saves the Discord window to the next `NNNN.png` with `screencapture` (needs Screen Recording permission for the calling app), OCRs it, caches lines in `NNNN.lines.json`, prints one status line. Drops a shot identical to the previous one (`SAME`). |
| `ocr <folder>` | `-o/--out FILE` output path (default `<folder>.txt`)<br>`--roi x0,y0,x1,y1` crop as fractions of the image (default `0.17,0.07,0.83,0.935`, Discord's message pane)<br>`--chronological` file names already sort oldest-first | OCRs every `.png/.jpg` in the folder, orders them oldest-first, removes lines that overlap between consecutive shots, writes one transcript. |
| `state get [channel]` | | Prints the whole state JSON, or one channel's `last_run` date (falls back to `default_since`). |
| `state set <channel>` | `--date YYYY-MM-DD` (default today) | Records the run date. |

## Capture conventions (used by the skill)
- Start at the newest message, then repeat: `capture` → scroll up (`dy -20` over the message
  pane, about 85% of a screen) until `capture` prints `STOP`.
- Screenshots never pass through the agent's context, so a month of a busy channel is cheap.
- File names sort newest-first (`0001.png` newest); `ocr` reverses them.
- Default OCR crop assumes the Discord window's usual layout (sidebars and member list cropped).

## Last run
The last run date per channel lives in `data/state.json` (gitignored so weekly runs
don't need a commit). Check it with `./discord-digest state get`. It is only a log:
it does not set the start date of the next digest.
