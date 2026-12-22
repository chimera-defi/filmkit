fix
Defect reproduced on 37ea4b9 and was partially fixed by 80be54d: tone lift still used unclamped o["tone"] and ca/grain/yiq/halation amounts were unclamped at strength or explicit amounts >1.
Fixed in f081113: _fin clamps every effect amount (opt * strength) to 1 before use, so tone lift (tone=51/60/100), ca vignette, grain, yiq and halation saturate without extrapolating or inverting; strength<=1 with amounts<=1 is bit-identical.
Test tests/test_paint.py:159 extended to assert monotonic tone at 51/60/100, strength=2 identical to strength=1, each effect amount=2 identical to 1, and ca=10 corners stay positive; passes.
