#!/usr/bin/env python3
"""stitch_feature.py: stitch FilmKit chapter MP4s into one feature with clean fade-to-dark bridges and -16 LUFS audio.

Usage:
  python3 stitch_feature.py \\
    --clips ch1.mp4:4 ch2.mp4:4 ch3.mp4:0 \\
    --out feature.mp4 [--res 720x900|1080x1350] [--endcard-from last] [--bridge 0.35]
"""
import argparse
import json
import os
import re
import subprocess
import sys
import tempfile


def run(cmd, capture=False):
    res = subprocess.run(cmd, stdout=subprocess.PIPE if capture else None,
                         stderr=subprocess.PIPE if capture else None, text=True)
    if res.returncode != 0:
        msg = (res.stderr or res.stdout or "").strip()
        raise RuntimeError(f"command failed ({res.returncode}): {' '.join(cmd)}\n{msg}")
    return res


def probe_duration(path):
    res = run([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", path,
    ], capture=True)
    return float(res.stdout.strip())


def parse_clip_spec(spec):
    """Parse 'path.mp4:trim_tail_s' or 'path.mp4' into (path, trim_tail_s)."""
    if ":" in spec:
        head, tail = spec.rsplit(":", 1)
        try:
            trim = float(tail)
            if os.path.exists(head):
                return head, max(0.0, trim)
        except ValueError:
            pass
    return spec, 0.0


def measure_loudnorm(path):
    res = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-i", path,
         "-af", "loudnorm=I=-16:TP=-1.5:LRA=7:print_format=json", "-f", "null", "-"],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
    )
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", res.stderr, re.S)
    if not m:
        raise RuntimeError(f"failed to parse loudnorm JSON from ffmpeg:\n{res.stderr[-600:]}")
    return json.loads(m.group(0))


def main():
    ap = argparse.ArgumentParser(description="Stitch chapter MP4s with fade-to-dark bridges and -16 LUFS loudnorm.")
    ap.add_argument("--clips", nargs="+", required=True, help="Clip specs: path.mp4[:trim_tail_s]")
    ap.add_argument("--out", required=True, help="Output MP4 path")
    ap.add_argument("--res", default="720x900", help="Target WxH (e.g. 720x900 or 1080x1350)")
    ap.add_argument("--endcard-from", choices=["last", "none"], default="last",
                    help="Preserve the final clip's endcard (default: last)")
    ap.add_argument("--bridge", type=float, default=0.35, help="Fade-to-dark half-bridge duration in seconds (default: 0.35)")
    args = ap.parse_args()

    try:
        W, H = (int(x) for x in args.res.lower().split("x"))
    except ValueError:
        sys.exit(f"Invalid --res {args.res!r}; expected WxH like 720x900")

    specs = [parse_clip_spec(s) for s in args.clips]
    for path, _ in specs:
        if not os.path.isfile(path):
            sys.exit(f"Missing clip: {path}")

    if args.endcard_from == "last" and specs:
        last_path, last_trim = specs[-1]
        if last_trim > 0:
            print(f"[stitch] --endcard-from last: overriding final clip trim {last_trim}s -> 0.0s", file=sys.stderr)
            specs[-1] = (last_path, 0.0)

    items = []
    for i, (path, trim_tail) in enumerate(specs):
        dur = probe_duration(path)
        keep = max(0.5, dur - trim_tail)
        items.append((path, dur, trim_tail, keep))
        print(f"[stitch] clip {i + 1}/{len(specs)}: {os.path.basename(path)} ({dur:.2f}s - {trim_tail:.2f}s -> {keep:.2f}s)")

    out_dir = os.path.dirname(os.path.abspath(args.out))
    os.makedirs(out_dir, exist_ok=True)
    bridge = max(0.05, args.bridge)

    with tempfile.TemporaryDirectory(prefix="filmkit_stitch_") as tmp:
        raw_mp4 = os.path.join(tmp, "stitched_raw.mp4")
        cmd = ["ffmpeg", "-y", "-loglevel", "error"]
        for path, _, _, _ in items:
            cmd += ["-i", path]

        fc = []
        v_labels, a_labels = [], []
        n = len(items)
        for i, (_, _, _, keep) in enumerate(items):
            vf = [
                f"trim=0:{keep:.4f}",
                "setpts=PTS-STARTPTS",
                f"scale={W}:{H}:force_original_aspect_ratio=decrease",
                f"pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:color=#1a1b1f",
                "setsar=1",
                "fps=30",
                "format=yuv420p",
            ]
            af = [
                f"atrim=0:{keep:.4f}",
                "asetpts=PTS-STARTPTS",
                "aresample=48000",
                "aformat=sample_rates=48000:channel_layouts=stereo",
            ]
            if i > 0:
                vf.append(f"fade=t=in:st=0:d={bridge:.3f}:color=#1a1b1f")
                af.append(f"afade=t=in:st=0:d={bridge:.3f}")
            if i < n - 1:
                st = max(0.0, keep - bridge)
                vf.append(f"fade=t=out:st={st:.4f}:d={bridge:.3f}:color=#1a1b1f")
                af.append(f"afade=t=out:st={st:.4f}:d={bridge:.3f}")
            fc.append(f"[{i}:v]{','.join(vf)}[v{i}]")
            fc.append(f"[{i}:a]{','.join(af)}[a{i}]")
            v_labels.append(f"[v{i}]")
            a_labels.append(f"[a{i}]")

        interleaved = "".join(v_labels[i] + a_labels[i] for i in range(n))
        fc.append(f"{interleaved}concat=n={n}:v=1:a=1[vout][aout]")

        cmd += [
            "-filter_complex", ";".join(fc),
            "-map", "[vout]", "-map", "[aout]",
            "-c:v", "libx264", "-crf", "19", "-preset", "medium", "-pix_fmt", "yuv420p",
            "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2",
            raw_mp4,
        ]
        run(cmd)

        # Two-pass -16 LUFS loudnorm on concatenated audio while stream-copying video
        m = measure_loudnorm(raw_mp4)
        ln_af = (
            f"loudnorm=I=-16:TP=-1.5:LRA=7"
            f":measured_I={m['input_i']}:measured_TP={m['input_tp']}"
            f":measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}"
            f":offset={m['target_offset']}:linear=true,aresample=48000"
        )
        run([
            "ffmpeg", "-y", "-loglevel", "error", "-i", raw_mp4,
            "-c:v", "copy", "-af", ln_af, "-c:a", "aac", "-b:a", "192k",
            "-movflags", "+faststart", args.out,
        ])

    final_m = measure_loudnorm(args.out)
    probe = run([
        "ffprobe", "-v", "error",
        "-show_entries", "stream=codec_name,codec_type,width,height,r_frame_rate,duration",
        "-of", "compact", args.out,
    ], capture=True).stdout.strip()
    print(f"[stitch] wrote {args.out} (I={final_m['input_i']} LUFS, TP={final_m['input_tp']} dBTP)")
    print(probe)


if __name__ == "__main__":
    main()
