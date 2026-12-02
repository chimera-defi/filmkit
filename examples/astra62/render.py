"""Render independently decodable, frame-exact shot chunks with FilmKit, then concatenate the verified cut."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import argparse, hashlib, json, os, subprocess

project=Path(__file__).resolve().parent
kit=Path(os.environ['FILMKIT_HOME'])
timeline=json.loads((project/'timeline.json').read_text())
manifest=json.loads((project/'manifest.json').read_text())
stage=project/'.fk_cache'/'shots'
stage.mkdir(parents=True,exist_ok=True)
digest=hashlib.sha256()
for file in ['timeline.json','manifest.json',*manifest['libs']]:
    digest.update((project/file).read_bytes())
shared=digest.digest()
cores=sorted(os.sched_getaffinity(0))
groups=[cores[::2],cores[1::2]] if len(cores)>=4 else [cores]
def count(path):
    if not path.exists():return 0
    p=subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=nb_frames','-of','csv=p=0',path],capture_output=True,text=True)
    return int(p.stdout.strip().split(',')[0]) if p.returncode==0 else 0
def render_group(args):
    idx,shots=args
    for shot in shots:
        name=shot['id']
        first,last=[round(shot[k]*timeline['fps']) for k in ('start','end')]
        expected=last-first
        movie=stage/(name+'.mp4')
        stamp=stage/(name+'.sha256')
        fingerprint=hashlib.sha256(shared+(project/shot['draw']).read_bytes()).hexdigest()
        if stamp.exists() and stamp.read_text()==fingerprint and count(movie)==expected:continue
        tmp=stage/(name+'.next.mp4')
        subprocess.run(['taskset','-c',','.join(str(v) for v in groups[idx]),'node',kit/'filmkit/canvas/render.js',
            '--project',project,'--out',tmp,'--from',str(first),'--to',str(last-1),'--q','.965'],check=True)
        if count(tmp)!=expected:raise RuntimeError('Frame count failed for '+name)
        tmp.replace(movie)
        stamp.write_text(fingerprint)
        print(f'{name}   {expected} frames',flush=True)
parser=argparse.ArgumentParser()
parser.add_argument('--shot',choices=[s['id'] for s in timeline['shots']])
selection=parser.parse_args().shot
if selection:
    render_group((len(groups)-1,[s for s in timeline['shots'] if s['id']==selection]))
    raise SystemExit(0)

subprocess.run(['node',kit/'filmkit/canvas/render.js','--project',project,'--prep'],check=True)
shots=timeline['shots']
with ThreadPoolExecutor(max_workers=len(groups)) as pool:
    list(pool.map(render_group,[(i,shots[i::len(groups)]) for i in range(len(groups))]))
listing=stage/'cut.txt'
listing.write_text(''.join(f"file '{s['id']}.mp4'\n" for s in shots))
out=project/'out/film.mp4'
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',listing,'-c','copy',out],check=True)
if count(out)!=round(timeline['duration']*timeline['fps']):raise RuntimeError('Master frame count')
print('Verified 1350 frames',flush=True)
