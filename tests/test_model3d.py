import math, os, pathlib, re, shutil, sys, tempfile, types, unittest
from contextlib import contextmanager
from unittest import mock

FAKE_PNG = b"\x89PNG\r\n\x1a\nFAKE"


class _FakeVector:
    def __init__(self, v): self._v = tuple(float(x) for x in v)
    def __iter__(self): return iter(self._v)
    def __getitem__(self, i): return self._v[i]
    def __sub__(self, o): return _FakeVector(a - b for a, b in zip(self._v, o._v))
    def __add__(self, o): return _FakeVector(a + b for a, b in zip(self._v, o._v))
    def __truediv__(self, k): return _FakeVector(a / k for a in self._v)
    def __len__(self): return len(self._v)
    @property
    def x(self): return self._v[0]
    @property
    def y(self): return self._v[1]
    @property
    def z(self): return self._v[2]
    @property
    def length(self): return math.sqrt(sum(a * a for a in self._v))


class _FakeMatrix:
    def __init__(self, rows): self.rows = tuple(tuple(float(x) for x in r) for r in rows)
    @classmethod
    def Translation(cls, v):
        x, y, z = (float(a) for a in v)
        return cls(((1, 0, 0, x), (0, 1, 0, y), (0, 0, 1, z), (0, 0, 0, 1)))
    def to_4x4(self):
        if len(self.rows) == 4: return self
        return _FakeMatrix(self.rows + ((0, 0, 0, 1),))
    def __matmul__(self, other):
        if isinstance(other, _FakeMatrix):
            return _FakeMatrix(tuple(tuple(sum(self.rows[i][k] * other.rows[k][j] for k in range(len(other.rows)))
                                           for j in range(len(other.rows[0]))) for i in range(len(self.rows))))
        if isinstance(other, _FakeVector):
            v = other._v
            return _FakeVector(sum(row[k] * v[k] for k in range(3)) + (row[3] if len(row) > 3 else 0)
                               for row in self.rows[:3])
        return NotImplemented


class _FakeConstraints:
    def new(self, kind):
        return types.SimpleNamespace(kind=kind, target=None, track_axis=None, up_axis=None)


