"""Original 6/8 chamber miniature and synchronous foley, generated in-place from the cut's cue table."""
import json
from pathlib import Path
import math
import numpy as np
from scipy import signal
from scipy.io import wavfile

FILM = Path(__file__).resolve().parents[1]
CUT = json.loads((FILM / "timeline.json").read_text())
SR = 48000
N = round(CUT["duration"] * SR)
rng = np.random.default_rng(7261)
music = np.zeros((N, 2), dtype=np.float64)
effects = np.zeros_like(music)
events = []
TAU = np.pi * 2


def lin(t, points):
    return np.interp(t, [p[0] for p in points], [p[1] for p in points])


def band(x, lo, hi):
    return signal.sosfilt(signal.butter(2, [lo, hi], btype="bandpass", fs=SR, output="sos"), x)


def track(t):
    return np.arange(max(1, round(t * SR))) / SR


def put(stem, when, wave, pan, gain):
    n = round(when * SR)
    w = wave[:max(0, min(len(wave), N-n))] * gain
    if n < 0 or len(w) == 0:
        return
    a = (pan + 1) * np.pi/4
    stem[n:n+len(w), 0] += w*np.cos(a)
    stem[n:n+len(w), 1] += w*np.sin(a)


def instrument(midi, dur, kind):
    f = 440 * 2**((midi-69)/12)
    if kind in ["harp", "bass", "felt"]:
        t = track(dur + .85)
        tau = {"harp": .63, "bass": .78, "felt": .94}[kind]
        breath = 1+.00030*np.exp(-10*t)
        amplitudes = [1,.44,.28,.14,.12,.064,.03] if kind != "felt" else [1,.29,.13,.075,.04,.018]
        v = sum(a * np.sin(TAU*f*(i+1)*(1+i*.00017)*t*breath + .12*i)
                * np.exp(-t*(1+.33*i)/tau) for i,a in enumerate(amplitudes))
        attack = .003 if kind != "felt" else .013
        v *= (1-np.exp(-t/attack))*np.exp(-np.maximum(0,t-dur)*3.2)
        return v + .035*band(rng.standard_normal(len(t)), 890, 3300)*np.exp(-t*48)
    if kind == "flute":
        t=track(dur+.14)
        # Pitch arc, breath onset and late vibrato follow the same phrase.
        cycles=f*t-.0043*f*(1-np.exp(-19*t))/19+.0018*f/(5.1*TAU)*(1-np.cos(TAU*5.1*t))*np.minimum(t*4,1)
        p=TAU*cycles
        body=np.sin(p)+.21*np.sin(2*p+.2)+.087*np.sin(3*p)+.04*np.sin(4*p)
        env=lin(t,[(0,0),(.026,.29),(.076,.91),(max(.09,dur*.61),1),(dur,.68),(dur+.14,0)])
        noise=band(rng.standard_normal(len(t)),780,4300)
        return (body + (.17+.3*np.exp(-t*19))*noise)*env
    # Soft bowed low strings, with independent detuning, low-passed upper partials and a long release.
    t=track(dur+.27); env=(1-np.exp(-9*t))*np.exp(-np.maximum(0,t-dur)*12)
    v=np.zeros(len(t))
    for det,phase in [(-.0022,.7),(.0018,1.3)]:
        p=TAU*f*(1+det)*t+.023*np.sin(TAU*4.8*t+phase)
        for j in range(1,7):
            v+=.48*np.sin(j*p+phase)/(j**1.53)
    return v*env


def note(when, midi, dur, kind, gain, pan):
    put(music,when,instrument(midi,dur,kind),pan,gain)


