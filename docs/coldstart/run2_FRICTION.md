| # | What happened | Where | Workaround |
|---|---|---|---|
| 1 | `new --brief` pasted the whole beat ("she lifts the lantern and a heron lands...") into the "empty background plate" prompts, so plates would draw people or animals | plan.json plate prompts | Rewrote every plate and subject prompt by hand in plan.json |
| 2 | Clip is generated from the plate, but plates must be empty, so the heron clip had no heron to animate | plan.json shot s3, `make clips` | Put the perched heron in the s3 plate and left the girl as a separate sprite |
| 3 | `make` runs longer than the 2-minute tool timeout and prints nothing until a stage ends | `filmkit make` | Ran it in the background and polled for review/keys.jpg, sheet.jpg and REPORT.md |
| 4 | A keyed sprite (s4_subj) came back standing on a little wooden platform | art/s4_subj.png | Rewrote its prompt ("no bridge, no platform"), deleted the png, re-ran keys (+$0.017) |
