"""Photo to a dot map using the pinned, optional ascii-art sampler."""
import contextlib
import json
import math
import os
import pathlib
import subprocess
import sys
import tempfile
import warnings
from PIL import Image, ImageOps
from .. import env
from ..safeio import atomic_replace

from ._source import Source, output_path

REPO = 'https://github.com/0xSero/ascii-art'
SHA = '0968699a97e1807b54e7b7db2603c351490adaed'
SOURCE = Source('ascii-art', REPO, SHA, 'FILMKIT_ASCII_ART')


def _photo_input(photo, stack):
    if not photo.is_file():
        raise ValueError(f'{photo}: not a regular file')
    raw = None
    try:
        with warnings.catch_warnings():
            warnings.simplefilter('error', Image.DecompressionBombWarning)
            raw = Image.open(photo)
            raw.load()
    except (OSError, SyntaxError, ValueError, Image.DecompressionBombError, Image.DecompressionBombWarning) as e:
        if raw is not None:
            raw.close()
        raise ValueError(f'{photo}: not a readable image') from e
    try:
        with raw:
            try:
                orientation = raw.getexif().get(274, 1)
            except Exception:
                orientation = 1
            has_alpha = raw.mode in ('RGBA', 'LA', 'PA') or 'transparency' in raw.info
            upright = ImageOps.exif_transpose(raw) if orientation != 1 else raw
            target = None
            if has_alpha:
                rgba = upright.convert('RGBA')
                lo, hi = rgba.getchannel('A').getextrema()
                if hi == 0:
                    raise ValueError(f'{photo}: image is fully transparent')
                if lo < 255:
                    target = Image.new('RGB', rgba.size, (0, 0, 0))
                    target.paste(rgba, mask=rgba.getchannel('A'))
                elif orientation != 1:
                    target = upright.convert('RGB')
            elif orientation != 1:
                target = upright if upright.mode in ('RGB', 'L') else upright.convert('RGB')
            size = upright.size
            if target is None:
                return photo, size
            td = stack.enter_context(tempfile.TemporaryDirectory(prefix='filmkit-dots-'))
            normalized = pathlib.Path(td) / 'photo.png'
            target.save(normalized)
            return normalized, size
    except OSError as e:
        raise ValueError(f'{photo}: not a readable image') from e


def dots(photo, out, rows=48):
    if not isinstance(rows, int) or isinstance(rows, bool) or rows < 1:
        raise ValueError('rows must be positive')
    photo = pathlib.Path(photo).expanduser().resolve(strict=True)
    requested = pathlib.Path(out).expanduser()
    resolved_out = output_path(requested)
    if requested.name == 'NOTICE.md' or resolved_out.name == 'NOTICE.md':
        raise ValueError('output name is reserved for NOTICE.md')
    if resolved_out == photo:
        raise ValueError('output must differ from the input photo')
    if requested.name in ('', '.', '..') or resolved_out.is_dir():
        raise ValueError('output must be a file path, not a directory')
    p = requested.parent
    for q in (p, *p.parents):
        if q.is_symlink():
            raise ValueError(f'refusing a symlinked output dir: {q}')
    out = requested.parent.resolve() / requested.name
    if out != pathlib.Path(os.path.normpath(os.path.abspath(requested))):
        raise ValueError(f'refusing a symlinked output dir: {requested.parent}')
    with contextlib.ExitStack() as stack:
        input_photo, (width, height) = _photo_input(photo, stack)
        src = SOURCE.tree(['LICENSE', 'scripts/photo_dots.py', 'assets/lattice.json'])
        try:
            lattice = json.loads((src / 'assets/lattice.json').read_text())
            px, py = float(lattice['px']), float(lattice['py'])
        except (OSError, ValueError, OverflowError, KeyError, TypeError) as e:
            raise ValueError('ascii-art: invalid lattice.json') from e
        if not (math.isfinite(px) and math.isfinite(py) and px > 0 and py > 0):
            raise ValueError('ascii-art: invalid lattice.json')
        try:
            target_h = rows * py
            target_w = width * (target_h / height)
        except (OverflowError, ZeroDivisionError):
            raise ValueError(f'{photo.name}: rows too large for the image') from None
        if not (math.isfinite(target_h) and math.isfinite(target_w)):
            raise ValueError(f'{photo.name}: rows too large for the image')
        rw, rh = int(target_w), int(target_h)
        if rw < 1 or rh < 1 or target_w < px:
            raise ValueError(f'{photo.name}: image is too narrow for {rows} rows')
        if rw * rh > (Image.MAX_IMAGE_PIXELS or 89_478_485):
            raise ValueError(f'{photo.name}: {rw}x{rh} dot grid is too large')
        out.parent.mkdir(parents=True, exist_ok=True)
        # -E ignores PYTHONPATH; remove -c's working-directory entry while retaining
        # installed user-site numpy/scipy/Pillow. No upstream package is imported.
        boot = ("import runpy, sys; sys.path = [p for p in sys.path if p]; "
                "sys.argv = sys.argv[1:]; runpy.run_path(sys.argv[0], run_name='__main__')")
        with atomic_replace(out) as tmp:
            try:
                subprocess.run([sys.executable, '-E', '-c', boot, str(src / 'scripts/photo_dots.py'),
                                str(input_photo), str(tmp), str(rows)], check=True, env=env.clean_env(),
                               stderr=subprocess.PIPE, encoding='utf-8', errors='replace')
            except subprocess.CalledProcessError as e:
                lines = [line.strip() for line in (e.stderr or '').splitlines() if line.strip()]
                if any('IndexError' in line and 'size 0' in line for line in lines):
                    raise ValueError(f'{photo.name}: image has no foreground to sample') from None
                detail = lines[-1] if lines else f'exit status {e.returncode}'
                raise ValueError(f'{photo.name}: dot sampler failed: {detail}') from None
        SOURCE.notice(src, out.parent, 'Dot map made with `scripts/photo_dots.py`. '
                      '`assets/lattice.json` is fetched only: its third-party grid has no stated licence '
                      'and is not copied into the film. The canvas helper uses an independent grid.')
    print(out)
    return out