# Arpeggios change inversion under a recurring five-note flute phrase. Bars 7–13 thin down for the stamp.
chords = [
 [50,57,62,66,69], [47,54,59,62,66], [43,55,59,62,69], [45,57,61,64,69],
 [50,54,57,64,66], [47,54,59,62,66], [52,55,59,62,66], [45,55,61,64,69],
 [43,55,59,62,66], [50,57,62,66,69], [47,54,59,62,66], [52,55,59,62,67],
 [45,55,61,64,69], [50,57,62,66,69], [43,55,59,62,67], [45,57,61,64,69],
 [50,57,62,66,69], [47,54,59,62,66], [43,55,59,62,69], [45,55,61,64,69],
 [50,57,62,66,69], [47,54,59,62,66], [43,55,59,62,66], [52,55,59,62,67],
 [47,54,59,62,66], [43,55,59,62,66], [45,55,61,64,69], [50,57,62,66,69]
]
bar=1.6
phrase = [
 [(0,74,1.35),(1.6,73,.57),(2.3,69,1.25),(4.5,66,.85)],[(.1,69,1.6),(2,71,.75),(3,74,2.1)],
 [(0,78,1.26),(1.5,76,.6),(2.3,74,1.43),(4.5,71,1.01)],[(0,73,2.7),(3.45,69,1.6)],
 [(0,74,1.28),(1.6,73,.58),(2.4,69,1.2),(4.4,78,1.0)],[(0,78,1.2),(1.5,76,.82),(3,74,2.1)],
 [(.15,71,1.7),(2.4,69,.65),(3.5,67,1.5)],[(0,69,3.8)]
]
for i,ch in enumerate(chords):
    start=i*bar+.06
    quiet=8<=i<=13 or i>=23
    if start>=44:
        break
    note(start,ch[0]-12,1.23,"bass",.17 if quiet else .22,-.13)
    for k,j in enumerate([1,2,3,1,4,2]):
        if quiet and k in [1,4]:
            continue
        if start+k*bar/6>44.1:continue
        note(start+k*bar/6+rng.uniform(-.009,.009),ch[j],.41,"harp",(.12 if quiet else .15)*[1,.76,.88,.92,.79,.78][k],-.35)
    if i%2==0 and i>1:
        note(start+.04,ch[1]-12,2.63,"strings",.071 if quiet else .09,.26)
    for offset,pitch,hold in phrase[i%8]:
        tm=start+offset*bar/6
        if i in (0,7,10,11,12,22,27) or tm>43.9:continue
        kind="felt" if quiet else "flute"
        note(tm,pitch,hold*bar/6,kind,.132 if quiet else .170,.19 if kind=="flute" else .28)
    if i in [0,7,11,12,22,27]:
        for off,j in [(0.8,3),(2.7,4)]:
            if start+off*bar/6<44.1:
                note(start+off*bar/6,ch[j]+12,.62,"felt",.109,.26)
note(43.83,74,.76,"felt",.117,.23)
note(43.88,50,.79,"strings",.085,.12)

def room(stem,taps):
    dry=stem.copy()
    for delay,vol,swap in taps:
        n=round(delay*SR)
        stem[n:]+=dry[:-n,::-1 if swap else 1]*vol

room(music,[(.039,.14,1),(.077,.092,0),(.111,.065,1),(.154,.041,1),(.239,.033,0),(.341,.022,1)])


def friction(dur,lo,hi,attack=.01,decay=3):
    t=track(dur)
    return band(rng.normal(size=len(t)),lo,hi)*lin(t,[(0,0),(attack,1),(dur,0)])*np.exp(-decay*t)


def chime(dur,f,ratios,amps,times):
    t=track(dur)
    return (1-np.exp(-t*670))*sum(a*np.sin(TAU*f*r*t+.12*j)*np.exp(-t/times[j])
                                 for j,(r,a) in enumerate(zip(ratios,amps)))


def foley(name,wave,vol,pan):
    start=CUT["cues"][name]
    put(effects,start,wave,pan,vol)
    # First crossing relative to this event's isolated peak, before summation with ambience and music.
    k=int(np.flatnonzero(np.abs(wave)>=np.max(np.abs(wave))*.01)[0])
    events.append(dict(cue=name,picture_frame=round(start*30),picture_s=start,
                       stem_onset_s=round(start+k/SR,6),delay_ms=round(k/SR*1000,3)))


t=track(1.47)
p=TAU*(660*t+11*t*t+2.6*np.sin(t*7))
foley("rail_whistle",(np.sin(p)+.41*np.sin(1.195*p)+.13*np.sin(2*p))*lin(t,[(0,0),(.074,.86),(.48,1),(.97,.61),(1.47,0)]),.137,-.37)
def rustle(dur,rate,seed=0):
    t=track(dur)
    return band(rng.normal(size=len(t)),890,6800)*(.15+.85*np.maximum(0,np.cos(t*rate*TAU))**5)*np.exp(-t*2.9)*(1-np.exp(-510*t))
