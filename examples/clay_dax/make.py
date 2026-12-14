"""Render the clay film. usage: make.py --scale 0.5 --out draft.mp4 [--sheet sheet.jpg --times 0,3,...]. nice it; one render at a time."""
import argparse, re, subprocess, sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from clay import Canvas, deepdream
import scenes as S
FPS, DUR, END = 15, 34.0, 30.0
LINES = ['Directed by Iris: Claude Sonnet 5.5', 'Clay, deep dream and sound: code']

def frame(t, s, f):
    c = Canvas(1080, 1350, s, f)
    if t >= END: S.endcard(c, t); return c.img
    if t < 13.4: S.dinner(c, t)
    elif t < 24.0: S.brainworld(c, t)
    else: S.dinner(c, t, closing=True)
    k = float(np.interp(t, [13.3, 15.3, 22.4, 24.0], [0, 1, 1, 0]))
    img = c.img
    if t < 13.4:  # growth of the brain into the dream: start the dream pass as it fills the frame
        k = float(np.interp(t, [13.0, 13.4], [0, 0.5]))
    if k > 0: img = deepdream(img, t, k)
    if 13.4 <= t < 24.0: c.img = img; S.dreamcaps(c, t); img = c.img
    # hit: shake + white pop
    dt = t - 11.66
    if 0 <= dt < 0.6:
        a = 22 * np.exp(-dt * 7) * s; r = np.random.default_rng(f); sx, sy = (r.normal(0, a, 2)).astype(int)
        img = np.roll(img, (sy, sx), (0, 1))
        if dt < 0.17: img = img + (0.9 - dt * 5)
    if 23.85 <= t < 24.2: img = img + 0.5 * (24.2 - t) / 0.35
    # vignette
    H, W = img.shape[:2]; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = 1 - 0.28 * (((xx / W - 0.5) * 2) ** 2 + ((yy / H - 0.5) * 2) ** 2)
    img = img * v[..., None]
    if t > END - 0.5 and t < END: pass
    return np.clip(img, 0, 1)

def measured_gain(wav):
    """Target -16 LUFS with static gain and a -1.5 dBFS sample-peak limiter."""
    fmt = 'aformat=sample_rates=48000:channel_layouts=stereo:sample_fmts=dbl'
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', wav, '-af', f'{fmt},ebur128',
                        '-f', 'null', '-'], capture_output=True, check=True).stderr.decode()
    i = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1])
    return f'{fmt},volume={-16 - i:.2f}dB:precision=double,alimiter=limit=0.84:level=0'

def audio_args(wav):
    return ['-af', measured_gain(wav), '-c:a', 'aac', '-b:a', '192k', '-shortest']

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--scale', type=float, default=0.5); ap.add_argument('--out'); ap.add_argument('--audio')
    ap.add_argument('--sheet'); ap.add_argument('--times', default=''); ap.add_argument('--crf', default='20'); ap.add_argument('--range', default='')
    ap.add_argument('--mux', metavar='VIDEO', help='copy video and attach the measured soundtrack')
    a = ap.parse_args(); s = a.scale
    if a.mux:
        if not a.audio or not a.out:
            ap.error('--mux requires --audio and --out')
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', a.mux, '-i', a.audio,
                        '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'copy',
                        *audio_args(a.audio), a.out], check=True)
        return
    if a.sheet:
        from PIL import Image
        ts = [float(x) for x in a.times.split(',')]; ims = [Image.fromarray((frame(t, s, int(t * FPS)) * 255).astype(np.uint8)) for t in ts]
        n = len(ims); cols = min(n, 6); rows = (n + cols - 1) // cols; w, h = ims[0].size
        sh = Image.new('RGB', (cols * w, rows * h))
        for i, im in enumerate(ims): sh.paste(im, ((i % cols) * w, (i // cols) * h))
        sh.save(a.sheet, quality=88); return
    W, H = int(1080 * s), int(1350 * s); W -= W % 2; H -= H % 2
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{int(1080*s)}x{int(1350*s)}', '-r', str(FPS), '-i', '-']
    if a.audio: cmd += ['-i', a.audio]
    cmd += ['-vf', f'fps=30,crop={W}:{H}', '-c:v', 'libx264', '-preset', 'medium', '-crf', a.crf, '-pix_fmt', 'yuv420p']
    if a.audio: cmd += audio_args(a.audio)
    cmd += [a.out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE); print('ffmpeg pid', p.pid, flush=True)
    try:
        f0, f1 = ([int(x) for x in a.range.split(',')] if a.range else [0, int(DUR * FPS)])
        for f in range(f0, f1):
            p.stdin.write((frame(f / FPS, s, f) * 255).astype(np.uint8).tobytes())
            if f % 48 == 0: print(f, flush=True)
    finally:
        try:
            p.stdin.close()
        finally:
            code = p.wait()
            if code:
                raise SystemExit(f"ffmpeg exited with status {code}")
if __name__ == '__main__': main()
