# Shot M compose: the canvas render (paper, figures, text, empty windows) + lattice and clay videos in the two windows. Usage: compose.py shadow.mp4 out.mp4
import subprocess, sys, tempfile, os
from PIL import Image, ImageDraw
shadow, out = sys.argv[1], sys.argv[2]
# (video, window x y w h, source crop centre cx cy, source scale)
T = [('build/v4/M_lattice.mp4', 150, 150, 430, 420, 540, 696, 0.68), ('build/v4/M_clay.mp4', 600, 150, 330, 420, 540, 640, 0.38)]
d = tempfile.mkdtemp(); cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-i', shadow]; fc = []; last = '0:v'
for i, (v, x, y, w, h, cx, cy, s) in enumerate(T):
    lut = 'lutyuv=y=min(255\\,val*1.6),' if i == 0 else ''
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), 26, fill=255); m.save(f'{d}/m{i}.png')
    cmd += ['-i', v, '-loop', '1', '-i', f'{d}/m{i}.png']
    cw, ch = round(w / s), round(h / s)
    fc.append(f'[{1+2*i}:v]crop={cw}:{ch}:{round(cx-cw/2)}:{round(cy-ch/2)},scale={w}:{h}:flags=lanczos,{lut}format=rgba[v{i}];'
              f'[{2+2*i}:v]format=gray[k{i}];[v{i}][k{i}]alphamerge,fade=t=in:st=0:d=0.5:alpha=1,setpts=PTS+1.5/TB[t{i}];'
              f'[{last}][t{i}]overlay={x}:{y}:eof_action=pass[o{i}]')
    last = f'o{i}'
cmd += ['-filter_complex', ';'.join(fc), '-map', f'[{last}]', '-frames:v', '144', '-r', '24', '-c:v', 'libx264', '-crf', '12', '-pix_fmt', 'yuv420p', '-an', out]
subprocess.run(cmd, check=True); subprocess.run(['rm', '-rf', d])
