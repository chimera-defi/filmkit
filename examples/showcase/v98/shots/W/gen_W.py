# Lantern on the water: new 5 s take. Run from the film folder with PYTHONPATH=<kit>.
from filmkit.gen.gen import Gen
g = Gen(out="art", log="audio/cost.log", cap=1.0, cap_video=1.0)
REAL = "Photorealistic live-action film still, 35mm, natural dusk light, shallow depth of field. "
g.image("w1", REAL + "Lake shore at dusk, pebbles and fallen maple leaves, many small floating lanterns far out on the water. Seen from behind and slightly above, a real nine-year-old girl with a short black bob, yellow raincoat, red rubber boots, crouched at the water's edge, both hands just letting go of a big glowing round orange paper lantern with a lit candle inside, which now floats on the calm water a short way out, its warm light reflecting in long ripples; beside her a real red fox with a white-tipped tail sits watching the lantern. The lantern is large and clearly a round paper lantern with ribs and a flat base. Vertical 4:5 frame, no text.",
        refs=["art/look_real.png", "art/k5c.png"], model="gpt-image-2", size="4:5", est=0.05)
g.video("w1v", "Photorealistic live action, static camera. The glowing paper lantern floats on the calm water and drifts slowly away from the shore, bobbing gently, rings of ripples spreading from it, the candle flame flickering. The girl lowers her open hands and watches; the fox sits still, ears twitching. Other lanterns shimmer on the lake.",
        "art/w1.png", model="kling-v3", seconds=5, est=0.4)
