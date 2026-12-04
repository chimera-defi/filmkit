from filmkit.gen.gen import Gen
g = Gen(out="art", log="audio/cost.log", cap=3.0, cap_video=1.0)
P = "Sprite sheet on a plain white background, 4 frames in one row, evenly spaced, same size, no overlap, no text: a run cycle in side view facing right, flat black-and-white cartoon with thick clean outlines. "
g.image("run_girl", P + "A girl about nine with a short bob and a raincoat and rubber boots running.", refs=["art/flat_sheet.png"], model="gpt-image-2", size="16:9", est=0.01)
g.image("run_fox", P + "A small fox with a white-tipped bushy tail running at full stretch.", refs=["art/flat_sheet.png"], model="gpt-image-2", size="16:9", est=0.01)