foley("fold",rustle(.69,8.0),.32,-.22)
t=track(3.43)
train=band(rng.normal(size=len(t)),54,750)
p=TAU*(37*t+2.4*t*t)
joint=(.5+.5*np.cos(TAU*(4.8*t+.49*t*t)))**12
train=(.19*np.sin(p)+.12*np.sin(p*1.52)+(.37+joint)*train+joint*.18*np.sin(TAU*101*t))
foley("tunnel_run",train*lin(t,[(0,0),(.032,.21),(1.4,.51),(2.95,1),(3.28,1),(3.43,0)]),.53,-.08)
foley("white_land",rustle(.30,11),.19,.08)
t=track(.37)
foley("stamp_hit",.64*np.sin(TAU*(106*t+1.6*(1-np.exp(-47*t))))*np.exp(-t*38)+.33*np.sin(TAU*583*t)*np.exp(-t*59)+.47*friction(.37,170,2900,.002,53),.53,-.07)
foley("blue_lift",rustle(.51,7.3),.25,.35)
def doves(name):
    t=track(1.17); wave=rustle(1.17,7.8)*.89
    for o in [.036,.39]:
        v=np.maximum(t-o,0)
        wave+=np.sin(TAU*(610*v+44*np.sin(v*5.2)))*np.where(t>o,np.exp(-v*5)*np.minimum(v*39,1),0)*.35
    foley(name,wave,.23,-.27)
doves("doves_lake");doves("doves_dusk")
for name,pan,amp in [('splash_a',-.24,.34),('splash_b',.27,.33),('splash_c',-.48,.41),('splash_d',-.03,.45),('splash_e',.43,.45)]:
    t=track(.60);w=friction(.60,560,7800,.004,9.3)+.49*np.sin(TAU*(208*t+535*t*t))*np.exp(-24*t)
    for offset in [.055,.11,.21,.33]:
        u=np.maximum(0,t-offset)
        w+=.27*np.sin(TAU*(770*u+2620*u*u))*np.exp(-u*51)*(1-np.exp(-u*315))
    foley(name,w,amp,pan)
foley("bell",chime(1.92,1194,[1,1.008,2.63,3.90],[.57,.39,.27,.11],[.65,.51,.27,.18]),.42,.39)
t=track(.42)
wolf=(np.sin(TAU*(520*t-396*t*t))+.22*np.sin(TAU*(1020*t-794*t*t)))*np.exp(-9*t)*(1-np.exp(-56*t))
foley("scarf_catch",.8*wolf+.7*friction(.42,340,2200,.01,16),.23,-.45)
foley("lick",friction(.25,280,2600,.009,14)+.13*chime(.25,406,[1,1.58],[1,.45],[.039,.028]),.29,-.06)
foley("wing_land",rustle(.38,8.2)+.12*chime(.38,638,[1,2.01],[1,.3],[.08,.04]),.25,.11)
foley("far_bell",chime(1.05,714,[1,1.006,2.44,3.63],[.62,.35,.17,.07],[.75,.71,.30,.15]),.24,-.41)
room(effects,[(.048,.09,1),(.082,.045,0),(.151,.035,1),(.226,.022,0)])
# A quiet, slowly varying shore breeze persists across the exterior cuts.
noise=band(rng.standard_normal(N),60,660)
t=np.arange(N)/SR
roomtone=.040*noise*(.83+.17*np.sin(.69*t))
effects[:,0]+=roomtone;effects[:,1]+=np.roll(roomtone,39)*.84
duck=np.ones(N)
for cue in ["stamp_hit","bell","wing_land","far_bell","lick"]:
    dt=t-CUT["cues"][cue]
    duck-=.31*np.exp(-((dt-.055)/.23)**2)
mix=music*duck[:,None]+effects
mix*=lin(t,[(0,0),(.055,1),(44.59,1),(44.988,.002),(45,0)])[:,None]
raw=.9*mix/np.max(np.abs(mix))
wavfile.write(FILM/'out'/'premix.wav',SR,(raw*32767).astype(np.int16))
(FILM/'review'/'sound-cues.json').write_text(json.dumps(sorted(events,key=lambda e:e['picture_s']),indent=2)+'\n')
