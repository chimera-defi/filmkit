import subprocess, os
env = dict(os.environ, PYTHONPATH=os.environ.get("KIT", "../.."))
def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, env=env); print(cmd[-1], r.returncode, r.stderr[-150:], flush=True)
SC = ("Photorealistic cinematic dark horror film still, 35mm, shallow depth of field, heavy shadows: a pale gaunt bald middle-aged man with a smooth bald scalp, sunken eyes and stubble-free skin, three-quarter side view, sits hunched at a cluttered desk in a pitch-dark basement room, face lit only by the glow of an old CRT computer monitor on the right side of the frame, expression of quiet dread. The monitor screen is one flat solid magenta #ff00ff rectangle, nothing on it. Wide 16:9, desaturated cold teal-black shadows, no text.")
KEEP = "Same exact photoreal scene, camera, composition, lighting and monitor (screen stays flat solid magenta #ff00ff). Change only the man's head hair: "
run(["python3","-m","filmkit","image","gen",SC,"art/scene2_h0.png"])
for n, p in [("scene2_h1","a faint shadow of short dark stubble has begun to grow on his scalp, scalp veins visible."),
             ("scene2_h2","long wet black hair has grown unnaturally to his shoulders, clinging to his face, his eyes wide and unblinking."),
             ("scene2_h3","impossibly long black hair has exploded outward and spills across the desk and keyboard in writhing tangled strands, partly veiling his horrified face.")]:
    run(["python3","-m","filmkit","image","edit","art/scene2_h0.png",KEEP+p,f"art/{n}.png"])
run(["python3","-m","filmkit","image","gen","Photorealistic cinematic dark horror portrait: a pale gaunt bald middle-aged man, sunken eyes, hollow cheeks, dark suit and open collar, shoulders up, facing the camera with a blank unsettling stare, harsh cold side light. Plain flat solid magenta #ff00ff background everywhere, no text, centered.","art/ch6_real.png"])
print("ALLDONE")
