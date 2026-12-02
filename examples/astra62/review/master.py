"""Decode the delivery file, make the two-second contact sheet, and check its A/V against the cue master."""
import hashlib
import json
import re
import subprocess as sp
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import signal

film=Path(__file__).resolve().parents[1]
master=film/'out/astra62.mp4'
timeline=json.loads((film/'timeline.json').read_text())
cues=json.loads((film/'review/sound-cues.json').read_text())
def output(cmd):
    return sp.check_output([str(x) for x in cmd])
probe=json.loads(output(['ffprobe','-v','error','-count_frames','-show_streams','-show_format','-of','json',master]))
v,a=probe['streams']
assert (v['width'],v['height'],v['r_frame_rate'],v['avg_frame_rate'],v['nb_read_frames'])==(1920,1080,'30/1','30/1','1350')
assert abs(float(a['duration'])-45)<.001 and abs(float(v['duration'])-45)<.001
assert float(v['start_time'])==float(a['start_time'])==0 and a['channels']==2

def mono(file):
    return np.frombuffer(output(['ffmpeg','-v','error','-i',file,'-vn','-ar','24000','-ac','1','-f','f32le','pipe:1']),np.float32)
ref=mono(film/'out/track.wav')
aac=mono(master)
sr=24000
for event in cues:
    center=round(event['picture_s']*sr)
    start=center-1800
    template=ref[start:start+5700]
    search=aac[start-1200:start+6900]
    corr=signal.correlate(search,template,mode='valid',method='fft')
    offset=int(np.argmax(corr))-1200
    event['mux_shift_ms']=round(1000*offset/sr,3)
    aligned=search[1200+offset:1200+offset+len(template)]
    event['correlation']=float(np.corrcoef(template,aligned)[0,1])
    assert abs(offset)<sr*.1 and event['correlation']>.95
loud=sp.run(['ffmpeg','-hide_banner','-nostats','-i',master,'-vn','-af','loudnorm=I=-16:TP=-1.5:LRA=10:print_format=json','-f','null','-'],capture_output=True,check=True)
levels=json.loads(re.findall(r'\{[^{}]+\}',loud.stderr.decode())[-1])
times=list(range(0,45,2))
w,h=400,225
tiles=output(['ffmpeg','-v','error','-i',master,'-an','-vf',f"select='not(mod(n,60))',scale={w}:{h}:flags=lanczos",'-fps_mode','passthrough','-pix_fmt','rgb24','-f','rawvideo','pipe:1'])
size=w*h*3
assert len(tiles)==len(times)*size
margin,gap,caption,top=28,13,29,92
rows,cols=6,4
sheet=Image.new('RGB',(2*margin+cols*w+(cols-1)*gap,top+rows*(h+caption+gap)-gap+margin),'#f4f1e8')
draw=ImageDraw.Draw(sheet)
large=ImageFont.load_default(size=33)
med=ImageFont.load_default(size=17)
small=ImageFont.load_default(size=15)
ink='#263e46'
draw.text((margin,18),'The Spirit Train',font=large,fill=ink)
draw.text((margin,60),'CONTACT SHEET',font=small,fill='#536b6d')
draw.text((sheet.width-margin,55),'1920 x 1080     /     30 fps     /     45.0 s',font=med,fill=ink,anchor='ra')
labels=['Reed','Ride','Ticket','Tunnel','Boy','Stamp','Departure','Lake','Window','Bell','Lick','Return','Dusk']
for i,t in enumerate(times):
    x=margin+(i%cols)*(w+gap);y=top+(i//cols)*(h+caption+gap)
    im=Image.frombytes('RGB',(w,h),tiles[i*size:(i+1)*size])
    sheet.paste(im,(x,y))
    shot=next(j for j,s in enumerate(timeline['shots']) if s['start']<=t<s['end'])
    draw.text((x+1,y+h+5),f'00:{t:02d}',font=small,fill=ink)
    draw.text((x+w-1,y+h+5),labels[shot],font=small,fill='#5a6e6c',anchor='ra')
sheet.save(film/'out/sheet.jpg',quality=94,subsampling=0)
# Luma of the pantograph's upper horizontal contact shoe, mapped through the tunnel camera.
f=400
frame=np.frombuffer(output(['ffmpeg','-v','error','-ss',str(f/30),'-i',master,'-frames:v','1','-pix_fmt','rgb24','-f','rawvideo','pipe:1']),np.uint8).reshape(1080,1920,3)
u=(f/30-10.4)/3.4
z=33.5-30.8*u+1.6
k=784/z
x=1170-2.62*k
y=464-1.43*k
s=k*.022
yy=round(y-35*s)
stripe=frame[yy:yy+1,round(x-20*s):round(x-3*s)]
pantograph_luma=float(np.median(stripe@np.array([.2126,.7152,.0722])))
result=dict(sha256=hashlib.sha256(master.read_bytes()).hexdigest(),bytes=master.stat().st_size,
    video={k:v[k] for k in ['codec_name','width','height','avg_frame_rate','nb_read_frames','duration','color_space']},
    audio={k:a[k] for k in ['codec_name','channels','sample_rate','duration']},
    integrated_lufs=float(levels['input_i']),true_peak_dbtp=float(levels['input_tp']),loudness_range_lu=float(levels['input_lra']),
    cues=len(cues),max_source_effect_onset_ms=max(e['delay_ms'] for e in cues),max_abs_mux_offset_ms=max(abs(e['mux_shift_ms']) for e in cues),
    min_cue_window_correlation=round(min(e['correlation'] for e in cues),6),
    pantograph_frame=f,pantograph_luma_8bit=round(pantograph_luma,2),sheet_frame_numbers=[30*t for t in times],sheet_size=sheet.size)
(film/'review/master.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
