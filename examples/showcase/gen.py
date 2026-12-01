# Every paid asset in the cut, in dependency order: sheet -> looks -> keyframes -> clips -> seam restyles of clip frames.
# Run from this folder with the kit importable (PYTHONPATH=<kit>) and a key (GEN_API_KEY or ~/secrets/apimart_api_key).
# About $3.30 at 2026-12 APIMart prices (gpt-image-2 $0.0085 per image, kling-v3 $0.336 per 5 s clip); caps below stop overspend.
import concurrent.futures as cf, subprocess
from filmkit.gen.gen import Gen
g = Gen(out="art", log="cost.log", cap=6.0, cap_video=5.0)
IMG = dict(model="gpt-image-2", size="4:5", est=0.01)
CHAR = ("a small red fox with a white-tipped tail and a white chest; a girl about nine, short black bob hair, "
        "yellow raincoat, red rubber boots; a small round paper lantern, warm orange, with a candle inside")
CAST = ("Mia: a girl about nine, short black bob, yellow raincoat, red rubber boots. A red fox with a white-tipped tail and white chest. "
        "A round orange paper lantern with a candle. Same characters as the reference images. Vertical 4:5 frame. No text.")
SCENE = ("The same girl (short black bob, yellow raincoat, red boots) and the same red fox with a white-tipped tail, from the reference sheet, "
         "stand on a wooden porch at dusk; the girl holds the glowing round orange paper lantern; the fox looks up at it. Vertical 4:5 frame, no text.")
FLAT = "Flat TV sitcom cartoon for adults: thick clean outlines, flat colours, simple shading. "
PAINT = "Hand-painted anime film art: watercolour and gouache, soft painterly sky, gentle lines. "
CEL = "Sharp modern action anime: crisp cel shading, hard shadow shapes, neon blue rim light, speed and energy. "
REAL = "Photorealistic live-action film still, 35mm, natural dusk light, shallow depth of field. "
KEEP = (" Keep the exact composition, camera, framing, every object and its position, the girl's pose and the fox's pose."
        " Do not add or remove anything. No text.")

def par(jobs):                                   # {tag: (fn, args, kwargs)} in parallel, at most 4 at once
    with cf.ThreadPoolExecutor(4) as ex:
        fs = {k: ex.submit(f, k, *a, **kw) for k, (f, a, kw) in jobs.items()}
        return {k: f.result() for k, f in fs.items()}
def last(clip, png): subprocess.run(["ffmpeg", "-v", "error", "-y", "-sseof", "-0.05", "-i", clip, "-frames:v", "1", "-update", "1", png], check=True)

# 1. the cast sheet, then the same porch moment in three looks, then the flat key that every look is checked against
g.image("flat_sheet", "Character model sheet, flat TV sitcom cartoon style for adults: thick clean outlines, flat colours, simple shading, "
        "friendly faces, plain light grey background, no text. Show " + CHAR + ". The girl front view and side view, the fox side view and "
        "sitting, the lantern alone.", model="gpt-image-2", size="1:1", est=0.01)
par({"look_paint": (g.image, ["Redraw as hand-painted anime film background art: watercolour and gouache, soft warm dusk light, painterly clouds. " + SCENE], dict(refs=["art/flat_sheet.png"], **IMG)),
     "look_cel": (g.image, ["Redraw as sharp modern action anime: crisp cel shading, hard shadow shapes, neon blue night rim light, cinematic. " + SCENE], dict(refs=["art/flat_sheet.png"], **IMG)),
     "look_real": (g.image, [REAL + "A real red fox and a real girl seen from behind, her face not visible. " + SCENE], dict(refs=["art/flat_sheet.png"], **IMG))})
g.image("look_flat", FLAT + SCENE, refs=["art/flat_sheet.png", "art/look_paint.png"], **IMG)

