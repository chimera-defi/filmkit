# Every paid asset for CLEAN SWEEP v2, by stage: python3 tools/gen.py sheets|keys|clips [names...]
# Run from examples/clean_sweep with the kit importable (PYTHONPATH=<kit>). Key: GEN_API_KEY or ~/secrets/apimart_api_key.
# Prices measured on APIMart 2026-12: gpt-image-2 $0.0085 an image; clips per CLIPS below. The cap covers the whole film
# (v1 $1.54 + look probe $0.23 + v2 budget $9.00), counted from cost.log.
import sys, concurrent.futures as cf
from filmkit.gen.gen import Gen
g = Gen(out="art", log="cost.log", cap=10.77, cap_video=10.0)

# The look: a live-action feature, not a render (v1's "UE5 render, volumetric, high detail" read as AI slop, 3/10;
# this wording scored 8-8.5/10 in a blind read on the same model).
LOOK = ("A frame from a live-action feature film shot on an ARRI Alexa 35 with vintage anamorphic lenses, Kodak Vision3 film "
        "emulation: soft overcast daylight, muted desaturated palette of wet concrete grey, steel and faded paint, natural "
        "contrast, slight haze in the distance, real-world imperfections: grime, scratches, puddles, litter, mismatched "
        "materials, ordinary people in ordinary clothes. Not CGI, not a render, not a concept-art painting; no glossy plastic "
        "look, no oversaturated colour, no glow on everything. ")
FIRE = LOOK.replace("soft overcast daylight", "harsh firelight against grey smoke and dusk")
NOTXT = " No readable text, letters, numbers or logos anywhere; signs and screens are blank or abstract."
JAN = ("municipal sanitation robot: a slim humanoid with scuffed, dirty safety-orange painted metal shell panels, dark "
       "graphite joints with visible cables, a worn white reflective stripe across the chest, a rounded head with one black "
       "glass visor holding two round eye lenses")
JANS = (" Each robot is a little different: dents, a replaced grey panel, tape, paint worn to bare metal in different places.")
GUN = ("an old military combat robot from an earlier generation: bulky and boxy, olive-drab green armour with chipped paint "
       "and rust streaks, faded yellow-and-black hazard stripes on both shoulders, a small boxy head with one round red eye, "
       "a heavy rotary gun as its right arm")
TRUCK = ("a huge autonomous municipal garbage truck with no cab and no windows: dirty white body with faded orange stripes, a "
         "wide blank black LED panel across the whole front, an amber light bar on the roof, twin chrome air horns on top, "
         "road grime on the lower panels")
DRONE = ("a fixed-wing surveillance drone the size of a small plane: matte light-grey composite body, long straight wings, "
         "a pusher propeller at the tail, a dark glass sensor dome under the nose holding two round camera lenses, small "
         "panel seams and weathering")
CITY = ("a dense future megacity on an overcast day: grey concrete and glass towers, elevated walkways, a few faded neon "
        "tubes switched off in daylight, a couple of huge thin holographic advertisement panels hanging between towers, "
        "faint and translucent in the daylight, showing abstract colour shapes")
MAG = " Plain flat pure magenta (#ff00ff) background, nothing else, the whole object in frame with margin, no shadow."
S = {"jan": "art/sheet_jan.png", "gun": "art/sheet_gun.png", "truck": "art/sheet_truck.png", "drone": "art/sheet_drone.png"}
IMG = dict(model="gpt-image-2", est=0.01)
SAME = " (the same robot design as the reference photos)"

