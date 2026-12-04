# J4: Deep Dream look keyframes from the bright k3b frame. Run from the film folder with PYTHONPATH=<kit>.
from filmkit.gen.gen import Gen
g = Gen(out="art", log="audio/cost.log", cap=3.0, cap_video=1.5)
P = ("Transform this exact image into a classic Google DeepDream hallucination (2015 inceptionism): keep the composition, the girl, the fox and the big glowing lantern in place and readable, "
     "but every surface sprouts the network's dreams: hundreds of small eyes with pupils, dog and fox faces, bird heads and ornate pagoda and fractal temple shapes growing out of the fur, the raincoat, the lantern ribs and the rain, "
     "in swirling psychedelic rainbow colour, glowing, extremely detailed, vivid and bright. Vertical 4:5 frame, no text.")
for k, extra in (("j4a", ""), ("j4b", " Strongest dream: the lantern itself is covered in staring eyes and tiny fox faces."), ("j4c", " Subtler dream: the girl's and fox's faces stay clean and clear, the dream grows in the lantern, the sky and the rain.")):
    g.image(k, P + extra, refs=["art/k3b.png"], model="gpt-image-2", size="4:5", est=0.01)
import sys
if len(sys.argv) > 1 and sys.argv[1] == "video":
    g.video("j4v", "Deep Dream hallucination in motion: slow steady push-in toward the big glowing lantern; the hundreds of small eyes blink and look around, the tiny dog and fox faces and pagoda shapes crawl and morph across the lantern, fur and raincoat; the candle flame pulses with rainbow light; rain streaks swirl. The girl's and the fox's faces stay recognisable. Psychedelic, bright, vivid.",
            "art/j4b.png", model="kling-v3", seconds=5, est=0.4)
