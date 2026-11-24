| # | What happened | Where | Workaround |
|---|---|---|---|
| 1 | `python3 -m filmkit` fails with "No module named filmkit" from a film dir outside the kit; README says only "export PYTHONPATH" in a code comment | README Quickstart | exported PYTHONPATH=<kit> in every command |
| 2 | `new --brief` pastes the whole brief line (and character text) into plate prompts ("empty plate ... added later: Wide: ... girl walks ..."), so plates and sprites get muddled | filmkit/make.py parse_brief | rewrote every plate/subject prompt in plan.json by hand |
| 3 | Shot files are copied from plan.json once; later plan edits don't reach shots/*.js and `make` never overwrites them | make.py s_plan | deleted shots/*.js and re-ran `make --until plan`; later edited s3.js directly |
| 4 | Plan has no way to add a second sprite per shot (a lantern that leaves the girl's hand), and `make keys` only registers plan-listed art | make.py s_keys, auto.js | generated sprites with a script (scripts/gen4*.py), added them to manifest.json, hand-coded shots/s4.js |
| 5 | Generating a sprite via Gen.image directly does no magenta check; got an opaque black background and key() silently produced an opaque PNG | gen.py / cut.key | re-ran with "MUST be flat magenta" and checked on_key (+$0.0085 wasted x2) |
| 6 | `make` runs 3+ minutes in the foreground with little output, beyond a typical 2 min tool timeout | make.py s_keys | ran it in the background and polled for review/keys.jpg |
| 7 | Review flags pops (10) and continuity (s4) FAIL on a render whose strip looks fine; pops fires on the veo heron wingbeats and dissolves | filmkit.review | inspected strip.jpg by eye; recorded as expected in REPORT.md |
