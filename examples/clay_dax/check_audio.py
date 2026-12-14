"""Regression check: the table hit leads the music. Usage: python3 check_audio.py clay_dax.mp4 [music_stem.wav]
Metric: RMS in dBFS over fixed windows of the decoded audio (mono, 48 kHz). Music window 0-5.5 s (dinner music only);
hit window 11.66-12.16 s. Pass: hit - music >= 10 dB, and the music stem is silent (peak < -80 dBFS) over the hit window."""
import sys, subprocess, wave, numpy as np
MUSIC, HIT, MIN_LEAD = (0.0, 5.5), (11.66, 12.16), 10.0
def decode(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vn', '-ac', '1', '-ar', '48000', '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32), 48000
def rms_db(x, sr, w): seg = x[int(w[0] * sr):int(w[1] * sr)]; return 20 * np.log10(np.sqrt(np.mean(seg ** 2)) + 1e-12)
def main():
    x, sr = decode(sys.argv[1]); lead = rms_db(x, sr, HIT) - rms_db(x, sr, MUSIC)
    print(f'decoded export: hit leads music by {lead:+.1f} dB RMS (min {MIN_LEAD})'); ok = lead >= MIN_LEAD
    if len(sys.argv) > 2:
        with wave.open(sys.argv[2]) as w: s = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768.0; r = w.getframerate()
        pk = np.abs(s[int(HIT[0] * r):int(HIT[1] * r)]).max(); print(f'music stem peak over hit window: {20*np.log10(pk+1e-12):.0f} dBFS'); ok &= pk < 1e-4
    print('PASS' if ok else 'FAIL'); sys.exit(0 if ok else 1)
if __name__ == '__main__': main()
