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
