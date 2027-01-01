"""Correctness edges for the offline image layers: input validation, orientation and path safety."""
import json
import pathlib
import subprocess

import numpy as np
import pytest
from PIL import Image

from filmkit.image import ascii_art, sculpt
from filmkit.image._source import output_path


def _fake_source(tmp_path, monkeypatch):
    src = tmp_path / 'src'
    (src / 'assets').mkdir(parents=True)
    (src / 'scripts').mkdir()
    (src / 'LICENSE').write_text('MIT License')
    (src / 'scripts/photo_dots.py').write_text('')
    (src / 'assets/lattice.json').write_text(json.dumps({'px': 20, 'py': 40}))
    monkeypatch.setattr(ascii_art.SOURCE, 'tree', lambda files: src)
    monkeypatch.setattr(ascii_art.SOURCE, 'notice', lambda *args: None)
    return src


def _no_source(monkeypatch):
    def fail(files):
        raise AssertionError('source must not be loaded for invalid input')
    monkeypatch.setattr(ascii_art.SOURCE, 'tree', fail)


def test_dots_rejects_missing_unreadable_or_transparent_before_source(tmp_path, monkeypatch):
    _no_source(monkeypatch)
    with pytest.raises(FileNotFoundError):
        ascii_art.dots(tmp_path / 'missing.png', tmp_path / 'o.txt')
    directory = tmp_path / 'dir'
    directory.mkdir()
    text = tmp_path / 'notes.txt'
    text.write_text('not an image')
    transparent = tmp_path / 'clear.png'
    Image.new('RGBA', (16, 16), (255, 255, 255, 0)).save(transparent)
    for photo, match in ((directory, 'regular file'), (text, 'readable image'), (transparent, 'transparent')):
        with pytest.raises(ValueError, match=match):
            ascii_art.dots(photo, tmp_path / 'o.txt')


def test_dots_rejects_huge_photo_before_source(tmp_path, monkeypatch):
    _no_source(monkeypatch)
    photo = tmp_path / 'photo.png'
    Image.new('RGB', (20, 20), (255, 255, 255)).save(photo)
    monkeypatch.setattr(Image, 'MAX_IMAGE_PIXELS', 100)
    with pytest.raises(ValueError, match='readable image'):
        ascii_art.dots(photo, tmp_path / 'o.txt')


def test_dots_rejects_zero_width_scaling_before_sampler(tmp_path, monkeypatch):
    _fake_source(tmp_path, monkeypatch)
    photo = tmp_path / 'tall.png'
    Image.new('L', (1, 400), 255).save(photo)
    monkeypatch.setattr(ascii_art.subprocess, 'run', lambda *a, **k: (_ for _ in ()).throw(
        AssertionError('sampler must not run')))
    with pytest.raises(ValueError, match='too narrow'):
        ascii_art.dots(photo, tmp_path / 'o.txt', rows=1)


def test_dots_rejects_huge_rows_before_sampler(tmp_path, monkeypatch):
    _fake_source(tmp_path, monkeypatch)
    photo = tmp_path / 'photo.png'
    Image.new('L', (40, 40), 255).save(photo)
    monkeypatch.setattr(ascii_art.subprocess, 'run', lambda *a, **k: (_ for _ in ()).throw(
        AssertionError('sampler must not run')))
    with pytest.raises(ValueError, match='too large'):
        ascii_art.dots(photo, tmp_path / 'o.txt', rows=10**9)


def test_dots_rejects_dotdot_output_without_creating_dirs(tmp_path, monkeypatch):
    _fake_source(tmp_path, monkeypatch)
    photo = tmp_path / 'photo.png'
    Image.new('L', (40, 40), 255).save(photo)
    monkeypatch.setattr(ascii_art.subprocess, 'run', lambda *a, **k: subprocess.CompletedProcess(a[0], 0))
    with pytest.raises(ValueError, match='file path'):
        ascii_art.dots(photo, tmp_path / 'missing' / 'deeper' / '..')
    assert not (tmp_path / 'missing').exists()


