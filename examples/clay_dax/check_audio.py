"""Regression check: the table hit leads the music. Usage: python3 check_audio.py clay_dax.mp4 [music_stem.wav]
Metric: RMS in dBFS over fixed windows of the decoded audio (mono, 48 kHz). Both complete 0-5.5 s reference windows
must exceed -80 dBFS RMS when a mono 16-bit PCM WAV stem is supplied. Export music is always checked.
Hit window 11.66-12.16 s. Pass: hit - music >= 10 dB, integrated loudness is -16 +-2 LUFS, and the music stem is silent (peak < -80 dBFS) over the hit window."""
import json
from fractions import Fraction
import sys, subprocess, wave, numpy as np
MUSIC, HIT, MIN_LEAD = (0.0, 5.5), (11.66, 12.16), 10.0

def check_timing(path):
    probe = subprocess.run([
        'ffprobe', '-v', 'error', '-show_entries',
        'stream=codec_type,start_time,duration,avg_frame_rate', '-of', 'json', path
    ], capture_output=True, check=True)
    streams = json.loads(probe.stdout)['streams']
    try:
        audio = next(s for s in streams if s['codec_type'] == 'audio')
        video = next(s for s in streams if s['codec_type'] == 'video')
        offset = Fraction(audio['start_time']) - Fraction(video['start_time'])
        frame = 1 / Fraction(video['avg_frame_rate'])
        duration = Fraction(audio['duration'])
        expected = max(Fraction(video['duration']), Fraction(str(HIT[1])))
    except (StopIteration, KeyError, ValueError, ZeroDivisionError):
        sys.exit('FAIL: missing or invalid audio/video timing')
    # ffprobe rounds timestamps to microseconds.
    if abs(offset) > frame + Fraction(1, 1000000):
        sys.exit(f'FAIL: audio offset {float(offset):+.6f} s exceeds one video frame')
    # AAC decoding can pad the last packet beyond its presentation duration.
    if duration < expected:
        sys.exit(f'FAIL: audio duration {float(duration):.6f} s requires {float(expected):.6f} s')

def decode(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-map', '0:a:0', '-ac', '1', '-ar', '48000', '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32), 48000

def window(x, sr, bounds, label):
    start, end = (round(t * sr) for t in bounds)
    if len(x) < end or end <= start:
        sys.exit(f'FAIL: incomplete {label} window ({bounds[0]}-{bounds[1]} s)')
    return x[start:end]

def rms_db(seg):
    return 20 * np.log10(np.sqrt(np.mean(seg ** 2)) + 1e-12)

def reference_db(x, sr, label):
    db = rms_db(window(x, sr, MUSIC, label))
    if not np.isfinite(db) or db <= -80:
        sys.exit(f'FAIL: {label} reference music must exceed -80 dBFS RMS')
    return db

def integrated_lufs(path, filters="ebur128"):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', path, '-map', '0:a:0', '-af', filters,
                        '-f', 'null', '-'], capture_output=True, text=True, check=True).stderr
    return float(r.split('Integrated loudness:')[-1].split('I:')[1].split('LUFS')[0])

def main():
    check_timing(sys.argv[1])
    x, sr = decode(sys.argv[1])
    music = reference_db(x, sr, 'export')
    lead = rms_db(window(x, sr, HIT, 'export hit')) - music
    print(f'decoded export: hit leads music by {lead:+.1f} dB RMS (min {MIN_LEAD})')
    ok = lead >= MIN_LEAD
    lufs = integrated_lufs(sys.argv[1])
    print(f'decoded export: integrated {lufs:.1f} LUFS (target -16 +-2)')
    ok &= abs(lufs + 16) <= 2
    if len(sys.argv) > 2:
        try:
            with wave.open(sys.argv[2]) as w:
                if (w.getnchannels(), w.getsampwidth(), w.getcomptype()) != (1, 2, 'NONE'):
                    sys.exit('FAIL: music stem must be mono 16-bit PCM WAV')
                r = w.getframerate()
                s = np.frombuffer(w.readframes(w.getnframes()), '<i2') / 32768.0
        except (wave.Error, EOFError, ValueError) as exc:
            sys.exit(f'FAIL: expected mono 16-bit PCM WAV stem ({exc})')
        reference_db(s, r, 'stem')
        pk = np.abs(window(s, r, HIT, 'stem hit')).max()
        print(f'music stem peak over hit window: {20*np.log10(pk+1e-12):.0f} dBFS')
        ok &= pk < 1e-4
    print('PASS' if ok else 'FAIL')
    sys.exit(0 if ok else 1)

if __name__ == '__main__': main()
