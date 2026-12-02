import importlib.util, json, pathlib, numpy as np
P = pathlib.Path(__file__).resolve().parents[1] / "examples" / "showcase" / "sculpt" / "make_case.py"

def test_baked_case(tmp_path):
    spec = importlib.util.spec_from_file_location("make_case", P); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    m.main(tmp_path)
    steps = sorted((tmp_path / "build" / "steps").glob("*.npz")); assert len(steps) == 15
    for s in steps:
        d = np.load(s); assert d["verts"].shape[1] == 3 and d["faces"].max() < len(d["verts"]) and d["faces"].dtype.kind == "i"
    assert json.loads((tmp_path / "case.json").read_text())["work"]["size"] == [1080, 1350]