class _FakeObject:
    def __init__(self, name, data=None, kind="MESH"):
        self.name, self.data, self.type = name, data, kind
        self.matrix_world = _FakeMatrix(((1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))
        self.location = (0, 0, 0)
        self.children_recursive = []
        self.bound_box = []
        self.constraints = _FakeConstraints()


def _root():
    root = _FakeObject("root", kind="MESH")
    root.bound_box = [(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    return root


def _cam():
    return types.SimpleNamespace(w=64, h=48, fl=50, eye=(0, -2, 1), R=((1, 0, 0), (0, 1, 0), (0, 0, 1)))


def _write(path, data=FAKE_PNG):
    p = pathlib.Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(data)
    return p


def _fake_tools():
    ctl = types.SimpleNamespace(paths=[], action=None, frame="0001", expand_hash=True)
    scene = types.SimpleNamespace(
        render=types.SimpleNamespace(image_settings=types.SimpleNamespace(), filepath=""),
        display=types.SimpleNamespace(shading=types.SimpleNamespace()),
        collection=types.SimpleNamespace(objects=types.SimpleNamespace(link=lambda o: None)),
        camera=None,
    )
    bpy = types.ModuleType("bpy")
    bpy.context = types.SimpleNamespace(scene=scene)
    bpy.data = types.SimpleNamespace(
        cameras=types.SimpleNamespace(new=lambda name: types.SimpleNamespace()),
        objects=types.SimpleNamespace(new=lambda name, data: _FakeObject(
            name, data, "EMPTY" if data is None else "OBJECT")),
    )

    def render_op(write_still=False):
        path = scene.render.filepath
        if ctl.expand_hash:
            path = re.sub(r"#+", lambda m: (ctl.frame * 8)[-len(m.group(0)):], path)
        ctl.paths.append(path)
        if ctl.action is not None:
            return ctl.action(path)
        _write(path)
        return {"FINISHED"}

    bpy.ops = types.SimpleNamespace(render=types.SimpleNamespace(render=render_op))
    s3d = types.ModuleType("sand3d")
    s3d.empty_scene = lambda: None
    mu = types.ModuleType("mathutils")
    mu.Matrix, mu.Vector = _FakeMatrix, _FakeVector
    return ctl, bpy, s3d, mu


@contextmanager
def fake_tools():
    ctl, bpy, s3d, mu = _fake_tools()
    with mock.patch.dict(sys.modules, {"bpy": bpy, "sand3d": s3d, "mathutils": mu}):
        yield ctl


def _files(d):
    return sorted(str(p.relative_to(d)) for p in pathlib.Path(d).rglob("*") if p.is_file())


class Model3D(unittest.TestCase):
    def test_render_success_returns_output_and_bytes(self):
        from filmkit import model3d
        with tempfile.TemporaryDirectory() as d, fake_tools() as ctl:
            out = pathlib.Path(d, "prop.png")
            got = model3d.render(lambda: _root(), out, _cam())
            self.assertEqual(pathlib.Path(got), out)
            self.assertEqual(out.read_bytes(), FAKE_PNG)

    def test_render_cancelled_operator_raises(self):
        from filmkit import model3d
        with tempfile.TemporaryDirectory() as d, fake_tools() as ctl:
            ctl.action = lambda path: {"CANCELLED"}
            out = pathlib.Path(d, "prop.png")
            with self.assertRaisesRegex(RuntimeError, "render"):
                model3d.render(lambda: _root(), out, _cam())
            self.assertFalse(out.exists())

    def test_render_failure_leaves_no_partial_or_temp_output(self):
        from filmkit import model3d
        with tempfile.TemporaryDirectory() as d, fake_tools() as ctl:
            out = pathlib.Path(d, "nested", "prop.png")

            def boom(path):
                _write(path, b"partial")
                raise ValueError("bpy boom")

            ctl.action = boom
            with self.assertRaises(ValueError):
                model3d.render(lambda: _root(), out, _cam())
            self.assertFalse(out.exists())
            self.assertEqual(_files(d), [])

    def test_render_copy_failure_leaves_no_temp_parts(self):
        from filmkit import model3d
        with tempfile.TemporaryDirectory() as d, fake_tools():
            out = pathlib.Path(d, "prop.png")
            with mock.patch("filmkit.model3d.shutil.copyfile", side_effect=OSError("copy boom")):
                with self.assertRaises(OSError):
                    model3d.render(lambda: _root(), out, _cam())
            self.assertEqual(_files(d), [])

    def test_render_backup_copy_failure_leaves_no_temp_parts(self):
        from filmkit import model3d
        with tempfile.TemporaryDirectory() as d, fake_tools():
            out = pathlib.Path(d, "prop.png"); out.write_bytes(b"old")
            real_copy = shutil.copyfile
            def flaky_copy(src, dst, *a, **k):
                if pathlib.Path(src) == out:
                    pathlib.Path(dst).write_bytes(b"partial")
                    raise OSError("backup copy boom")
                return real_copy(src, dst, *a, **k)
            with mock.patch("filmkit.model3d.os.link", side_effect=OSError("link boom")), \
                 mock.patch("filmkit.model3d.shutil.copyfile", side_effect=flaky_copy):
                with self.assertRaises(OSError):
                    model3d.render(lambda: _root(), out, _cam())
            self.assertEqual(out.read_bytes(), b"old")
            self.assertEqual(_files(d), ["prop.png"])

    def test_render_hash_in_output_path_is_literal(self):
        from filmkit import model3d
        with tempfile.TemporaryDirectory() as d, fake_tools() as ctl:
            out = pathlib.Path(d, "shots#2", "prop#2.png")
            got = model3d.render(lambda: _root(), out, _cam())
            self.assertEqual(pathlib.Path(got), out)
            self.assertEqual(out.read_bytes(), FAKE_PNG)
            self.assertEqual(_files(d), ["shots#2/prop#2.png"])

    def test_turntable_success_returns_expected_paths(self):
        from filmkit import model3d
        with tempfile.TemporaryDirectory() as d, fake_tools() as ctl:
            out_dir = pathlib.Path(d, "views")
            got = model3d.turntable(lambda: _root(), out_dir, n=3, size=64)
            expected = [out_dir / f"view_{i:02d}.png" for i in range(3)]
            self.assertEqual([pathlib.Path(p) for p in got], expected)
            self.assertEqual(_files(d), ["views/view_00.png", "views/view_01.png", "views/view_02.png"])
            for p in expected:
                self.assertEqual(p.read_bytes(), FAKE_PNG)

    def test_turntable_failure_leaves_no_partial_views(self):
        from filmkit import model3d
        with tempfile.TemporaryDirectory() as d, fake_tools() as ctl:
            out_dir = pathlib.Path(d, "views")
            calls = []

            def fail_third(path):
                calls.append(path)
                if len(calls) == 3:
                    _write(path, b"partial")
                    raise RuntimeError("render boom")
                _write(path)
                return {"FINISHED"}

            ctl.action = fail_third
            with self.assertRaises(RuntimeError):
                model3d.turntable(lambda: _root(), out_dir, n=4, size=64)
            self.assertEqual(_files(d), [])

    def test_render_output_permissions_follow_umask_and_preserve_existing_mode(self):
        from filmkit import model3d
        from filmkit.safeio import _default_mode
        with tempfile.TemporaryDirectory() as d, fake_tools():
            fresh = pathlib.Path(d, "fresh.png")
            model3d.render(lambda: _root(), fresh, _cam())
            self.assertEqual(fresh.stat().st_mode & 0o777, _default_mode())
            existing = pathlib.Path(d, "existing.png")
            existing.write_bytes(b"old")
            existing.chmod(0o640)
            model3d.render(lambda: _root(), existing, _cam())
            self.assertEqual(existing.stat().st_mode & 0o777, 0o640)

    def test_turntable_publish_failure_leaves_no_partial_views(self):
        from filmkit import model3d
        with tempfile.TemporaryDirectory() as d, fake_tools():
            out_dir = pathlib.Path(d, "views"); out_dir.mkdir()
            (out_dir / "view_01.png").mkdir()
            with self.assertRaises(OSError):
                model3d.turntable(lambda: _root(), out_dir, n=2, size=64)
            self.assertFalse((out_dir / "view_00.png").exists())
            self.assertEqual(_files(d), [])

    def test_turntable_publish_failure_restores_overwritten_views(self):
        from filmkit import model3d
        with tempfile.TemporaryDirectory() as d, fake_tools():
            out_dir = pathlib.Path(d, "views"); out_dir.mkdir()
            for i in range(3):
                (out_dir / f"view_{i:02d}.png").write_bytes(b"old%d" % i)
            real_replace, calls = os.replace, []
            def flaky(src, dst):
                calls.append((src, dst))
                if len(calls) == 5: raise OSError("publish boom")
                return real_replace(src, dst)
            with mock.patch("filmkit.model3d.os.replace", side_effect=flaky):
                with self.assertRaises(OSError):
                    model3d.turntable(lambda: _root(), out_dir, n=3, size=64)
            for i in range(3):
                self.assertEqual((out_dir / f"view_{i:02d}.png").read_bytes(), b"old%d" % i)
            self.assertEqual(_files(d), ["views/view_00.png", "views/view_01.png", "views/view_02.png"])

    def test_turntable_backup_cleanup_failure_keeps_published_views(self):
        from filmkit import model3d
        with tempfile.TemporaryDirectory() as d, fake_tools():
            out_dir = pathlib.Path(d, "views"); out_dir.mkdir()
            for i in range(3):
                (out_dir / f"view_{i:02d}.png").write_bytes(b"old%d" % i)
            real_unlink = pathlib.Path.unlink
            def flaky_unlink(self, *a, **k):
                if self.suffix == ".part": raise PermissionError("cleanup boom")
                return real_unlink(self, *a, **k)
            with mock.patch.object(pathlib.Path, "unlink", flaky_unlink):
                got = model3d.turntable(lambda: _root(), out_dir, n=3, size=64)
            self.assertEqual(len(got), 3)
            for i in range(3):
                self.assertEqual((out_dir / f"view_{i:02d}.png").read_bytes(), FAKE_PNG)

    def test_turntable_rejects_nonpositive_or_noninteger_n_and_size(self):
        from filmkit import model3d
        with tempfile.TemporaryDirectory() as d, fake_tools():
            for n in (0, -2, 2.0, True):
                with self.assertRaisesRegex(ValueError, "n must be a positive integer"):
                    model3d.turntable(lambda: _root(), pathlib.Path(d, "views"), n=n, size=64)
            for size in (0, -5, 64.0, True):
                with self.assertRaisesRegex(ValueError, "size must be a positive integer"):
                    model3d.turntable(lambda: _root(), pathlib.Path(d, "views"), n=2, size=size)
            self.assertEqual(_files(d), [])

    def test_clear_error_without_tools(self):
        from filmkit import model3d
        with mock.patch.dict(sys.modules, {"bpy": None, "sand3d": None}):
            with self.assertRaisesRegex(RuntimeError, "pip install sand3d"):
                model3d.turntable(lambda: None, "x")


if __name__ == "__main__":
    unittest.main()