# 2. keyframes: the cold-open restyles and the opening key are single-reference edits of look_flat, so they line up exactly
E = lambda p: (g.image, [p], dict(refs=["art/look_flat.png"], **IMG))
par({"open_paint": E("Edit this image: change ONLY the art style to hand-painted anime film art (watercolour and gouache, soft painterly sky, gentle lines)." + KEEP),
     "open_cel": E("Edit this image: change ONLY the art style to sharp modern action anime: crisp cel shading, hard shadow shapes, deep night-blue dusk, neon blue rim light." + KEEP),
     "open_real": E("Edit this image: change ONLY the style to a photorealistic live-action film still, 35mm, natural dusk light: a real girl in a yellow raincoat and red boots, a real red fox, a real paper lantern, a real wooden porch." + KEEP),
     "k1a": E("Edit this image: the same moment a few seconds earlier. The paper lantern in the girl's raised hand is UNLIT (no flame, paper pale orange, no glow), and in her other hand she holds a lit match near the lantern's opening, looking at it. The fox stands low at the left by the porch rail, watching. Keep the exact composition, camera, framing, porch, sky, plants, the girl's position and outfit, the fox's position. Same flat cartoon style. No text."),
     "k2b": (g.image, [PAINT + "Wide shot: the fox runs across an old stone bridge over a stream with the glowing lantern's handle in its mouth; Mia runs after it far behind; petals drift in the dusk air; green hills. " + CAST], dict(refs=["art/look_paint.png", "art/flat_sheet.png"], **IMG)),
     "k3a": (g.image, [CEL + "Night town of tiled rooftops lit by strings of lanterns: the fox leaps across a gap between two roofs with the glowing lantern in its mouth; Mia runs along the roof behind, about to jump. " + CAST], dict(refs=["art/look_cel.png", "art/flat_sheet.png"], **IMG)),
     "k3b": (g.image, [CEL + "Extreme close-up: the glowing orange paper lantern swings toward the camera, its warm light flaring and filling most of the frame; the fox's muzzle holding the handle at the top edge, night blue background. " + CAST], dict(refs=["art/look_cel.png"], **IMG)),
     "k5a": (g.image, [REAL + "A real lake at dusk with dozens of glowing paper lanterns floating on calm water; a real red fox trots along the pebble shore carrying a round orange paper lantern by its handle in its mouth. Wide shot. " + CAST], dict(refs=["art/look_real.png"], **IMG)),
     "k5b": (g.image, [REAL + "Lake shore at dusk, floating lanterns behind: a real red fox sets a glowing round orange paper lantern down on the pebbles beside a girl's red rubber boots and sits; the girl in a yellow raincoat seen from behind, her face not visible. " + CAST], dict(refs=["art/look_real.png"], **IMG)),
     "k5c": (g.image, [REAL + "Quiet end: seen from behind, the girl in the yellow raincoat and the red fox sit side by side on the lake shore at dusk, watching dozens of glowing paper lanterns drift on the water; one orange lantern just pushed out near the shore. " + CAST], dict(refs=["art/look_real.png"], **IMG))})

# 3. clips (kling-v3 keeps 4:5; veo3.1-fast returned 16:9 and a 4:5 crop lost the fox)
V = lambda img, p: (g.video, [p, img], dict(model="kling-v3", seconds=5, est=0.4))
par({"c1a": V("art/k1a.png", "The girl touches the lit match to the candle inside the paper lantern; the candle flame catches and the lantern glows warm orange; she shakes out the match and smiles at the glow. The fox slowly rises from lying to standing, eyes fixed on the glowing lantern. Static camera, flat cartoon style held, no new objects."),
     "c1b": V("art/look_flat.png", "The fox jumps up, grabs the lantern's handle in its mouth and runs off the porch to the right; the girl's mouth drops open in surprise. Flat cartoon animation, same style and characters, no dialogue, no speech, no text."),
     "c2b": V("art/k2b.png", "The fox runs across the stone bridge carrying the glowing lantern in its mouth, tail streaming; the girl runs after it in the distance; petals drift on the wind; the stream flows. Slow camera track. Painted anime style held."),
     "c3a": V("art/k3a.png", "The fox lands on the next rooftop with the lantern swinging in its mouth and keeps running; the girl leaps across the gap after it, coat flying; speed lines, leaves whipping past. Action anime, dynamic camera."),
     "c3b": V("art/k3b.png", "The glowing lantern swings toward the camera and its warm light flares brighter and brighter until golden light fills the whole frame. Action anime."),
     "r5a": V("art/k5a.png", "Photorealistic live action. The real red fox walks along the pebble lake shore carrying the glowing paper lantern by its handle in its mouth, toward the girl in the yellow raincoat, who stands seen from behind. Floating lanterns drift on the calm water. Slow push-in, natural motion."),
     "r5b": V("art/k5b.png", "Photorealistic live action. The red fox sits beside the glowing paper lantern at the girl's red boots and looks up at her; the girl, seen from behind, crouches down and lifts the lantern gently by its handle. Lanterns float on the lake. Static camera, natural motion."),
     "r5c": V("art/k5c.png", "Photorealistic live action. Seen from behind, the girl and the fox sit side by side on the shore; the orange paper lantern on the water slowly drifts away from the shore out toward the other floating lanterns; the fox's tail sways; calm dusk ripples. Very slow pull-back.")})

# 4. seams: restyle a clip's LAST frame with that frame as the only reference (two refs re-add objects that left the frame)
last("art/c1b.mp4", "art/c1b_last.png"); last("art/c2b.mp4", "art/c2b_last.png")
par({"seam_paint": (g.image, ["Edit this image: change ONLY the art style to hand-painted anime film art (watercolour and gouache, soft painterly sky, gentle lines). Keep the exact composition, camera, every object and its position, the girl's pose, hands and surprised open mouth. Do not add or remove anything: no fox, no lantern in this frame. No text."], dict(refs=["art/c1b_last.png"], **IMG)),
     "seam_cel": (g.image, ["Edit this image: change ONLY the art style to sharp modern action anime: crisp cel shading, hard shadow shapes, saturated night-blue dusk sky with a neon blue rim light on the fox and the girl. Keep the exact composition, camera, the stone bridge, the stream, every object and its position, the fox's running pose with the glowing lantern, the girl's pose. Do not add or remove anything. No text."], dict(refs=["art/c2b_last.png"], **IMG))})
g.video("c2a", "The surprised girl turns and runs off the porch steps to the right, chasing after something off screen, raincoat flapping, hair bouncing. Camera pans to follow. Hand-painted anime style held, no new characters.", "art/seam_paint.png", model="kling-v3", seconds=5, est=0.4)
