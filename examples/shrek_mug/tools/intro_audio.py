# intro sound + join with the montage track -> art/audio_full_raw.wav (reads art/audio_raw.wav made by audio.py)
import sys, wave, numpy as np
sys.path.insert(0, "tools")
src = open("tools/audio.py").read().split("segs = {")[0]
g = {}; exec(src, g)
OFF = 17.0; SR = g["SR"]; N = int((OFF + 1) * SR); g["N"] = N; g["out"] = np.zeros(N, np.float32); out = g["out"]
add, sweep, env, noise, burst, hp, lp, bp, thud, kick, hat, bloop, croak, growl, scream, chord, arp, T = [g[k] for k in "add sweep env noise burst hp lp bp thud kick hat bloop croak growl scream chord arp T".split()]
rs = np.random.RandomState(11)
CT = [0.0, 2.2, 3.5, 4.8, 6.1, 7.4, 9.0]
# renderer ladder (0-9): gentle chimes that rot into data chirps, crush and zaps
SB = [0.0, 1.5, 2.6, 3.7, 4.8, 5.9, 7.2, 8.1, 9.0]
add(0, ((np.sin(2*np.pi*55*T(9.0)) + .8*np.sin(2*np.pi*77.8*T(9.0))) * np.linspace(0, 1, int(9.0*SR)) ** 1.5).astype(np.float32), .3)
maj = [523, 659, 784, 988, 1175]
for k in range(8):
    c = SB[k]; det = k / 7.0
    if k < 4:
        for j in range(4 + k): add(c + .1 * j + .02 * j * det, sweep(maj[j % 5] * (1 - .12 * det * (j % 3)), maj[(j + 1) % 5] * (1 - .1 * det), .35, "sin", .01 + .03 * det, 5) * env(int(.35 * SR), .004, .18 - .08 * det), .3 - .03 * k)
    if k == 4: [add(c + .06 * j, burst(.04, 800, 6000) * rs.choice([-1, 1]), .5) for j in range(16)]
    if k == 5: add(c, arp([880, 1320, 660, 1760, 990, 1485, 740, 1980] * 2, .045, "sq"), .45); [add(c + .09 * j, hp(noise(.015), 3000) * env(int(.015 * SR), .001, .004) * 2, .4) for j in range(12)]
    if k == 6: x = np.sign(np.sin(2 * np.pi * 140 * T(.9))) * env(int(.9 * SR), .01, .5); add(c, np.round(x * 3) / 3, .35); add(c, hp(noise(.9), 5000) * .25, .5)
    if k == 7: [add(c + .1 * j, sweep(2500, 300, .08) * env(int(.08 * SR), .001, .03), .45) for j in range(8)]
    if k > 0: add(c, burst(.18, 300, 9000, 1) * np.sin(np.pi * T(.18) / .18), .5 + .04 * k); add(c, thud(), .25 + .08 * k)
add(8.45, sweep(100, 1400, .55, "saw") * np.linspace(0, 1, int(.55 * SR)) * .3, .5)
# the room: hum + typing + darker
tt = T(8.0); hum = (np.sin(2 * np.pi * 55 * tt) + .5 * np.sin(2 * np.pi * 110.4 * tt + 1)) * np.minimum(1, tt / 2.0) * (.3 + .3 * tt / 8)
add(9.0, hum.astype(np.float32), .5)
add(9.0, lp(noise(8.0), 300) * .3, .3)
k = 9.8
while k < 14.0: add(k, hp(noise(.02), 2500) * env(int(.02 * SR), .001, .006) * 2.2, .45); k += .06 + .09 * rs.rand()
for t0 in (10.2, 11.4, 12.6):
    add(t0, hp(noise(.9), 800) * np.sin(np.pi * T(.9) / .9) * .6, .6); add(t0, sweep(150, 900, .8) * np.sin(np.pi * T(.8) / .8) * .5, .5); add(t0, thud(), .5)
    [add(t0 + .07 * j, burst(.03, 1500, 7000), .3) for j in range(8)]
# tension: riser + speeding heartbeat
add(13.3, sweep(70, 1400, 1.6, "saw") * np.linspace(0, 1, int(1.6 * SR)) ** 2 * .4, .6)
h = 13.3; dt = .55
while h < 14.9: add(h, thud(), .6); add(h + .17, thud(), .4); h += dt; dt *= .86
c = 14.0
while c < 14.9: add(c, hp(noise(.03), 2500) * env(int(.03 * SR), .001, .01) * 3, .7); c += .24 - .15 * (c - 14.0) / .9
# burst
b0 = 14.9
add(b0, thud(), 1.6); add(b0, burst(.6, 200, 12000, 1), 1.0)
for j in range(40): add(b0 + .015 * j + .3 * rs.rand() * j / 40, hp(noise(.05), 3000 + 40 * j) * env(int(.05 * SR), .001, .02), .5)
add(b0 + .05, growl(1.2, 70, 45, (500, 900)), 1.1); add(b0 + .35, scream(.9, 320, 1300), .7)
add(b0 + .2, lp(noise(1.0), 700) * env(int(1.0 * SR), .01, .4), .8)
for j in range(14): add(b0 + .4 + .11 * j, bloop(rs.choice([220, 320, 480, 700])), .5)
add(b0 + 1.0, growl(.9, 90, 60, (700, 1300)), .8)
add(16.3, sweep(100, 3000, .6, "saw") * np.linspace(0, 1, int(.6 * SR)) * .3, .5)
x = np.tanh(out * .9); out = x[:int(OFF * SR)]
pk = np.abs(out).max(); out = out / pk * .9
w = wave.open("art/audio_intro_raw.wav", "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((np.clip(out, -1, 1) * 32767).astype(np.int16).tobytes()); w.close(); print("ok", len(out) / SR)
