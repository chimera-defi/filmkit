"""Shot E (13.4-16.6 s, 77 frames): the theft. art/clip_flat_kling.mp4 from 1.8 s, 2-frame white flash in,
Mia's shocked face frozen for the last 12 frames. Run from the film folder: python3 shots/E/render_e.py"""
import os, subprocess, shutil
import numpy as np
from PIL import Image
N, FREEZE, FPS = 77, 12, 24
TMP = "shots/E/_tmp_frames"
if os.path.isdir(TMP): shutil.rmtree(TMP)
os.makedirs(TMP); os.makedirs("build/v4", exist_ok=True)
live = N - FREEZE                                                      # 65 frames of take = 1.8 s .. 4.508 s
subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", "1.8", "-i", "art/clip_flat_kling.mp4", "-frames:v", str(live),
                "-vf", "scale=1080:1350:flags=lanczos", f"{TMP}/s_%04d.png"], check=True)
FLASH = [1.0, 0.5]                                                     # 2-frame white flash in
for i in range(N):
    src = f"{TMP}/s_{min(i, live - 1) + 1:04d}.png"                    # frozen tail repeats the last live frame
    a = np.array(Image.open(src).convert("RGB")).astype(np.float32)
    if i < 2: a = a * (1 - FLASH[i]) + 255 * FLASH[i]
    Image.fromarray(a.astype(np.uint8)).save(f"{TMP}/{i:04d}.png")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", str(FPS), "-i", f"{TMP}/%04d.png", "-c:v", "libx264", "-crf", "14",
                "-preset", "slow", "-pix_fmt", "yuv420p", "-r", str(FPS), "build/v4/E.mp4"], check=True)
shutil.rmtree(TMP)
