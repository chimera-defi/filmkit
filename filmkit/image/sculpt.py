"""Offline clay stills from baked image-to-sculpt meshes, without generation or Blender."""
import json
import os
import pathlib
import types
import zipfile
import zlib

import numpy as np
from PIL import Image

from ._source import Source, output_path
from ..safeio import atomic_replace

REPO = 'https://github.com/gokayfem/image-to-sculpt'
SHA = '454381c13f2506b12d392e9286a8d32fc9549566'
SOURCE = Source('sculpt', REPO, SHA, 'FILMKIT_IMAGE_TO_SCULPT')
GEOM = 'skills/image-to-sculpt/scripts/i2s/geom.py'
MAX_DIM = 65535


def geometry(src):
    # Load this one audited, numpy/scipy-only module, bypassing package initialisers
    # and avoiding bytecode writes into the cache. No generation modules are loaded.
    module = types.ModuleType('_filmkit_sculpt_geom')
    module.__file__ = str(src / GEOM)
    exec(compile((src / GEOM).read_text(), module.__file__, 'exec'), module.__dict__)
    return module


def mesh(path):
    path = pathlib.Path(path)
    try:
        with np.load(path, allow_pickle=False) as data:
            raw_v, raw_f = data['verts'], data['faces']
    except (KeyError, IndexError, TypeError, EOFError, ValueError, zipfile.BadZipFile, zlib.error) as e:
        raise ValueError(f'{path.name}: unreadable mesh archive ({e})') from e
    if raw_v.dtype.kind == 'c':
        raise ValueError(f'{path.name}: verts must be finite Nx3')
    try:
        V = np.asarray(raw_v, dtype=float)
    except (TypeError, ValueError) as e:
        raise ValueError(f'{path.name}: verts must be finite Nx3') from e
    F = np.asarray(raw_f)
    if V.ndim != 2 or V.shape[1] != 3 or not len(V) or not np.isfinite(V).all():
        raise ValueError(f'{path.name}: verts must be finite Nx3')
    if (F.ndim != 2 or F.shape[1] != 3 or not len(F) or F.dtype.kind not in 'iu'
            or F.min() < 0 or F.max() >= len(V)):
        raise ValueError(f'{path.name}: faces must be valid integer Mx3 indices')
    return V, F.astype(np.int64)


def stills(case_dir, out_dir, every=1):
    if not isinstance(every, int) or isinstance(every, bool) or every < 1:
        raise ValueError('every must be positive')
    case = pathlib.Path(case_dir).expanduser().resolve()
    steps = sorted((case / 'build' / 'steps').glob('*.npz'))
    if not steps:
        raise ValueError('no baked build/steps/*.npz meshes')
    raw_cfg = (case / 'case.json').read_text()
    try:
        cfg = json.loads(raw_cfg)
        w, h = cfg['work']['size']
        K = np.asarray(cfg['front']['K'], dtype=float)
        center = np.asarray(cfg['front']['center'], dtype=float)
    except (ValueError, OverflowError, KeyError, TypeError, AttributeError) as e:
        raise ValueError(f'invalid case.json: {e}') from e
    limit = Image.MAX_IMAGE_PIXELS or 89_478_485
    if (type(w) is not int or type(h) is not int or not 1 <= w <= MAX_DIM or not 1 <= h <= MAX_DIM
            or w * h > limit
            or K.shape != (4,) or not np.isfinite(K).all() or (K[:2] <= 0).any()
            or center.shape != (3,) or not np.isfinite(center).all() or center[1] <= 0):
        raise ValueError('invalid work size, front.K or front.center in case.json')
    requested = pathlib.Path(out_dir).expanduser()
    for q in (requested, *requested.parents):
        if q.is_symlink():
            raise ValueError(f'refusing a symlinked output dir: {q}')
    out = output_path(requested)
    if out != pathlib.Path(os.path.normpath(os.path.abspath(requested))):
        raise ValueError(f'refusing a symlinked output dir: {requested}')
    if out == case or case in out.parents:
        raise ValueError('output must be outside the baked case directory')
    src = SOURCE.tree(['LICENSE', GEOM])
    G = geometry(src)
    selected = list(range(0, len(steps), every))
    if selected[-1] != len(steps) - 1:
        selected.append(len(steps) - 1)
    turn = out / 'turntable'
    if turn.is_symlink(): raise ValueError('refusing a symlinked turntable dir')
    turn.mkdir(parents=True, exist_ok=True)

    def draw(V, F, normals, cam, path):
        # Upstream defaults to rejecting triangles spanning 48 px; allow coarse baked
        # meshes too, so a valid large triangle does not disappear from the still.
        r = G.raster(V, F, cam, w, h, VN=normals, maxpix=max(w, h) * 4)
        with atomic_replace(path) as tmp: Image.fromarray(G.clay_shade(r['ncam'], r['mask'])).save(tmp, format="PNG")

    front = G.make_cam({}, center, K)
    for i in selected:
        V, F = mesh(steps[i])
        N = G.vertex_normals(V, F)
        draw(V, F, N, front, out / f'step_{i:04d}.png')
    # Use the final baked step even when --every would otherwise omit it. Recenter
    # the orbit so off-axis subjects stay framed through the full revolution.
    fx, fy = K[:2] * .8
    orbit_K = (fx, fy, w/2 - fx*center[0]/center[1], h/2 + fy*center[2]/center[1])
    for i in range(36):
        draw(V, F, N, G.make_cam({'az': i * 10, 'el': 10}, center, orbit_K), turn / f'{i:04d}.png')
    SOURCE.notice(src, out, 'Clay stills rendered with `' + GEOM + '` '
                  '(z-buffer rasteriser, vertex normals, cameras and clay_shade). '
                  'Only generated PNGs are delivered; no upstream source is bundled.')
    print(f'{out}: {len(selected)} step stills, 36 turntable stills')
    return out
