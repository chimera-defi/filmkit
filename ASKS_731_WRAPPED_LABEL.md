# ASKS 731 fix 7 — wrapped demo label

Existing fix: none found in lane refs or commit messages; no `lane/` directory exists in this worktree.
Output: `/home/agents/.sessions/iris-orch-1214/recaps-731/wrapped/wrapped-demo.mp4`
Contact sheet: `/home/agents/.sessions/iris-orch-1214/recaps-731/wrapped/sheet.png` (one 390 px-wide frame per slide, 8/8 inspected)
ffprobe line: `1080,1920` then `24.000000`
Required check run: `ffprobe -v error -show_entries stream=width,height:format=duration -of csv=p=0 /home/agents/.sessions/iris-orch-1214/recaps-731/wrapped/wrapped-demo.mp4`
Label seen on 8/8 slides: yes; readable at 390 px wide and covers no slide text. Frame 0 also carries it (`review/frame0-390.png`, `review/label-crops.png`).
Cuts/track: scene cuts remain at 3, 6, 9, 12, 15, 18 and 21 s; decoded audio sha256 matches the source mp4 (`b9ae6dc78cf78502d4c074bc3d6f33dafb108842320fa89561d7b8ee61a9efa1`).
Render run: `PYTHONDONTWRITEBYTECODE=1 python3 -m filmkit render /home/agents/.sessions/iris-orch-1214/recaps-731/wrapped --preset final`
Render checks: duration, video, frames, audio, loudness, frame 0 and black frames passed; pops/continuity are the known beat-pulse and deliberate palette-cut flags.
Not run: film-kit pytest/Node suites (no film-kit source changed); no media generation or model calls.
