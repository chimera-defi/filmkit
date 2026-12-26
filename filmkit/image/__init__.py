"""Optional image-to-film layers alongside generation, painting and finishing."""
import argparse
import subprocess
import zipfile


def main(args):
    if not args or args[0] not in ('fetch', 'dots', 'sculpt-stills', '-h', '--help'):
        from ..image_cli import main as legacy
        return legacy(args)
    ap = argparse.ArgumentParser(prog='filmkit image', description=__doc__)
    sp = ap.add_subparsers(dest='cmd', required=True)
    fetch = sp.add_parser('fetch', help='fetch an optional pinned source into its cache')
    fetch.add_argument('source', choices=['ascii-art', 'sculpt'])
    dots = sp.add_parser('dots', help='photo to a dot map (offline after fetch)')
    dots.add_argument('photo'); dots.add_argument('out'); dots.add_argument('--rows', type=int, default=48)
    sculpt = sp.add_parser('sculpt-stills', help='baked case to clay PNGs and a turntable (offline after fetch)')
    sculpt.add_argument('case_dir'); sculpt.add_argument('out_dir'); sculpt.add_argument('--every', type=int, default=1)
    # Keep existing routes discoverable without loading their optional dependencies.
    for name in ('gen', 'edit', 'key', 'finish', 'paint-scene', 'crop-review', 'repaint'):
        sp.add_parser(name, help='existing image tool; run this command with -h')
    o = ap.parse_args(args)
    try:
        from . import ascii_art, sculpt as sculpt_module
        if o.cmd == 'fetch':
            (ascii_art if o.source == 'ascii-art' else sculpt_module).SOURCE.fetch()
        elif o.cmd == 'dots':
            ascii_art.dots(o.photo, o.out, o.rows)
        else:
            sculpt_module.stills(o.case_dir, o.out_dir, o.every)
    except (OSError, ValueError, KeyError, RuntimeError, subprocess.CalledProcessError, zipfile.BadZipFile) as e:
        ap.exit(1, f'filmkit image: {e}\n')
    return 0
