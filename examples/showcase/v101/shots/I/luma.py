import subprocess,sys,numpy as np
f=sys.argv[1]; w=int(sys.argv[2]) if len(sys.argv)>2 else 270
r=subprocess.run(['ffmpeg','-v','error','-i',f,'-vf',f'scale={w}:-2,format=gray','-f','rawvideo','-'],capture_output=True).stdout
a=np.frombuffer(r,np.uint8); h=len(a)//(w*((1350*w//1080)//2*2)) if False else None
import subprocess as s
hh=int(s.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=height','-of','csv=p=0',f]))
# derive scaled height
n=int(s.check_output(['ffprobe','-v','error','-count_frames','-select_streams','v','-show_entries','stream=nb_read_frames','-of','csv=p=0',f]).split(b',')[0])
fr=a.reshape(n,-1).astype(float)/255
m=fr.mean(1)
print('frames',n)
print('window means(0.5s):',' '.join(f'{x:.3f}' for x in [m[i:i+12].mean() for i in range(0,n,12)]))
d=np.abs(np.diff(fr,axis=0)).mean(1)
print('per-sec mean abs frame diff:',' '.join(f'{d[i:i+24].mean():.4f}' for i in range(0,n-1,24)))
print('min frame luma %.3f first %.3f last %.3f'%(m.min(),m[0],m[-1]))
