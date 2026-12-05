"""Concat out/seg/*.mp4 in timeline order, mux out/mix.wav at -16 LUFS (two-pass loudnorm, linear), write out/clean_sweep.mp4."""
import json, subprocess, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent; OUT = ROOT / 'out'
tl = json.loads((ROOT / 'timeline.json').read_text())
(OUT / 'concat.txt').write_text(''.join(f"file '{ROOT / s['seg']}'\n" for s in tl['shots']))
run = lambda *a: subprocess.run(a, check=True, capture_output=True, text=True)
run('ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(OUT / 'concat.txt'), '-c', 'copy', str(OUT / 'video.mp4'))
err = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(OUT / 'mix.wav'), '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json',
                      '-f', 'null', '-'], capture_output=True, text=True).stderr
m = json.loads(err[err.rindex('{'):err.rindex('}') + 1])
ln = (f"loudnorm=I=-16:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
      f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
run('ffmpeg', '-v', 'error', '-y', '-i', str(OUT / 'video.mp4'), '-i', str(OUT / 'mix.wav'), '-map', '0:v', '-map', '1:a',
    '-c:v', 'libx264', '-crf', '21', '-maxrate', '5M', '-bufsize', '10M', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-af', ln + ',alimiter=limit=0.708:level=false,aresample=48000', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart',
    str(OUT / 'clean_sweep.mp4'))
(OUT / 'concat.txt').unlink(); (OUT / 'video.mp4').unlink()
print('out/clean_sweep.mp4', m['input_i'], '->', -16)
