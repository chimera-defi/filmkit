"""Frame geometry and strict cue coverage on tiny, deterministic samples."""
import json

import numpy as np
import pytest

from filmkit.review import cues, surfaces


def test_float_path_uses_each_frames_water():
    frames = [
        {"frame": 4, "point": [4, 5], "water": [[0, 0, 2, 2], [4, 5, 9, 8]]},
        {"frame": 5, "point": [4, 5], "water": [[5, 5, 9, 8]]},
        {"frame": 6, "point": [5, 5], "water": []},
        {"frame": 7, "point": [5, 4], "water": [[4, 5, 9, 8]]},
    ]
    assert surfaces.check_float_path(frames) == [
        {"frame": 5, "point": [4, 5]},
        {"frame": 6, "point": [5, 5]},
        {"frame": 7, "point": [5, 4]},
    ]


def test_particle_clip_reports_point_and_partial_overhang():
    frames = [
        {"frame": 3, "surface": [0, 2, 4, 8],
         "particles": [[4, 8], [0, 2, 4, 8], [1, 1], [3, 5, 5, 6]]},
        {"frame": 4, "surface": [0, 0, 5, 6], "particles": [[3, 5, 5, 6]]},
        {"frame": 5, "surface": [0, 0, 1, 1], "particles": []},
    ]
    assert surfaces.check_particle_clip(frames) == [
        {"frame": 3, "index": 2, "particle": [1, 1]},
        {"frame": 3, "index": 3, "particle": [3, 5, 5, 6]},
    ]


def test_huge_integer_coordinates_rejected_as_value_error():
    with pytest.raises(ValueError):
        surfaces.check_float_path([{"frame": 1, "point": [10 ** 400, 1], "water": [[0, 0, 5, 5]]}])
    with pytest.raises(ValueError):
        surfaces.check_particle_clip([{"frame": 1, "surface": [0, 0, 10 ** 400, 5], "particles": [[1, 1]]}])


def test_malformed_geometry_and_nonfinite_values_rejected():
    with pytest.raises(ValueError):
        surfaces.check_float_path([{"frame": 1, "point": [1, 1], "water": [[5, 0, 0, 5]]}])
    with pytest.raises(ValueError):
        surfaces.check_float_path([{"frame": 1, "point": [1, 1], "water": [[0, 0, 5, 5], [float("nan"), 0, 5, 5]]}])
    with pytest.raises(ValueError):
        surfaces.check_float_path([{"frame": 1, "point": [float("nan"), 1], "water": [[0, 0, 5, 5]]}])
    with pytest.raises(ValueError):
        surfaces.check_particle_clip([{"frame": 1, "surface": [0, 5, 5, 0], "particles": [[1, 1]]}])
    with pytest.raises(ValueError):
        surfaces.check_particle_clip([{"frame": 1, "surface": [0, 0, 5, 5], "particles": [[float("inf"), 1]]}])


@pytest.mark.parametrize(("check", "sample"), [
    ("float-path", {"point": [0, 1], "water": []}),
    ("particle-clip", {"surface": [0, 0, 1, 1], "particles": [[0, 2]]}),
])
def test_surface_commands(tmp_path, capsys, check, sample):
    path = tmp_path / "frames.json"
    path.write_text("[]")
    assert surfaces.main([check, str(path)]) == 0
    assert json.loads(capsys.readouterr().out) == []
    path.write_text(json.dumps([dict(frame=2, **sample)]))
    assert surfaces.main([check, str(path)]) == 1
    assert json.loads(capsys.readouterr().out)[0]["frame"] == 2


def test_every_cue_including_swells(monkeypatch, tmp_path):
    energy = np.zeros(100)
    energy[[15, 50, 67]] = 1
    monkeypatch.setattr(cues, "onsets", lambda media: (energy, 0.01))
    times = {"early": 0.2, "late": 0.45, "outside": 0.6, "missing": 0.99}
    rows = cues.check("stem", times, fps=20, tol=1, window=0.1, swell=["missing"], require_all=True)
    assert [row["status"] for row in rows] == ["PASS", "PASS", "FAIL", "no onset"]
    assert [row["frames"] for row in rows[:3]] == [-1, 1, 1.4]

    path = tmp_path / "timeline.json"
    args = ["stem", "--timeline", str(path), "--fps", "20", "--tol", "1", "--swell", "missing"]
    path.write_text(json.dumps({"cues": {"early": 0.2}}))
    assert cues.main([*args, "--require-all"]) == 0
    for name in ("outside", "missing"):
        path.write_text(json.dumps({"cues": {name: times[name]}}))
        assert cues.main([*args, "--require-all"]) == 1
        assert cues.main(args) == 0


def test_rising_slope_at_window_edge_isnt_an_onset(monkeypatch):
    monkeypatch.setattr(cues, "onsets", lambda media: (np.array([0, 0, 1, 2, 0]), 0.1))
    rows = cues.check("stem", {"hit": 0.1}, fps=10, tol=1, window=0.1, require_all=True)
    assert rows[0]["status"] == "no onset"


def test_zero_energy_rise_is_not_an_onset_at_any_floor(monkeypatch):
    monkeypatch.setattr(cues, "onsets", lambda media: (np.zeros(100), 0.01))
    for floor in (0, -1):
        rows = cues.check("stem", {"hit": 0.2}, floor=floor, require_all=True)
        assert rows[0]["status"] == "no onset"
    monkeypatch.setattr(cues, "onsets", lambda media: (np.array([0, 0, 1, 0]), 0.1))
    rows = cues.check("stem", {"hit": 0.1}, fps=10, tol=1, floor=0, window=0.1, require_all=True)
    assert rows[0]["status"] == "PASS"


def test_non_numeric_or_nonfinite_cue_times_rejected(monkeypatch):
    monkeypatch.setattr(cues, "onsets", lambda media: (np.array([0.0, 1.0]), 0.1))
    for bad in (True, float("nan"), float("inf"), "0.1", 10 ** 400):
        with pytest.raises(ValueError, match="cue"):
            cues.check("stem", {"hit": bad})


def test_non_regular_media_rejected_before_ffmpeg(tmp_path, monkeypatch):
    calls = []
    monkeypatch.setattr(cues.subprocess, "run", lambda *a, **k: calls.append(a))
    d = tmp_path / "media.wav"; d.mkdir()
    for bad in (d, tmp_path / "missing.wav"):
        with pytest.raises(ValueError, match="regular file"):
            cues.onsets(str(bad))
    assert calls == []

def test_large_finite_cue_and_window_values_do_not_overflow(monkeypatch):
    monkeypatch.setattr(cues, "onsets", lambda media: (np.array([1.0, 0.0, 2.0]), 0.01))
    assert cues.check("stem", {"far": 1e308})[0]["status"] == "no onset"
    assert cues.check("stem", {"hit": 0.01}, window=1e308)[0]["status"] == "PASS"
    assert cues.check("stem", {"hit": 0.01}, fps=1e-320, tol=3, require_all=True)[0]["status"] == "PASS"