SHEETS = {
    "sheet_jan": ("Three documentary reference photographs side by side, taken in a dim municipal depot with overcast light from "
                  "a roller door: the same " + JAN + ", shown standing front view holding a long worn push broom, side view, "
                  "and back view. Real photograph, not a render." + NOTXT, [], "16:9"),
    "sheet_gun": ("Two documentary reference photographs side by side, taken in a scrapyard on an overcast day: " + GUN +
                  ", front view and side view. Real photograph, not a render." + NOTXT, [], "16:9"),
    "sheet_truck": ("Two documentary reference photographs side by side on a grey city street on an overcast day: " + TRUCK +
                    ", three-quarter front view and side view. Real photograph, not a render." + NOTXT, [], "16:9"),
    "sheet_drone": ("Three documentary reference photographs side by side, on an airfield apron on an overcast day: " + DRONE +
                    ", seen from directly behind and above, three-quarter front view, and a close-up of the sensor dome with its "
                    "two lenses. Real photograph, not a render." + NOTXT, [], "16:9"),
}
KEYS = {   # name -> (prompt, refs, size). Eyes: black lenses up to k08, white from k09 on.
    "k01": (LOOK + "Aerial shot flying forward low over the rooftops of " + CITY + ", looking forward and slightly down along a "
            "wide avenue between the towers, deep perspective to a hazy horizon. Empty sky in the upper middle of the frame. "
            "No aircraft in the image." + NOTXT, [], "16:9"),
    "k02s": ("The same drone as the reference photos, seen from directly behind and slightly above, flying level in mid-air, wings "
             "straight, landing gear fully retracted with nothing hanging below the body, photographed in soft overcast daylight, real object, matte surfaces." + MAG + NOTXT, [S["drone"]], "16:9"),
    "k02": ("The same drone as the reference photos, three-quarter front view from its left side, close, banking gently in mid-air, landing gear fully retracted with nothing hanging below, its "
            "dark sensor dome with two round lenses facing the camera, photographed in soft overcast daylight, real object."
            + MAG + NOTXT, [S["drone"]], "16:9"),
    "k04": (LOOK + "Straight top-down view from high above a busy pedestrian crossing in a grey future city: wet asphalt, "
            "worn crosswalk stripes, puddles, about twenty pedestrians in ordinary dark and muted clothes with umbrellas and "
            "bags walking in different directions, well spaced; on the sidewalk at the right edge one " + JAN + SAME +
            " sweeps with a long push broom, seen from above." + NOTXT, [S["jan"]], "16:9"),
    "k05": (LOOK + "Tall vertical frame looking straight up a canyon street of " + CITY + ": tower tops and a hanging hologram "
            "at the top, building faces with switched-off neon in the middle, and at the bottom, street level, one " + JAN +
            SAME + " sweeping litter on the sidewalk, seen from the front, black visor with two black eye lenses." + NOTXT,
            [S["jan"]], "2:3"),
    "k06": (LOOK + "Medium shot at street level: one " + JAN + SAME + " sweeps crumpled paper cups and wrappers on a wet "
            "sidewalk with its long worn push broom, looking down at the litter, black visor with two black eye lenses; the "
            "robot stands in the left half of the frame; the right third is a dark out-of-focus shuttered storefront; "
            "pedestrians blurred behind. Shallow depth of field." + NOTXT, [S["jan"]], "16:9"),
    "k07": (LOOK + "Low-angle medium close shot: one " + JAN + SAME + " stands on the street holding its long push broom in "
            "both hands, head tilted slightly down, black visor with two black eye lenses; behind it grey towers and an "
            "overcast sky, out of focus." + NOTXT, [S["jan"]], "16:9"),
    "k08": (LOOK + "Extreme close-up, front on, of the head of one " + JAN + SAME + ": the scuffed orange helmet, the black "
            "glass visor with two round eye lenses, both lenses dead black; centred, the visor fills the middle of the frame; "
            "rain drops and grime on the glass; out-of-focus grey street behind." + NOTXT, [S["jan"]], "16:9"),
    "k09": (LOOK + "Wide street-level shot of a dense future city street (grey towers, a few faded neon tubes switched off in "
            "daylight, one thin flickering holographic panel): six municipal sanitation robots" + SAME + " stand spread along "
            "both sidewalks holding long worn push brooms, every one frozen with its head tilted up to the sky, eye lenses "
            "glowing pure white. A handful of pedestrians have stopped and stare at them. The robots are at different "
            "distances, the nearest one large in the left foreground, slightly out of focus." + JANS + NOTXT, [S["jan"]], "16:9"),
    "k10": (LOOK + "Low-angle wide shot: " + TRUCK + " (the same truck as the reference photos) stands in the middle of a grey "
            "city intersection, front facing the camera, its LED panel blank and black, amber roof lights on; three municipal "
            "sanitation robots" + SAME + " stand around it looking at it; towers behind." + NOTXT,
            [S["truck"], S["jan"]], "16:9"),
    "k11": (LOOK + "Wide view down a grey city street: far away behind the towers a gigantic explosion erupts, a fireball "
            "and a rising column of black smoke, a dust shockwave rolling between the buildings; pedestrians in the foreground "
            "turn towards it, small against the scale." + NOTXT, [], "16:9"),
    "k12": (LOOK + "A grey city street in chaos: crowds of frightened people run toward the camera, some looking back; between "
            "them municipal sanitation robots" + SAME + ", eye lenses glowing white, walk calmly away from the camera toward a "
            "huge column of black smoke and fire at the far end of the street; an overturned cart, papers in the air. Handheld "
            "feel, motion blur on the runners." + JANS + NOTXT, [S["jan"]], "16:9"),
    "k12b": (LOOK + "A grey city street in chaos, camera at head height behind a line of municipal sanitation robots" + SAME +
             ": we see only their backs, rear armour and the backs of their helmets, brooms in hand, as they walk away from us "
             "down the middle of the street toward a huge column of black smoke and fire at the far end. Between them, frightened "
             "people run the other way, toward the camera, faces visible, some looking back over their shoulders; an overturned "
             "cart, papers in the air. Handheld feel, motion blur on the runners." + JANS + NOTXT, [S["jan"]], "16:9"),
    "k14": (FIRE + "A huge concrete-and-steel municipal depot warehouse on fire at dusk, flames pouring from the open loading "
            "bays and the roof, thick black smoke, heat shimmer; in the foreground a crowd of municipal sanitation robots" + SAME +
            " stand in loose uneven groups watching, backlit by the fire, embers drifting; two robots walk out of the burning "
            "doorway with flames on their shoulders. Shot from low behind the crowd." + JANS + NOTXT, [S["jan"]], "16:9"),
    "k15": (FIRE + GUN + " (the same robot as the reference photos) strides out of the burning warehouse doorway through smoke, "
            "flames on its armour, its rotary gun raised and aimed to the left of the frame; low angle, it towers over the "
            "frame; burning debris around." + NOTXT, [S["gun"]], "16:9"),
    "k15r": (FIRE + "Reverse view from behind a burning warehouse doorway: a loose crowd of municipal sanitation robots" + SAME +
             " stands on the wet depot yard facing the camera, backlit by grey dusk, some stepping back; sparks bounce off the "
             "ground near them; smoke drifting across." + JANS + NOTXT, [S["jan"]], "16:9"),
    "k16": (FIRE + GUN + " (the same robot as the reference photos) has sunk to its knees in the fire, its armour glowing dull "
            "red with heat, the shoulders starting to sag, its red eye dim, the rotary gun hanging; flames and smoke around."
            + NOTXT, [S["gun"]], "16:9"),
    "k17": (FIRE + "Inside a giant burning warehouse: municipal sanitation robots" + SAME + ", eye lenses white, walk into the "
            "flames holding their push brooms, sweeping burning debris; two have fallen and lie burning on the floor; "
            "firelight, black smoke, sparks." + JANS + NOTXT, [S["jan"]], "16:9"),
    "k18": (LOOK.replace("soft overcast daylight", "television studio lighting") + "A television news studio: a news anchor, "
            "a woman in her forties with short dark hair and a navy blazer, sits at a desk facing the camera, serious; behind "
            "her large blank blue screens. Natural skin texture." + NOTXT, [], "16:9"),
    "k19": (LOOK.replace("soft overcast daylight", "darkness lit only by one monitor") + "A concrete basement: a cluttered desk "
            "with one computer monitor facing the camera at a slight angle, its screen a blank dark green glow; an empty office "
            "chair pulled out and turned slightly away from the desk; tangled cables, a server rack with tiny blinking lights, "
            "dust in the air." + NOTXT, [], "16:9"),
    "k19b": (LOOK.replace("soft overcast daylight", "darkness lit only by one monitor") + "The same basement as the reference "
             "photo, same camera, same desk, monitor, chair and rack in the same places, but deserted: no people anywhere, "
             "the far end of the room is empty and dark, dust in the air." + NOTXT, ["art/k19.png"], "16:9"),
}

