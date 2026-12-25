from pathlib import Path
import subprocess as sp,json,hashlib
base=Path('research/shadows')
for width in [720,1080]:
 for ext,codecs in [('mp4',['h264','aac']),('webm',['vp9','opus'])]:
    f=base/f'shadows-{width}.{ext}'
    x=json.loads(sp.check_output(['ffprobe','-v','error','-show_format','-show_streams','-of','json',f]))
    v,a=x['streams']
    assert [v['codec_name'],a['codec_name']]==codecs
    assert (v['width'],v['height'],v['pix_fmt'],v['avg_frame_rate'])==(width,width*5//4,'yuv420p','30/1')
    assert abs(float(x['format']['duration'])-81)<.05 and f.stat().st_size<25000000
    blob=f.read_bytes()
    if ext=='mp4':assert 0<blob.index(b'moov')<blob.index(b'mdat')
    log=sp.check_output(['ffmpeg','-nostdin','-v','error','-xerror','-threads','4','-i',f,'-map','0:v','-map','0:a','-progress','pipe:1','-f','null','-']).decode().splitlines()
    num=[l for l in log if l.startswith('frame=')][-1]
    assert int(num.split('=')[1])==2430
    print(hashlib.sha256(blob).hexdigest(),f,f.stat().st_size,x['format']['duration'],*codecs,v['width'],v['height'],num,flush=True)
for f in [base/'poster.jpg',base/'shadows.vtt']:
 print(hashlib.sha256(f.read_bytes()).hexdigest(),f,f.stat().st_size)
