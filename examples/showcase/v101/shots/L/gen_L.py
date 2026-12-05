# L: new 3.5 s take. Run from the film folder with PYTHONPATH=<kit>.
from filmkit.gen.gen import Gen
g = Gen(out="art", log="audio/cost.log", cap=3.0, cap_video=1.0)
REAL = "Photorealistic live-action film still, 35mm, natural dusk light, shallow depth of field. "
g.image("k5d", REAL + "Lake shore at dusk, floating lanterns on the water behind. A real nine-year-old girl with a short black bob, yellow raincoat, red rubber boots, front three-quarter view, laughing with her eyes squeezed shut and arms up, spattered with water; beside her a real red fox with a white-tipped tail shaking its whole body, fur and water flying in a spray. A glowing round orange paper lantern sits dry on the pebbles. Vertical 4:5 frame, no text.",
        refs=["art/look_real.png", "art/k5c.png"], model="gpt-image-2", size="4:5", est=0.01)
g.video("r5d", "Photorealistic live action. The red fox shakes itself dry from nose to tail, water spraying all over the girl, who laughs and flinches with her arms up; the glowing lantern beside them stays dry. Floating lanterns drift on the lake. Static camera, natural motion.",
        "art/k5d.png", model="kling-v3", seconds=5, est=0.4)
