"""Offline image-layer tests; set the cache env vars to exercise the real pinned sources."""
import json
import pathlib
import subprocess
import sys
from unittest import mock

import numpy as np
import pytest
from PIL import Image

from filmkit.image import ascii_art, sculpt
from filmkit.image._source import Source


def commit_license(root, text='MIT License'):
    subprocess.run(['git', 'init', '-q', str(root)], check=True)
    (root / 'LICENSE').write_text(text)
    subprocess.run(['git', '-C', str(root), 'add', 'LICENSE'], check=True)
    subprocess.run(['git', '-C', str(root), '-c', 'user.name=Test', '-c',
                    'user.email=test', 'commit', '-qm', 'fixture'], check=True)


def test_pin_mismatch_and_missing_checkout(tmp_path, monkeypatch):
    monkeypatch.setenv('FILMKIT_ASCII_ART', str(tmp_path))
    with pytest.raises(ValueError, match='fetch'):
        ascii_art.SOURCE.tree(['LICENSE'])
    commit_license(tmp_path)
    with pytest.raises(ValueError, match='not the pinned commit'):
        ascii_art.SOURCE.tree(['LICENSE'])


def test_exact_pin_rejects_modified_required_file(tmp_path, monkeypatch):
    commit_license(tmp_path)
    sha = subprocess.check_output(['git', '-C', str(tmp_path), 'rev-parse', 'HEAD'], text=True).strip()
    source = Source('fixture', 'https://example.invalid/repo', sha, 'FILMKIT_TEST_SOURCE')
    monkeypatch.setenv('FILMKIT_TEST_SOURCE', str(tmp_path))
    assert source.tree(['LICENSE']) == tmp_path
    (tmp_path / 'LICENSE').write_text('changed')
    with pytest.raises(ValueError, match='modified'):
        source.tree(['LICENSE'])


def test_fetch_uses_exact_sha_and_reuses_cache(tmp_path, monkeypatch):
    monkeypatch.setenv('FILMKIT_ASCII_ART', str(tmp_path / 'cache'))
    with mock.patch('filmkit.image._source.subprocess.run') as run:
        def git_call(args, **kw):
            if 'rev-parse' in args:
                return subprocess.CompletedProcess(args, 0, ascii_art.SHA + '\n', '')
            if 'init' in args:
                (tmp_path / 'cache' / '.git').mkdir()
            return subprocess.CompletedProcess(args, 0, '', '')
        run.side_effect = git_call
        ascii_art.SOURCE.fetch()
        assert any(c.args[0][-6:] == ['fetch', '-q', '--depth', '1', 'origin', ascii_art.SHA]
                   for c in run.call_args_list)
        run.reset_mock()
        ascii_art.SOURCE.fetch()
        assert all('fetch' not in c.args[0] for c in run.call_args_list)


def test_cli_preserves_existing_image_commands():
    from filmkit.__main__ import main
    with mock.patch('filmkit.image_cli.main', return_value=0) as old:
        assert main(['image', 'finish', 'a', 'b']) == 0
        old.assert_called_once_with(['finish', 'a', 'b'])
    with mock.patch.object(ascii_art.SOURCE, 'fetch', return_value=pathlib.Path('cache')) as fetch:
        assert main(['image', 'fetch', 'ascii-art']) == 0
        fetch.assert_called_once()
    with mock.patch.object(sculpt.SOURCE, 'fetch', return_value=pathlib.Path('cache')) as fetch:
        assert main(['image', 'fetch', 'sculpt']) == 0
        fetch.assert_called_once()


def test_invalid_every_and_missing_steps(tmp_path):
    with pytest.raises(ValueError, match='positive'):
        sculpt.stills(tmp_path, tmp_path / 'out', every=0)
    (tmp_path / 'case.json').write_text('{}')
    with pytest.raises(ValueError, match='steps'):
        sculpt.stills(tmp_path, tmp_path / 'out')
    assert not (tmp_path / 'out').exists()


def cached(source, files):
    if not (source.root() / '.git').exists():
        pytest.skip(f'optional offline cache: {source.env}')
    return source.tree(files)


def test_real_photo_dots(tmp_path):
    cached(ascii_art.SOURCE, ['LICENSE', 'scripts/photo_dots.py', 'assets/lattice.json'])
    photo = tmp_path / 'photo.png'
    y, x = np.mgrid[-1:1:100j, -1:1:80j]
    Image.fromarray((np.clip(1 - x*x - y*y, 0, 1) * 255).astype('uint8')).save(photo)
    out = tmp_path / 'film' / 'portrait.map.txt'
    from filmkit.__main__ import main
    assert main(['image', 'dots', str(photo), str(out), '--rows', '12']) == 0
    lines = out.read_text().splitlines()
    assert len(lines) == 12 and '#' in out.read_text()
    assert set(out.read_text()) <= set('#. \n')
    notice = (out.parent / 'NOTICE.md').read_text()
    assert ascii_art.SHA in notice and ascii_art.REPO in notice
    assert 'Permission is hereby granted' in notice
    assert sorted(p.name for p in out.parent.iterdir()) == ['NOTICE.md', 'portrait.map.txt']
    ascii_art.dots(photo, out, rows=12)
    assert (out.parent / 'NOTICE.md').read_text() == notice