def test_dots_refuses_symlinked_output_dir(tmp_path, monkeypatch):
    _no_source(monkeypatch)
    photo = tmp_path / 'photo.png'
    Image.new('L', (40, 40), 255).save(photo)
    outside = tmp_path / 'outside'
    outside.mkdir()
    link = tmp_path / 'link'
    link.symlink_to(outside, target_is_directory=True)
    with pytest.raises(ValueError, match='symlinked output dir'):
        ascii_art.dots(photo, link / 'o.txt')
    assert list(outside.iterdir()) == []


def test_dots_refuses_symlinked_output_dir_behind_missing_dotdot(tmp_path, monkeypatch):
    _no_source(monkeypatch)
    photo = tmp_path / 'photo.png'
    Image.new('L', (40, 40), 255).save(photo)
    outside = tmp_path / 'outside'
    outside.mkdir()
    link = tmp_path / 'link'
    link.symlink_to(outside, target_is_directory=True)
    with pytest.raises(ValueError, match='symlinked output dir'):
        ascii_art.dots(photo, tmp_path / 'ghost' / '..' / 'link' / 'o.txt')
    assert list(outside.iterdir()) == []


def test_dots_applies_exif_orientation_and_replaces_output_symlink(tmp_path, monkeypatch):
    _fake_source(tmp_path, monkeypatch)
    photo = tmp_path / 'sideways.jpg'
    im = Image.new('RGB', (40, 20), (0, 0, 0))
    im.paste((255, 255, 255), (0, 0, 20, 20))
    exif = im.getexif()
    exif[274] = 6
    im.save(photo, exif=exif)
    seen = {}

    def run(cmd, **kw):
        seen['size'] = Image.open(cmd[5]).size
        pathlib.Path(cmd[6]).write_text('new\n')
        return subprocess.CompletedProcess(cmd, 0)

    monkeypatch.setattr(ascii_art.subprocess, 'run', run)
    victim = tmp_path / 'victim.txt'
    victim.write_text('KEEP')
    out = tmp_path / 'sideways.map.txt'
    out.symlink_to(victim)
    assert ascii_art.dots(photo, out, rows=12) == out.resolve()
    assert seen['size'] == (20, 40)
    assert victim.read_text() == 'KEEP'
    assert not out.is_symlink() and out.read_text() == 'new\n'


def test_dots_reports_empty_foreground_cleanly(tmp_path, monkeypatch):
    _fake_source(tmp_path, monkeypatch)
    photo = tmp_path / 'photo.png'
    Image.new('L', (40, 40), 0).save(photo)

    def run(cmd, **kw):
        raise subprocess.CalledProcessError(1, cmd, stderr=(
            'Traceback (most recent call last):\n'
            'IndexError: index -1 is out of bounds for axis 0 with size 0\n'))

    monkeypatch.setattr(ascii_art.subprocess, 'run', run)
    with pytest.raises(ValueError, match='foreground'):
        ascii_art.dots(photo, tmp_path / 'o.txt')


def test_output_path_rejects_downloads_through_symlinked_home(tmp_path, monkeypatch):
    real = tmp_path / 'real'
    (real / 'Downloads').mkdir(parents=True)
    home = tmp_path / 'home'
    home.symlink_to(real, target_is_directory=True)
    monkeypatch.setattr(pathlib.Path, 'home', lambda: home)
    with pytest.raises(ValueError, match='Downloads'):
        output_path(home / 'Downloads' / 'portrait.map.txt')


def _write_npy(p):
    with p.open('wb') as f:
        np.save(f, np.zeros(3))


@pytest.mark.parametrize('write', [
    lambda p: p.write_bytes(b''),
    lambda p: np.savez(p, verts=np.zeros((1, 3)), faces=np.zeros((1, 3))),
    lambda p: np.savez(p, verts=np.array([[1 + 2j, 0, 0]]), faces=np.array([[0, 0, 0]])),
    _write_npy,
])
def test_sculpt_mesh_rejects_bad_archives_and_complex_verts(tmp_path, write):
    bad = tmp_path / 'bad.npz'
    write(bad)
    with pytest.raises(ValueError):
        sculpt.mesh(str(bad))


