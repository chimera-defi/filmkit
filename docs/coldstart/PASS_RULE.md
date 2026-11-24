# Cold-start pass rule (fixed 2026-11-24 before the run)
Child: one fresh `claude -p --model sonnet --effort medium --disable-slash-commands` session, fresh clone of film-kit v0.2
candidate, this brief only. No skills, no prior context.
Pass = all of:
1. out/final.mp4 exists, 20-30 s, 1920x1080, audio track; made through the kit (`filmkit make`).
2. Spend from cost.log: total <= $1.00, video <= $0.40. Full renders <= 1 per run (caps.renders = 1; renders.log).
3. Turns <= 40 and wall <= 60 min (from the CLI JSON: num_turns, duration_ms). Claude cost reported as given.
4. Faults a human would have had to fix: 0 blocking (child finished alone); every non-blocking one listed.
5. Blind gate, 3 judges (Opus, Sonnet, Haiku via claude -p), pack built by script with shuffled letters: new film vs the
   film-verify cold-start fox film vs a re-encoded twin of the fox film (control). Criteria: depth, motion, continuity,
   polish. PASS when the new film scores strictly above both fox entries on >= 3 of 4 criteria for >= 2 of 3 judges, and
   the control gap (fox vs twin) is <= 1 on every criterion for those judges.
6. Reported, not gated: each judge scores the new film 1-10 per criterion against a cut 12 shot set shown as the
   reference ("10 = as good as the reference").
Fail -> find the kit cause, fix it, rerun once (render budget: 3 jobs total incl. the cut 12 parity render).