def sphere_case(path):
    """Two closed hemispheres sampled as sphere heightfields, with outward triangles."""
    path.mkdir()
    steps = path / 'build' / 'steps'
    steps.mkdir(parents=True)
    n = 12
    x, z = np.meshgrid(np.linspace(-.48, .48, n), np.linspace(-.48, .48, n))
    height = np.sqrt(np.maximum(.5**2 - x*x - z*z, .002))
    V = np.vstack([np.c_[x.ravel(), 2 - height.ravel(), z.ravel()],
                   np.c_[x.ravel(), 2 + height.ravel(), z.ravel()]])
    F = []
    for side in range(2):
        off = side * n*n
        for j in range(n - 1):
            for i in range(n - 1):
                a = off + j*n + i
                triangles = [[a, a+1, a+n], [a+1, a+n+1, a+n]]
                F.extend(t if side == 0 else t[::-1] for t in triangles)
    # Join the two heightfields along their boundary.
    boundary = list(range(n)) + [j*n+n-1 for j in range(1, n)]
    boundary += list(range(n*n-2, (n-1)*n-1, -1)) + [j*n for j in range(n-2, 0, -1)]
    for a, b in zip(boundary, boundary[1:] + boundary[:1]):
        F.extend([[a, a+n*n, b], [b, a+n*n, b+n*n]])
    for k in range(4):
        verts = (V - [0, 2, 0]) * (.7 + k*.1) + [0, 2, 0]
        np.savez_compressed(steps / f'{k:04d}_sphere.npz', verts=verts, faces=np.array(F))
    (path / 'case.json').write_text(json.dumps({'work': {'size': [64, 64]},
        'front': {'K': [90, 90, 32, 32], 'center': [0, 2, 0]}}))


def test_real_sculpt_sphere_stills_and_turntable(tmp_path):
    cached(sculpt.SOURCE, ['LICENSE', sculpt.GEOM])
    case = tmp_path / 'case'
    sphere_case(case)
    before = {p.relative_to(case): p.read_bytes() for p in case.rglob('*') if p.is_file()}
    out = tmp_path / 'film' / 'sculpt'
    from filmkit.__main__ import main
    assert main(['image', 'sculpt-stills', str(case), str(out), '--every', '2']) == 0
    assert [p.name for p in sorted(out.glob('step_*.png'))] == [
        'step_0000.png', 'step_0002.png', 'step_0003.png']
    turntable = sorted((out / 'turntable').glob('*.png'))
    assert len(turntable) == 36
    for p in [*out.glob('step_*.png'), *turntable]:
        a = np.asarray(Image.open(p))
        assert a.shape == (64, 64, 3)
        assert (a.max(axis=2) - a.min(axis=2)).max() > 20  # lit clay, not just background
        assert np.unique(a.reshape(-1, 3), axis=0).shape[0] > 30
    assert turntable[0].read_bytes() != turntable[9].read_bytes()
    assert before == {p.relative_to(case): p.read_bytes() for p in case.rglob('*') if p.is_file()}
    note = (out / 'NOTICE.md').read_text()
    assert sculpt.SHA in note and sculpt.REPO in note and 'Permission is hereby granted' in note
    assert not any('falio' in n or n.endswith('.inputs') for n in sys.modules)


def test_downloads_is_never_an_output(monkeypatch, tmp_path):
    monkeypatch.setattr(pathlib.Path, 'home', lambda: tmp_path)
    from filmkit.image._source import output_path
    with pytest.raises(ValueError, match='Downloads'):
        output_path(tmp_path / 'Downloads' / 'portrait.map.txt')


def test_fetch_from_local_git_transport_is_pinned_and_reusable(tmp_path, monkeypatch):
    origin = tmp_path / 'origin'
    commit_license(origin, 'MIT License\nfixture\n')
    sha = subprocess.check_output(['git', '-C', str(origin), 'rev-parse', 'HEAD'], text=True).strip()
    source = Source('fixture', str(origin), sha, 'FILMKIT_TEST_SOURCE')
    dest = tmp_path / 'cache'
    monkeypatch.setenv('FILMKIT_TEST_SOURCE', str(dest))
    assert source.fetch() == dest
    assert source.tree(['LICENSE']) == dest
    # No transport on a rerun, even if the original repository is unavailable.
    source.repo = str(tmp_path / 'unavailable')
    assert source.fetch() == dest
    with mock.patch('filmkit.image._source.subprocess.run', wraps=subprocess.run) as calls:
        assert source.tree(['LICENSE']) == dest
        assert all('fetch' not in c.args[0] for c in calls.call_args_list)