@pytest.mark.parametrize('cfg', [
    {'work': None, 'front': {'K': [90, 90, 32, 32], 'center': [0, 2, 0]}},
    {'work': {'size': [True, 64]}, 'front': {'K': [90, 90, 32, 32], 'center': [0, 2, 0]}},
    {'work': {'size': [10**308, 64]}, 'front': {'K': [90, 90, 32, 32], 'center': [0, 2, 0]}},
    {'work': {'size': [60000, 60000]}, 'front': {'K': [90, 90, 32, 32], 'center': [0, 2, 0]}},
])
def test_sculpt_stills_rejects_malformed_or_huge_case_before_source(tmp_path, monkeypatch, cfg):
    case = tmp_path / 'case'
    steps = case / 'build' / 'steps'
    steps.mkdir(parents=True)
    (steps / '0000.npz').write_bytes(b'')
    (case / 'case.json').write_text(json.dumps(cfg))
    monkeypatch.setattr(sculpt.SOURCE, 'tree', lambda files: (_ for _ in ()).throw(
        AssertionError('source must not be loaded for invalid case')))
    with pytest.raises(ValueError, match='case.json'):
        sculpt.stills(case, tmp_path / 'out')


@pytest.mark.parametrize('every', [0, 1.5, True, '2'])
def test_sculpt_stills_rejects_bad_every_before_source(tmp_path, monkeypatch, every):
    case = tmp_path / 'case'
    steps = case / 'build' / 'steps'
    steps.mkdir(parents=True)
    (steps / '0000.npz').write_bytes(b'')
    (case / 'case.json').write_text(json.dumps(
        {'work': {'size': [8, 8]}, 'front': {'K': [90, 90, 32, 32], 'center': [0, 2, 0]}}))
    monkeypatch.setattr(sculpt.SOURCE, 'tree', lambda files: (_ for _ in ()).throw(
        AssertionError('source must not be loaded for invalid every')))
    with pytest.raises(ValueError, match='every'):
        sculpt.stills(case, tmp_path / 'out', every=every)


def test_sculpt_refuses_symlinked_output_dir(tmp_path, monkeypatch):
    case = tmp_path / 'case'
    steps = case / 'build' / 'steps'
    steps.mkdir(parents=True)
    (steps / '0000.npz').write_bytes(b'')
    (case / 'case.json').write_text(json.dumps(
        {'work': {'size': [8, 8]}, 'front': {'K': [90, 90, 32, 32], 'center': [0, 2, 0]}}))
    monkeypatch.setattr(sculpt.SOURCE, 'tree', lambda files: (_ for _ in ()).throw(
        AssertionError('source must not be loaded for symlinked output dir')))
    outside = tmp_path / 'outside'
    outside.mkdir()
    link = tmp_path / 'link'
    link.symlink_to(outside, target_is_directory=True)
    with pytest.raises(ValueError, match='symlinked output dir'):
        sculpt.stills(case, link)
    assert list(outside.iterdir()) == []


def test_cli_reports_symlink_loop_cleanly(tmp_path, capsys):
    from filmkit.image import main
    photo = tmp_path / 'photo.png'
    Image.new('L', (8, 8), 255).save(photo)
    loop = tmp_path / 'loop'
    loop.symlink_to(loop)
    with pytest.raises(SystemExit) as e:
        main(['dots', str(photo), str(loop / 'o.txt')])
    assert e.value.code == 1
    err = capsys.readouterr().err
    assert 'filmkit image:' in err and 'Traceback' not in err