CL = (" Live-action film footage, natural physical motion, real weight, keep every robot's design exactly, no morphing, "
      "no extra limbs, no text appears.")
# clip name -> (start image, prompt, model, seconds). Prices: Hailuo-2.3-Fast $0.1488 / 6 s; kling-v3 std ~$0.54 / 5 s;
# seedance-2.5 ~$0.217 a second at 720p (the three hardest shots).
CLIPS = {
    "c01": ("art/k01.png", "Smooth forward aerial flight over the city, gliding forward and slightly down along the avenue "
            "between the towers, the hologram panels shimmer, traffic moves far below. No aircraft appears." + CL,
            "MiniMax-Hailuo-2.3-Fast", 6),
    "c06": ("art/k06.png", "The robot sweeps the cups and wrappers with steady strokes of its broom, litter sliding across the "
            "wet pavement; pedestrians pass behind. Slow camera push-in." + CL, "kling-v3", 5),
    "c07": ("art/k07.png", "The robot stops sweeping and lets go of the broom; the broom falls and clatters onto the ground. Then "
            "the robot slowly straightens up and raises its head to look up at the sky. Low static camera." + CL,
            "kling-v3", 5),
    # c07s: probe 12-05 (Rook approved $1.09): does seedance keep the hand and the broom handle as separate objects?
    "c07s": ("art/k07.png", "The robot stops sweeping. Its metal fingers open one by one and separate cleanly from the wooden "
             "broom handle; the broom tips over and falls, clattering onto the wet ground. Then the robot slowly straightens "
             "up and raises its head to look up at the sky. Low static camera." + CL, "seedance-2.5", 5),
    "c09": ("art/k09.png", "The robots stay frozen, heads tilted up to the sky, white eyes steady; the people beside them slowly "
            "step back, staring. Slow camera push-in." + CL, "kling-v3", 5),
    "c11": ("art/k11.png", "The explosion keeps growing, the fireball billowing upward, the dust shockwave rolling between the "
            "towers toward the camera, debris falling, the people in the foreground flinch and turn away. Camera shake." + CL,
            "MiniMax-Hailuo-2.3-Fast", 6),
    "c12": ("art/k12.png", "Panicked people sprint toward the camera and past it, papers blowing; the robots keep walking steadily "
            "away from the camera toward the fire and smoke. Handheld camera slowly pushing forward." + CL, "kling-v3", 5),
    "c12b": ("art/k12b.png", "The robots walk steadily away from the camera toward the fire and smoke, their backs to us; "
             "panicked people sprint the other way, toward the camera and past it, papers blowing. Handheld camera following "
             "the robots." + CL, "kling-v3", 5),
    "c14": ("art/k14.png", "Flames roar from the warehouse; the two burning robots walk out of the doorway toward the watching "
            "crowd of robots, which stands still; embers and smoke swirl. Slow camera push-in." + CL, "kling-v3", 5),
    "c15": ("art/k15.png", "The old military robot strides forward out of the fire with heavy steps, firing its rotary gun in "
            "bursts to the left, bright muzzle flashes, spent casings and sparks flying, flames on its armour. Low angle, "
            "camera shake." + CL, "seedance-2.5", 5),
    "c16": ("art/k16.png", "The kneeling old military robot slowly melts in the heat: its armour glows brighter red, the "
            "shoulders and head sag and droop, molten metal drips, the red eye flickers and goes dark, and it slumps forward. "
            "Static camera, flames around." + CL, "seedance-2.5", 5),
    "c17": ("art/k17.png", "The robots keep sweeping burning debris as they walk deeper into the flames; one catches fire, "
            "staggers and falls; fire roars, sparks fly. Slow camera push-in." + CL, "seedance-2.5", 5),
}