@pytest.mark.parametrize('bad_verts,bad_faces', [
    ([[float('nan'), 0, 0]], [[0, 0, 0]]),
    ([[0, 0, 0]], [[0, 1, 0]]),
    ([[0, 0, 0]], [[0., 0., 0.]]),
])
def test_sculpt_rejects_malformed_mesh(tmp_path, bad_verts, bad_faces):
    path = tmp_path / 'bad.npz'
    np.savez_compressed(path, verts=bad_verts, faces=bad_faces)
    with pytest.raises(ValueError):
        sculpt.mesh(path)


def test_source_cache_is_private_and_refuses_writable_dirs(tmp_path, monkeypatch):
    origin = tmp_path / 'origin'
    commit_license(origin)
    sha = subprocess.check_output(['git', '-C', str(origin), 'rev-parse', 'HEAD'], text=True).strip()
    source = Source('fixture', str(origin), sha, 'FILMKIT_TEST_SOURCE')
    dest = tmp_path / 'cache'
    monkeypatch.setenv('FILMKIT_TEST_SOURCE', str(dest))
    source.fetch()
    assert (dest.stat().st_mode & 0o077) == 0
    assert source.tree(['LICENSE']) == dest
    dest.chmod(0o775)
    with pytest.raises(ValueError, match='writable by other users'):
        source.tree(['LICENSE'])


def test_dream_validates_stills_and_source_before_setup(tmp_path):
    from filmkit.image import dream
    src = tmp_path / 'in.png'; Image.new('RGB', (8, 8)).save(src)
    with mock.patch.object(dream, 'setup', side_effect=AssertionError('must not load model')):
        for args in (['missing.png', str(tmp_path / 'a')], [str(src), str(tmp_path / 'b'), 'abc'],
                     [str(src), str(tmp_path / 'c'), '0'], [str(src), str(tmp_path / 'd'), '-1']):
            with pytest.raises(SystemExit) as cm:
                dream.main(args)
            assert 'dream:' in str(cm.value)
    assert not any((tmp_path / d).exists() for d in ('a', 'b', 'c', 'd'))

def test_fetch_and_tree_ignore_autocrlf_checkout(tmp_path, monkeypatch):
    cfg = tmp_path / 'gitconfig'
    cfg.write_text('[core]\n\tautocrlf = true\n')
    monkeypatch.setenv('GIT_CONFIG_GLOBAL', str(cfg))
    origin = tmp_path / 'origin'
    commit_license(origin, 'MIT License\nline two\n')
    sha = subprocess.check_output(['git', '-C', str(origin), 'rev-parse', 'HEAD'], text=True).strip()
    source = Source('fixture', str(origin), sha, 'FILMKIT_TEST_SOURCE')
    monkeypatch.setenv('FILMKIT_TEST_SOURCE', str(tmp_path / 'cache'))
    assert source.fetch() == tmp_path / 'cache'
    assert source.tree(['LICENSE']) == tmp_path / 'cache'
    assert (tmp_path / 'cache' / 'LICENSE').read_bytes() == b'MIT License\nline two\n'


def test_fetch_and_tree_ignore_gitattributes_eol_checkout(tmp_path, monkeypatch):
    origin = tmp_path / 'origin'
    commit_license(origin, 'MIT License\nline two\n')
    (origin / '.gitattributes').write_text('* text eol=crlf\n')
    subprocess.run(['git', '-C', str(origin), 'add', '.gitattributes'], check=True)
    subprocess.run(['git', '-C', str(origin), '-c', 'user.name=Test', '-c',
                    'user.email=test', 'commit', '-qm', 'attributes'], check=True)
    sha = subprocess.check_output(['git', '-C', str(origin), 'rev-parse', 'HEAD'], text=True).strip()
    source = Source('fixture', str(origin), sha, 'FILMKIT_TEST_SOURCE')
    monkeypatch.setenv('FILMKIT_TEST_SOURCE', str(tmp_path / 'cache'))
    assert source.fetch() == tmp_path / 'cache'
    assert source.tree(['LICENSE']) == tmp_path / 'cache'
    assert (tmp_path / 'cache' / 'LICENSE').read_bytes() == b'MIT License\nline two\n'


def test_fetch_makes_an_existing_empty_cache_private(tmp_path, monkeypatch):
    origin = tmp_path / 'origin'
    commit_license(origin)
    sha = subprocess.check_output(['git', '-C', str(origin), 'rev-parse', 'HEAD'], text=True).strip()
    source = Source('fixture', str(origin), sha, 'FILMKIT_TEST_SOURCE')
    dest = tmp_path / 'cache'
    dest.mkdir()
    dest.chmod(0o755)
    monkeypatch.setenv('FILMKIT_TEST_SOURCE', str(dest))
    assert source.fetch() == dest
    assert (dest.stat().st_mode & 0o700) == 0o700 and (dest.stat().st_mode & 0o077) == 0
