"""Stereo mallet score, rubber bass and a descending kick. No samples."""
import json
import sys
import wave
import numpy as np

rate = 48000
schedule = json.load(open(sys.argv[1]))
beat = 60 / schedule['bpm']
mix = np.zeros((int(rate * schedule['dur']), 2))
rng = np.random.default_rng(515)
tau = 2*np.pi

def time(sec):
    return np.arange(round(sec*rate))/rate

def put(start, signal, gain, pan=0):
    i = round(start*rate)
    out = mix[i:i+len(signal)]
    s = gain * signal[:len(out)]
    out += s[:, None] * np.sqrt([1-pan, 1+pan])

def boom(start, gain):
    t = time(.78)
    phase = tau*(45*t + 8*(1-np.exp(-19*t)))
    s = (np.sin(phase)+.29*np.sin(phase*2))*np.exp(-6*t)
    put(start, s + .18*rng.normal(size=t.size)*np.exp(-90*t), gain)

def mallet(start, note, gain, pan, decay=.18):
    t = time(6*decay)
    a = tau*440*2**((note-69)/12)*t
    s = (np.sin(a) + .4*np.sin(2.01*a)*np.exp(-11*t) + .23*np.sin(4.09*a)*np.exp(-27*t))
    s *= np.minimum(1,t*260)*np.exp(-t/decay)
    put(start, s, gain, pan)
    put(start+.1875, s, gain*.19, -pan)

for i, sh in enumerate(schedule['shots']):
    start = sh['s']
    root = [50,45,47,43,50,43,47,45,43,45,47,45,50][i]
    third = 3 if root==47 else 4
    boom(start,.85)
    for k in range(7):
        a = start+k*beat
        if k in (2,4,6):
            boom(a,.45 if k==4 else .29)
        mallet(a,root-12+(7 if k in (3,5) else 0),.21,0,.13)
        t = time(.09)
        hiss = np.diff(rng.normal(size=len(t)+1))*np.exp(-t*63)
        put(a+.25,hiss,.052,(-1)**k*.43)
        if k in (1,5):
            put(a,rng.normal(size=len(t))*np.exp(-t*39),.082)
    for j,k in enumerate([0,2,3,5,6,8,9,11,12]):
        offset = [0,7,12,14,12,third,7,12,19][j if i%2==0 else 8-j]
        mallet(start+k*beat/2,root+12+offset,.135,.62*np.sin(j*1.6))
    # Resolve into five beats of unhurried ringing wood, leaving the text alone.
    turn = start+schedule['turn']
    boom(turn,.265)
    for k,n in enumerate([0,7,12+third,19]):
        mallet(turn+.055*k,root+n,.117,.23*k-.35,.51)
    mallet(turn+1.25,root+14,.083,.32,.32)
    mallet(turn+1.75,root+12,.084,-.32,.42)
for k,n in enumerate([50,57,62,66,74]):
    mallet(schedule['end']+k*.18,n,.16,.17*k-.34,.66)
mix[-rate:] *= np.linspace(1,0,rate)[:,None]
with wave.open(sys.argv[2],'wb') as out:
    out.setparams((2,2,rate,0,'NONE','NONE'))
    out.writeframes((mix/np.max(np.abs(mix))*30000).astype('<i2').tobytes())
