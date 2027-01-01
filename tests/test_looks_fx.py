import numpy as np
from filmkit.looks_fx import LOOKS, apply


def test_every_look_is_valid_and_deterministic():
    yy, xx = np.mgrid[0:64, 0:96].astype(np.float32)
    rgb = np.dstack([xx / 96, yy / 64, (xx + yy) / 160]).astype(np.float32)
    al = (((xx - 48) / 30) ** 2 + ((yy - 32) / 22) ** 2 < 1).astype(np.float32)
    assert len(LOOKS) >= 14
    for name in LOOKS:
        for t in (0.0, 0.7):
            a, b = apply(name, rgb, al, t, 1), apply(name, rgb, al, t, 1)
            assert a.shape == (64, 96, 3) and a.dtype == np.float32, name
            assert np.isfinite(a).all() and a.min() >= 0 and a.max() <= 1, name
            assert np.array_equal(a, b), name


def _sample(h, w):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    rgb = np.dstack([xx / max(1, w - 1), yy / max(1, h - 1), ((xx * 3 + yy * 5) % 17) / 16]).astype(np.float32)
    al = (((xx - w / 2) / (w / 2 + 1e-6)) ** 2 + ((yy - h / 2) / (h / 2 + 1e-6)) ** 2 < 1).astype(np.float32)
    return rgb, al


def test_every_look_handles_tiny_and_odd_sizes():
    for h, w in ((1, 1), (1, 8), (8, 1), (2, 2), (3, 5), (5, 3), (4, 7), (17, 23)):
        rgb, al = _sample(h, w)
        for name in LOOKS:
            a = apply(name, rgb, al, 0.3, 1)
            assert a.shape == (h, w, 3) and a.dtype == np.float32, (name, h, w)
            assert np.isfinite(a).all() and a.min() >= 0 and a.max() <= 1, (name, h, w)


def test_direct_looks_return_float32():
    rgb, al = _sample(32, 48)
    for name, fn in LOOKS.items():
        a = fn(rgb, al, 0.7, 1)
        assert a.shape == (32, 48, 3) and a.dtype == np.float32, name


def test_vhs_rolling_noise_bar_stays_off_frame_when_above_it(monkeypatch):
    import filmkit.looks_fx as fx
    def fake_nz(like, scale, seed, ox=0, oy=0):
        return np.ones_like(like, np.float32) if seed == 9 else np.zeros_like(like, np.float32)
    monkeypatch.setattr(fx, "nz", fake_nz)
    out = fx.vhs(np.zeros((71, 96, 3), np.float32), np.zeros((71, 96), np.float32), 0.0, 0)
    assert out.mean((1, 2)).max() < 0.2


def test_warps_ignore_colour_under_transparent_pixels():
    h, w = 64, 96
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    al = (((xx - 48) / 20) ** 2 + ((yy - 32) / 15) ** 2 < 1).astype(np.float32)
    a, b = np.zeros((h, w, 3), np.float32), np.zeros((h, w, 3), np.float32)
    a[al == 0], b[al == 0] = [1, 0, 1], [0, 1, 0]
    a[al == 1] = b[al == 1] = [.8, .2, .2]
    for name in ("claymation", "impressionist", "futurist"):
        assert np.allclose(apply(name, a, al, 2.5, 1), apply(name, b, al, 2.5, 1)), name


def test_out_of_range_seeds_are_deterministic():
    rgb, al = _sample(8, 8)
    for seed in (-1, -200, 2 ** 32, 10 ** 12):
        for name in LOOKS:
            a, b = apply(name, rgb, al, 0.5, seed), apply(name, rgb, al, 0.5, seed)
            assert np.isfinite(a).all() and np.array_equal(a, b), (name, seed)


def test_cli_and_apply_reject_bad_look_name_and_non_finite_time(tmp_path):
    import subprocess, sys
    from PIL import Image
    import pytest
    rgb, al = _sample(8, 8)
    for name, time in (("bogus", 0.0), ("halftone", float("nan")), ("halftone", float("inf"))):
        with pytest.raises(ValueError):
            apply(name, rgb, al, time, 1)
    src = tmp_path / "in.png"; Image.new("RGB", (8, 8), (100, 50, 20)).save(src)
    for args in (["bogus", str(src), str(tmp_path / "a.png")],
                 ["halftone", str(src), str(tmp_path / "b.png"), "nan"],
                 ["halftone", str(tmp_path / "missing.png"), str(tmp_path / "c.png")]):
        r = subprocess.run([sys.executable, "-m", "filmkit.looks_fx", *args], capture_output=True, text=True)
        assert r.returncode != 0 and "Traceback" not in r.stderr and r.stderr.startswith("looks_fx: "), (args, r.stderr)


def test_huge_finite_time_is_rejected_by_apply_and_cli(tmp_path):
    import subprocess, sys
    from PIL import Image
    import pytest
    rgb, al = _sample(8, 8)
    with pytest.raises(ValueError):
        apply("vhs", rgb, al, 1e308, 1)
    src = tmp_path / "in.png"; Image.new("RGB", (8, 8), (100, 50, 20)).save(src)
    r = subprocess.run([sys.executable, "-m", "filmkit.looks_fx", "vhs", str(src), str(tmp_path / "out.png"), "1e308"], capture_output=True, text=True)
    assert r.returncode != 0 and "Traceback" not in r.stderr and r.stderr.startswith("looks_fx: "), r.stderr
