"""Photo to a dot map using the pinned, optional ascii-art sampler."""
import pathlib
import subprocess
import sys
from .. import env

from ._source import Source, output_path

REPO = 'https://github.com/0xSero/ascii-art'
SHA = '0968699a97e1807b54e7b7db2603c351490adaed'
SOURCE = Source('ascii-art', REPO, SHA, 'FILMKIT_ASCII_ART')


def dots(photo, out, rows=48):
    if rows < 1:
        raise ValueError('rows must be positive')
    photo = pathlib.Path(photo).expanduser().resolve(strict=True)
    out = output_path(out)
    if out.name == 'NOTICE.md':
        raise ValueError('output name is reserved for NOTICE.md')
    if out == photo:
        raise ValueError('output must differ from the input photo')
    src = SOURCE.tree(['LICENSE', 'scripts/photo_dots.py', 'assets/lattice.json'])
    out.parent.mkdir(parents=True, exist_ok=True)
    # -E ignores PYTHONPATH; remove -c's working-directory entry while retaining
    # installed user-site numpy/scipy/Pillow. No upstream package is imported.
    boot = ("import runpy, sys; sys.path = [p for p in sys.path if p]; "
            "sys.argv = sys.argv[1:]; runpy.run_path(sys.argv[0], run_name='__main__')")
    subprocess.run([sys.executable, '-E', '-c', boot, str(src / 'scripts/photo_dots.py'),
                    str(photo), str(out), str(rows)], check=True, env=env.clean_env())
    SOURCE.notice(src, out.parent, 'Dot map made with `scripts/photo_dots.py`. '
                  '`assets/lattice.json` is fetched only: its third-party grid has no stated licence '
                  'and is not copied into the film. The canvas helper uses an independent grid.')
    print(out)
    return out