def par(jobs, fn):
    """Run jobs 4 at a time; return the names that failed."""
    failed = []
    with cf.ThreadPoolExecutor(4) as ex:
        fs = {k: ex.submit(fn, k, *v) for k, v in jobs.items()}
        for k, f in fs.items():
            try: print(k, "->", f.result(), flush=True)
            except Exception as e: print(k, "FAILED:", e, flush=True); failed.append(k)
    return failed

def img(tag, prompt, refs, size): return g.image(tag, prompt, refs=refs, size=size, **IMG)
def clip(tag, image, prompt, model, seconds):
    return g.video(tag, prompt, image, model=model, seconds=seconds, est={"seedance-2.5": 1.1, "kling-v3": 0.6}.get(model, 0.16))

if __name__ == "__main__":
    stage, names = sys.argv[1], sys.argv[2:]
    table = {"sheets": SHEETS, "keys": KEYS, "clips": CLIPS}[stage]
    jobs = {k: v for k, v in table.items() if not names or k in names}
    # a key whose refs name another key's output (k19b -> art/k19.png) waits for a second pass
    outs = {f"art/{k}.png" for k in jobs}
    later = {k: v for k, v in jobs.items() if stage == "keys" and outs & set(v[1])}
    failed = par({k: v for k, v in jobs.items() if k not in later}, clip if stage == "clips" else img)
    blocked = [k for k, v in later.items() if any(f"art/{d}.png" in v[1] for d in failed)]
    if blocked: print("skipped, a reference failed:", ", ".join(blocked), flush=True)
    failed += blocked + (par({k: v for k, v in later.items() if k not in blocked}, img) if later else [])
    sys.exit(1 if failed else 0)
