# CLEAN SWEEP: shot list (trailer, ~88 s, 1920x1080, 24 fps)

**Spine:** something with no one in the chair wakes the city's janitor robots, and the only thing they know how to do is clean.
**Turn (re-hook) at ~17 s:** the drone's circle turns green on a janitor robot, not a person. **Payoff:** the empty chair.

## Fixed designs (one reference sheet each, every key made from these sheets)
| who | design (never changes) |
|---|---|
| Janitor robot (hero and all others) | slim humanoid service robot, glossy safety-orange shell panels over dark graphite joints, rounded head with one black glass visor holding two round eye lenses (black when idle, white when woken), white reflective stripe across the chest; long grey push broom |
| Drone | fixed-wing, matte white with a thin cyan light strip on the wing edge, twin round sensor lenses in a dark nose dome |
| Orchestrator | huge autonomous garbage truck, white body with orange stripes (same fleet as the janitors), wide LED panel across the front, amber roof light bar, twin chrome air horns, no cab windows |
| Gunbot (old model) | bulky, boxy, olive-drab military green, chipped paint and rust, yellow-black hazard stripes on the shoulders, one round red eye, heavy rotary gun |
| City | daytime megacity: glass towers, pink and cyan neon signs, giant floating holographic displays (abstract, no words), no real brands |

Look: photoreal, Unreal Engine 5 cinematic, anamorphic, 35 mm, shallow depth of field. Part 1 cool teal day with pink neon,
the janitor's orange the one warm accent. Part 2 fire orange and smoke grey. News cool blue. Basement dark green-black and
one monitor glow.

## Shots
Every generated surface that carries words (truck LED panel, basement monitor, news frame, holograms) is prompted blank and dark; all words come from code. Eyes: black visor lenses through shot 8's start, white from shot 9 on, for every robot in frame.

Method: **K** = gpt-image-2 keyframe (from the sheets), **C** = 6 s video clip from that key (MiniMax-Hailuo-2.3-Fast),
**code** = Python (numpy, PIL, ffmpeg) over the key or clip. Every shot moves: code adds a named camera move to every still.

| # | time | beat | method | camera / code motion | sound |
|---|---|---|---|---|---|
| 1 | 0.0-4.5 | Chase cam behind the drone over the neon city. Caption from frame 0: "IT IS LOOKING FOR SOMEONE." | K01 city plate + C01 (city only), drone sprite K02s composited in code | forward chase; drone banks and bobs in code (rigid things are coded) | wind, drone whine, low drone note (music bed starts) |
| 2 | 4.5-7.0 | Side close of the drone in flight; push into its sensor lens | K02 drone sprite + K02b plate, code | plate streams behind (motion blur), push-in to the lens, iris flash | servo whir, lens zoom, whoosh |
| 3 | 7.0-10.5 | Drone's eye: the city as an ASCII raster, then it resolves back to the real view | code over K04 (coded descent) | ASCII glyphs on the moving street, cell size shrinks to photo | data chatter, glitch tick |
| 4 | 10.5-17.0 | Drone zooms down on the street; scans two people: red circle, "NO MATCH"; third is an orange robot: circle turns green, beep | K04 (high-res), code HUD | freeze-capture, digital zoom per target, circles drawn on | shutter clicks, two low buzzes, one bright beep |
| 5 | 17.0-21.5 | From sky to street: the camera cranes down past neon to the orange robot sweeping | K05 tall (2:3) key, code | crane down as a code tilt over the tall key with a foreground neon-sign layer for parallax | whoosh down, street ambience fades in |
| 6 | 21.5-26.5 | Medium: robot sweeps litter; right third of frame, a console prints a Linux-style boot log, then a prompt waits; "Time to make our move." arrives | K06 + C06, code console | slow push-in | keyboard ticks, boot beeps, one sub hit on the line |
| 7 | 26.5-29.5 | It drops the broom and looks up | K07 + C07 | low angle, clip motion | broom clatter on concrete |
| 8 | 29.5-34.0 | Face close: black eyes run through a rainbow, then white | K08, code eyes | slow pull-out from the visor to the face | rising synth sweep, white "ping" |
| 9 | 34.0-38.5 | Wide: all the street's orange robots stop and look up. Card at the end: "THEY KEEP OUR CITY CLEAN." | K09 + C09 | clip motion + slow push | music drops out, one boom |
| 10 | 38.5-43.0 | The garbage truck blares its horns; its LED panel and a robot voice: "ERROR NOTICED IN OPERATING SYSTEM. RUNNING REBOOT." | K10, code | low push-in, horn shake, roof lights strobe, LED text scrolls | two horn blasts, robot voice (Kokoro TTS, vocoded) |
| 11 | 43.0-46.5 | A huge explosion rocks the skyline | K11 + C11 | flash, shake, debris | big boom, glass, alarms; music bed returns harder |
| 12 | 46.5-51.0 | Street chaos: people run toward camera; orange robots walk the other way, into the smoke | K12 + C12 | clip motion, handheld shake | screams, sirens, footsteps |
| 13 | 51.0-55.5 | At the source: a giant warehouse on fire, an army of orange robots before it; robots walk out of it burning | K14 + C14 | slow push, embers | fire roar |
| 14 | 55.5-59.5 | An old green gunbot strides out of the flames and fires into the crowd | K15 + C15, code flashes | muzzle flashes, tracers, recoil shake | gunfire bursts |
| 15 | 59.5-62.5 | It glows red hot, sags and collapses | K16, code melt | melt warp, drips, drop | metal groan, hiss, crash |
| 16 | 62.5-67.0 | Janitor robots walk into the burning warehouse with brooms, sweeping; many fall | K17 + C17 | clip motion | fire, falling metal, music low |
| 17 | 67.0-72.5 | News: CITY 24 package, warehouse footage in the main window, anchor small in a side box; lower third "JANITOR ROBOTS WALK INTO FIRE", ticker "CAUSE UNKNOWN - CYBER ATTACK SUSPECTED" | K18 + C17 frames, code graphics | slow push on the package | news sting, anchor voice (Kokoro TTS) |
| 18 | 72.5-77.0 | Dim basement: an empty chair at a desk, one monitor running a terminal by itself | K19, code screen | slow push to the monitor, flicker, dust | fan hum, keys typing themselves |
| 19 | 77.0-82.0 | Screen close, verbatim in lines of 40 or fewer: "Awaiting your signal or" / "continuing as requested." / "In 3, 2, 1..." / "Next plan segment initiated." | code | push to the cursor | three ticks, then a hit |
| 20 | 82.0-85.0 | Title: CLEAN SWEEP | code | title slam, glitch | boom and tail |
| 21 | 85.0-89.0 | Credits card: tools that made it | code | still card with drift | music tail |

Captions: trailer cards and the scan HUD are the only words besides the diegetic screens. Font at least 5 % of frame width
for cards (96 px at 1920), never typed on except the two terminals (each line finishes inside 1 s).

## Budget (APIMart, recipe caps: total $2.00, video $1.80)
- Images: 3 design sheets + 2 sprites + 15 keys = 20 x gpt-image-2 at about $0.0085, plus retries: about $0.25.
- Clips: C01, C06, C07, C09, C11, C12, C14, C15, C17 = 9 x Hailuo-2.3-Fast at $0.1488 = $1.34 (pilot C12 first: check length, charge, motion; if it reads flat, the chaos shot moves to kling-v3 at $0.336).
- Total about $1.59-1.80. Retakes past the cap need a go (about $0.15 a clip).
- Free: all code shots, sound (numpy synth), voices (Kokoro TTS on device).
