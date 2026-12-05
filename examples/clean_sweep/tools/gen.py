# Every paid asset for CLEAN SWEEP, by stage: python3 tools/gen.py sheets|pilot|keys|clips [names...]
# Run from examples/clean_sweep with the kit importable (PYTHONPATH=<kit>). Key: GEN_API_KEY or ~/secrets/apimart_api_key.
# gpt-image-2 about $0.0085 an image, MiniMax-Hailuo-2.3-Fast $0.1488 a 6 s clip (APIMart, 2026-12). Caps stop overspend.
import sys, concurrent.futures as cf
from filmkit.gen.gen import Gen
g = Gen(out="art", log="cost.log", cap=2.0, cap_video=1.8)

LOOK = ("Photorealistic cinematic film still, Unreal Engine 5 render quality, anamorphic 35mm lens, shallow depth of field, "
        "volumetric light, high detail. ")
NOTXT = " No text, no letters, no numbers, no logos anywhere; every screen, sign and hologram is abstract shapes and light only."
JAN = ("a slim humanoid municipal service robot: glossy safety-orange shell panels over dark graphite joints, a rounded head "
       "with one black glass visor holding two round eye lenses, a white reflective stripe across the chest")
GUN = ("a bulky boxy old-model military robot: olive-drab green armour with chipped paint and rust, yellow-and-black hazard "
       "stripes on both shoulders, a boxy head with one round red eye, carrying a heavy rotary gun")
TRUCK = ("a huge autonomous garbage truck with no cab windows: white body with orange stripes, a wide blank black LED panel "
         "across the whole front, an amber light bar on the roof, twin chrome air horns on top")
DRONE = ("a sleek fixed-wing surveillance drone: matte white body and long straight wings, a thin cyan light strip along the "
         "wing edges, a dark glossy nose dome with two round camera lenses side by side")
CITY = ("a futuristic megacity in bright daytime: glass high-rise towers, pink and cyan neon signs, giant floating holographic "
        "displays of abstract glowing shapes between the towers, teal sky with haze")
MAG = " Plain flat pure magenta (#ff00ff) background, nothing else, the whole object in frame with margin, no shadow on the ground."
S = {"jan": "art/sheet_jan.png", "gun": "art/sheet_gun.png", "truck": "art/sheet_truck.png", "drone": "art/sheet_drone.png"}
IMG = dict(model="gpt-image-2", est=0.01)