def test_sculpt_refuses_symlinked_output_dir_through_cli(tmp_path, monkeypatch, capsys):
    from filmkit.image import main
    case = tmp_path / 'case'
    steps = case / 'build' / 'steps'
    steps.mkdir(parents=True)
    (steps / '0000.npz').write_bytes(b'')
    (case / 'case.json').write_text(json.dumps(
        {'work': {'size': [8, 8]}, 'front': {'K': [90, 90, 32, 32], 'center': [0, 2, 0]}}))
    monkeypatch.setattr(sculpt.SOURCE, 'tree', lambda files: (_ for _ in ()).throw(
        AssertionError('source must not be loaded for invalid output')))
    outside = tmp_path / 'outside'
    outside.mkdir()
    link = tmp_path / 'link'
    link.symlink_to(outside, target_is_directory=True)
    with pytest.raises(SystemExit) as e:
        main(['sculpt-stills', str(case), str(link)])
    assert e.value.code == 1
    err = capsys.readouterr().err
    assert 'symlinked output dir' in err and 'Traceback' not in err
    assert list(outside.iterdir()) == []


def test_sculpt_cli_reports_corrupt_compressed_mesh(tmp_path, monkeypatch, capsys):
    import io
    import zipfile
    from filmkit.image import main
    case = tmp_path / 'case'
    steps = case / 'build' / 'steps'
    steps.mkdir(parents=True)
    (case / 'case.json').write_text(json.dumps(
        {'work': {'size': [8, 8]}, 'front': {'K': [90, 90, 32, 32], 'center': [0, 2, 0]}}))
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as z:
        b = io.BytesIO()
        np.save(b, np.zeros((50, 3)))
        z.writestr('verts.npy', b.getvalue())
        b = io.BytesIO()
        np.save(b, np.array([[0, 0, 0]]))
        z.writestr('faces.npy', b.getvalue())
    good = buf.getvalue()
    info = zipfile.ZipFile(io.BytesIO(good)).infolist()[0]
    off = info.header_offset + 30 + len(info.filename) + len(info.extra)
    bad = bytearray(good)
    bad[off] ^= 0xff
    (steps / '0000.npz').write_bytes(bytes(bad))
    src = tmp_path / 'src'
    (src / sculpt.GEOM).parent.mkdir(parents=True)
    (src / sculpt.GEOM).write_text('def make_cam(*a): return None\n')
    monkeypatch.setattr(sculpt.SOURCE, 'tree', lambda files: src)
    with pytest.raises(SystemExit) as e:
        main(['sculpt-stills', str(case), str(tmp_path / 'out')])
    assert e.value.code == 1
    err = capsys.readouterr().err
    assert 'unreadable mesh archive' in err and 'Traceback' not in err


def test_sculpt_refuses_symlinked_output_dir_behind_missing_dotdot(tmp_path, monkeypatch):
    case = tmp_path / 'case'
    steps = case / 'build' / 'steps'
    steps.mkdir(parents=True)
    np.savez_compressed(steps / '0000.npz', verts=np.array([[0., 0., 0.], [1., 0., 0.], [0., 1., 0.]]),
                        faces=np.array([[0, 1, 2]]))
    (case / 'case.json').write_text(json.dumps(
        {'work': {'size': [8, 8]}, 'front': {'K': [90, 90, 4, 4], 'center': [0, 2, 0]}}))
    src = tmp_path / 'src'
    (src / sculpt.GEOM).parent.mkdir(parents=True)
    (src / sculpt.GEOM).write_text(
        'import numpy as np\n'
        'def make_cam(*a): return None\n'
        'def vertex_normals(V, F): return None\n'
        'def raster(V, F, cam, w, h, VN=None, maxpix=None):\n'
        '    return {"ncam": np.zeros((h, w), dtype=np.uint8), "mask": np.zeros((h, w), dtype=bool)}\n'
        'def clay_shade(ncam, mask): return np.zeros((*mask.shape, 3), dtype=np.uint8)\n')
    (src / 'LICENSE').write_text('MIT License')
    monkeypatch.setattr(sculpt.SOURCE, 'tree', lambda files: src)
    outside = tmp_path / 'outside'
    outside.mkdir()
    link = tmp_path / 'link'
    link.symlink_to(outside, target_is_directory=True)
    with pytest.raises(ValueError, match='symlinked output dir'):
        sculpt.stills(case, tmp_path / 'ghost' / '..' / 'link' / 'out')
    assert list(outside.iterdir()) == []
