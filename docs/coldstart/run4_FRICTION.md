| what happened | where | workaround |
|---|---|---|
| `kit new` prints "run `python3 -m filmkit make kite`", which fails (No module named filmkit) without install | film-kit CLI hint | used `film-kit/bin/filmkit make` |
| three 0.14 clips = 0.42000000000000004 > cap 0.42, so the third clip was refused ("video cap 0.42 reached") after 2 were paid | filmkit/gen/gen.py:87 float compare | set caps.video to 0.4201 in plan.json; real video spend $0.42 |
| `make --until sheet` runs the paid clips stage first (the sheet is described as free), and blocks past the 2-minute tool timeout | make stage order | ran make in background and polled logs |
| `new` writes caps.renders 2 by default; task needed 1 | plan.json | edited to 1 |