SHEETS = {
    "sheet_jan": ("Character model sheet, photorealistic Unreal Engine 5 render on a plain light grey studio background: " + JAN +
                  ". Show the same robot four times: front view, side view, three-quarter back view, and a close-up of the head "
                  "with the black visor and two black eye lenses. It holds a long grey push broom in the front view." + NOTXT, [], "16:9"),
    "sheet_gun": ("Character model sheet, photorealistic Unreal Engine 5 render on a plain light grey studio background: " + GUN +
                  ". Show the same robot three times: front view, side view, and a close-up of the head with its one red eye." + NOTXT, [], "16:9"),
    "sheet_truck": ("Vehicle model sheet, photorealistic Unreal Engine 5 render on a plain light grey studio background: " + TRUCK +
                    ". Show it twice: a three-quarter front view and a side view." + NOTXT, [], "16:9"),
    "sheet_drone": ("Vehicle model sheet, photorealistic Unreal Engine 5 render on a plain light grey studio background: " + DRONE +
                    ". Show it three times: a view from directly behind and slightly above, a three-quarter front view, and a "
                    "close-up of the nose dome with the two lenses." + NOTXT, [], "16:9"),
}
# keys: name -> (prompt, refs, size); filled in after the sheets are approved
KEYS = {
    "k01": (LOOK + "Aerial view flying forward low over the rooftops of " + CITY + ". The camera is high above the streets, looking "
            "forward and slightly down along a wide avenue between the towers, deep perspective to the horizon. Empty sky in the "
            "upper middle of the frame. No aircraft, no drone in the image." + NOTXT, [], "16:9"),
    "k02s": ("The same drone as the reference sheet, seen from directly behind and slightly above, flying level, wings straight, "
             "photorealistic Unreal Engine 5 render, soft daylight from above." + MAG + NOTXT, [S["drone"]], "16:9"),
    "k02": ("The same drone as the reference sheet, three-quarter front view from its left side, close, flying and banking "
            "gently, its dark nose dome with two round lenses facing the camera, photorealistic Unreal Engine 5 render, bright daylight."
            + MAG + NOTXT, [S["drone"]], "16:9"),
    "k04": (LOOK + "Top-down view from a drone high above a busy neon-lit street in a futuristic city in daytime: wet pavement, "
            "crosswalk stripes, many pedestrians in colourful modern clothes walking in different directions, well spaced; on "
            "the sidewalk on the right side one orange service robot (the same robot as the reference sheet) sweeps with a long "
            "push broom. Pink and cyan neon reflections on the ground." + NOTXT, [S["jan"]], "16:9"),
    "k05": (LOOK + "Tall vertical frame looking straight up a canyon street of " + CITY + ": at the top, tower tops, holographic "
            "displays and sky; in the middle, neon signs on the building faces; at the very bottom, street level, the same orange "
            "service robot as the reference sheet sweeps litter on the sidewalk with a long push broom, seen from the front, its "
            "black visor and two black eye lenses." + NOTXT, [S["jan"]], "2:3"),
    "k06": (LOOK + "Medium shot at street level: the same orange service robot as the reference sheet sweeps crumpled paper cups "
            "and wrappers on a wet neon-reflecting sidewalk with its long grey push broom; the robot stands in the left half of "
            "the frame, looking down at the litter, black visor with two black eye lenses; the right third of the frame is a dark "
            "out-of-focus storefront. Daytime city, pink and cyan neon, shallow depth of field." + NOTXT, [S["jan"]], "16:9"),
    "k07": (LOOK + "Low-angle medium close shot: the same orange service robot as the reference sheet stands on the street holding "
            "its long grey push broom in both hands, head tilted slightly down, black visor with two black eye lenses; behind it "
            "glass towers and a teal sky with a floating hologram, out of focus." + NOTXT, [S["jan"]], "16:9"),
    "k08": (LOOK + "Extreme close-up, front on, of the same orange service robot's head as the reference sheet: the rounded glossy "
            "orange helmet, the black glass visor with two round eye lenses, both lenses dead black and dark; centred, "
            "symmetrical, the visor fills the middle of the frame; out-of-focus teal sky and neon behind." + NOTXT, [S["jan"]], "16:9"),
    "k09": (LOOK + "Wide shot of a futuristic city street in daytime with neon signs: eight identical orange service robots (the "
            "same robot as the reference sheet) stand spread along both sidewalks holding their push brooms, every one of them "
            "frozen with its head tilted up to the sky, their two round eye lenses glowing bright white; a few human pedestrians "
            "stop and stare at them." + NOTXT, [S["jan"]], "16:9"),
    "k10": (LOOK + "Low-angle wide shot: the same huge autonomous garbage truck as the reference sheet stands in the middle of a "
            "futuristic city intersection, front facing the camera, its wide front LED panel blank and black, its amber roof light "
            "bar on, twin chrome air horns on top; orange service robots stand around it looking at it; towers and neon behind, "
            "daytime." + NOTXT, [S["truck"]], "16:9"),
    "k11": (LOOK + "Wide view of a futuristic city skyline in daytime seen from a street: a gigantic orange fireball explosion "
            "erupts from behind distant glass towers, a shockwave ring of dust, debris flying, black smoke rising, neon signs and "
            "holograms in the foreground." + NOTXT, [], "16:9"),
    "k12": (LOOK + "A futuristic city street in chaos, daytime: crowds of terrified people run toward the camera in panic; between "
            "them orange service robots (the same robot as the reference sheet, eye lenses glowing white) walk calmly away from "
            "the camera toward a huge column of black smoke and fire at the far end of the street; overturned cart, papers flying, "
            "neon signs." + NOTXT, [S["jan"]], "16:9"),
    "k14": (LOOK + "A giant industrial warehouse engulfed in fire, flames pouring from its open doors and roof, black smoke filling "
            "the sky; in front of it an army of hundreds of identical orange service robots (the same robot as the reference sheet) "
            "stand assembled in rows; burning robots walk out of the flaming doorway, on fire." + NOTXT, [S["jan"]], "16:9"),
    "k15": (LOOK + "The same old military robot as the reference sheet strides out of a wall of fire from a burning warehouse "
            "doorway, flames licking its olive-green armour, firing its heavy rotary gun to the left of the frame, muzzle flash, "
            "sparks; low angle, it towers over the frame." + NOTXT, [S["gun"]], "16:9"),
    "k16": (LOOK + "The same old military robot as the reference sheet collapses to its knees in the fire, its olive-green armour "
            "glowing red hot and sagging, melting metal dripping, its red eye fading, heavy rotary gun dropped beside it, flames "
            "and smoke around." + NOTXT, [S["gun"]], "16:9"),
    "k17": (LOOK + "Inside a giant burning warehouse: orange service robots (the same robot as the reference sheet, eye lenses "
            "white) walk into the flames holding their push brooms, sweeping burning debris; some have fallen and lie burning on "
            "the floor; orange firelight, black smoke, sparks." + NOTXT, [S["jan"]], "16:9"),
    "k18": (LOOK + "A television news studio: a news anchor, a woman in her forties with short dark hair and a navy blazer, sits at "
            "a glossy desk facing the camera, serious; behind her large blank blue screens. Broadcast lighting." + NOTXT, [], "16:9"),
    "k19": (LOOK + "A dimly lit concrete basement: a cluttered desk with one computer monitor facing the camera at a slight angle, "
            "its screen a blank dark green glow; an empty office chair pulled out and turned slightly away from the desk; tangled "
            "cables, a server rack with tiny blinking lights, dust in the air, the monitor the only real light." + NOTXT, [], "16:9"),
}

CL = " Photorealistic, cinematic, natural motion, no text, keep the same robots and their design."
CLIPS = {   # name -> (start image, prompt); MiniMax-Hailuo-2.3-Fast, 6 s
    "c12": ("art/k12c.png", "Panicked people sprint toward the camera and past it, papers blowing through the air; the orange robots "
            "keep walking steadily away from the camera toward the fire and black smoke. Handheld camera slowly pushing forward." + CL),
    "c01": ("art/k01.png", "Smooth fast forward aerial flight over the futuristic city, the camera glides forward and slightly down along "
            "the avenue between the towers, holograms slowly turning, traffic moving far below. No aircraft, no drone appears."
            " Photorealistic, cinematic, no text."),
    "c06": ("art/k06.png", "The orange robot sweeps the paper cups and wrappers with steady strokes of its push broom, litter "
            "sliding across the wet pavement; pedestrians pass in the background. Slow camera push-in." + CL),
    "c07": ("art/k07.png", "The orange robot stops sweeping and lets go of the broom; the broom falls and clatters onto the ground. "
            "Then the robot slowly straightens up and raises its head to look up at the sky. Low static camera." + CL),
    "c09": ("art/k09.png", "All the orange robots stop sweeping at the same moment and slowly tilt their heads up to look at the "
            "sky, their round eye lenses glowing bright white; the people beside them step back, staring. Slow camera push-in." + CL),
    "c11": ("art/k11.png", "The gigantic explosion keeps growing, the fireball billowing upward and outward, a shockwave of dust "
            "rolling between the towers, debris flying, the people in the foreground flinch and turn away. Camera shakes." + CL),
    "c14": ("art/k14.png", "Flames roar from the warehouse; burning robots walk out of the fiery doorway one after another toward "
            "the assembled army of orange robots, which stands still; embers and smoke swirl. Slow camera push-in." + CL),
    "c15": ("art/k15.png", "The old military robot strides forward out of the fire, firing its rotary gun in long bursts to the "
            "left, bright muzzle flashes, shell casings and sparks flying, flames burning on its armour. Low angle, camera shake." + CL),
    "c17": ("art/k17.png", "The orange robots keep sweeping burning debris with their brooms as they walk deeper into the flames; "
            "one of them catches fire, staggers and falls to the floor; fire roars, sparks fly. Slow camera push-in." + CL),
}
def clip(tag, image, prompt): return g.video(tag, prompt, image, model="MiniMax-Hailuo-2.3-Fast", seconds=6, est=0.16)

def par(jobs, fn):
    with cf.ThreadPoolExecutor(4) as ex:
        fs = {k: ex.submit(fn, k, *v) for k, v in jobs.items()}
        for k, f in fs.items():
            try: print(k, "->", f.result(), flush=True)
            except Exception as e: print(k, "FAILED:", e, flush=True)

def img(tag, prompt, refs, size): return g.image(tag, prompt, refs=refs, size=size, **IMG)

if __name__ == "__main__":
    stage, names = sys.argv[1], sys.argv[2:]
    table = {"sheets": SHEETS, "keys": KEYS, "clips": CLIPS}[stage]
    jobs = {k: v for k, v in table.items() if not names or k in names}
    par(jobs, clip if stage == "clips" else img)
