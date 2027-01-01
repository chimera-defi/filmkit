"""Offline wrapper tests: original tiny modules, mocked upstream API, real WebGL2 compilation."""
import json
import os
import pathlib
import shutil
import subprocess
import sys
from types import SimpleNamespace
from unittest.mock import Mock, patch

import pytest
from PIL import Image

from filmkit import shader_skills as S

ROOT = pathlib.Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "tests/fixtures/shader_skills"
SCENE = """uniform float uGreen;
void mainImage(out vec4 c, in vec2 xy) {
    c = vec4(fixtureTint(xy / uResolution, uGreen + uTime * 0.1), 1.0);
}
"""


@pytest.fixture
def project(tmp_path):
    checkout = tmp_path / "checkout"
    shutil.copytree(FIXTURE, checkout)
    film = tmp_path / "film"
    (film / "glsl").mkdir(parents=True)
    (film / "glsl/test.scene.glsl").write_text(SCENE)
    # An API stand-in, not a copied/trimmed upstream parser. The actual upstream API is
    # exercised separately by the example; tests own only the host/wrapper contract.
    lib = SimpleNamespace(by_name={"fixtureTint": [SimpleNamespace(kind="fn", module="color")],
                                   "fixtureBias": [SimpleNamespace(kind="fn", module="common")]},
                          modules={"common": "", "color": ""}, idents=lambda code: {"fixtureTint"})
    def bundled(library, scene):
        assert library.idents(scene) == {"fixtureTint", "fixtureBias"}
        glsl = checkout / S.SKILL / "glsl"
        return (glsl / "common.glsl").read_text() + (glsl / "color.glsl").read_text() + scene
    api = {"Library": Mock(return_value=lib), "parse": lambda source: [],
           "bundle_source": Mock(side_effect=bundled), "cmd_search": Mock(return_value=0)}
    with patch.object(S, "tree", return_value=checkout), patch.object(S, "tools", return_value=api):
        yield film, api


def build(project):
    film, _ = project
    return S.bundle(film, "test", ["fixtureBias"], ["common", "color"])


def test_bundle_host_notice_and_only_selected_code(project):
    film, api = project
    out = build(project)
    src = out.read_text()
    assert src.startswith("#version 300 es\n")
    for text in ("precision highp float;", "uniform vec2 uResolution;", "uniform float uTime;",
                 "uniform float uGreen;", "mainImage(c, gl_FragCoord.xy)"):
        assert text in src
    assert src.index("float fixtureBias") < src.index("vec3 fixtureTint") < src.index("void mainImage")
    assert api["bundle_source"].call_count == 1
    notice = (film / "glsl/NOTICE.md").read_text()
    assert S.REPO in notice and S.SHA in notice and "MIT License" in notice
    assert f"{S.REPO}/blob/{S.SHA}/CREDITS.md" in notice
    # Rebuilds do not duplicate attribution, even with other shader notices present.
    (film / "glsl/NOTICE.md").write_text("# Another library\n\n" + notice)
    # The fixture library is reused: restore its original idents before a second build.
    api["Library"].return_value.idents = lambda source: {"fixtureTint"}
    build(project)
    assert (film / "glsl/NOTICE.md").read_text().count("# test.glsl\n") == 1
    assert sorted(p.name for p in (film / "glsl").iterdir()) == ["NOTICE.md", "test.glsl", "test.scene.glsl"]


def test_bundle_writes_do_not_follow_symlinks(project, tmp_path):
    film, _ = project
    victim = tmp_path / "victim.txt"
    victim.write_text("KEEP")
    os.symlink(victim, film / "glsl/test.glsl")
    os.symlink(victim, film / "glsl/NOTICE.md")
    build(project)
    assert victim.read_text() == "KEEP"
    assert not (film / "glsl/test.glsl").is_symlink()
    assert not (film / "glsl/NOTICE.md").is_symlink()
    assert "mainImage" in (film / "glsl/test.glsl").read_text()


def test_bundle_refuses_symlinked_glsl_dir(project, tmp_path):
    film, _ = project
    (film / "glsl/test.scene.glsl").unlink(); (film / "glsl").rmdir()
    outside = tmp_path / "outside"; outside.mkdir()
    (film / "glsl").symlink_to(outside)
    with pytest.raises(ValueError, match="symlinked glsl dir"):
        build(project)
    assert list(outside.iterdir()) == []


@pytest.mark.parametrize("funcs,modules,error", [(["unknown"], [], "unknown function"),
                          (["fixtureBias"], ["missing"], "unknown modules"),
                          (["fixtureBias"], ["common"], "outside --modules")])
def test_bad_selection_does_not_write(project, funcs, modules, error):
    film, _ = project
    with pytest.raises(ValueError, match=error):
        S.bundle(film, "test", funcs, modules)
    assert not (film / "glsl/test.glsl").exists()
    assert not (film / "glsl/NOTICE.md").exists()


def test_missing_scene_and_path_escape(project):
    film, _ = project
    with pytest.raises(FileNotFoundError):
        S.bundle(film, "missing", ["fixtureTint"])
    with pytest.raises(ValueError, match="NAME"):
        S.bundle(film, "../escape", ["fixtureTint"])


def test_uniforms_preserved_and_invalid_host_rejected():
    src = S.wrap("uniform vec2 uResolution;\nuniform float uTime, uGreen;\n" + SCENE)
    assert src.count("uniform vec2 uResolution;") == 1
    assert src.count("uniform float uTime") == 1
    for bad in ("#version 300 es\n" + SCENE, SCENE + "void main() {}", "void other() {}",
                "uniform vec3 uResolution;\n" + SCENE):
        with pytest.raises(ValueError):
            S.wrap(bad)


def test_uniforms_ignore_comments():
    src = ("// uniform float commented;\n/* uniform vec3 blocked; */\n"
           "uniform vec2 uResolution;\nuniform mediump float uTime, uGreen;\n")
    assert S.uniforms(src) == [("uResolution", "vec2"), ("uTime", "float"), ("uGreen", "float")]


def test_parser_errors_carry_the_shader_prefix(capsys):
    with pytest.raises(SystemExit) as cm:
        S.main(["nope"])
    assert cm.value.code == 2
    assert capsys.readouterr().err.startswith("shader: ")


def test_search_dispatch(project):
    _, api = project
    assert S.main(["search", "warm", "light"]) == 0
    api["cmd_search"].assert_called_once_with(api["Library"].return_value, ["warm", "light"])


def test_cli_wired():
    r = subprocess.run([sys.executable, "-m", "filmkit", "shader", "--help"], cwd=ROOT,
                       capture_output=True, text=True)
    assert r.returncode == 0 and "bundle" in r.stdout


def test_cache_requires_pin_and_clean_inputs(tmp_path, monkeypatch):
    fixture = tmp_path / "shader-fixture"
    shutil.copytree(FIXTURE, fixture)
    fixture.chmod(0o700)
    monkeypatch.setenv("FILMKIT_SHADER_SKILLS", str(fixture))
    with patch.object(S, "git", return_value="wrong"):
        with pytest.raises(SystemExit, match="not the pinned commit"):
            S.tree()
    for replies in ([S.SHA, "modified"], [S.SHA, "", "untracked.glsl"]):
        with patch.object(S, "git", side_effect=replies):
            with pytest.raises(SystemExit, match="modified inputs"):
                S.tree()
    monkeypatch.setenv("FILMKIT_SHADER_SKILLS", str(tmp_path / "absent"))
    with pytest.raises(SystemExit, match="filmkit shader fetch"):
        S.tree()


def test_cache_is_private_and_refuses_world_writable_dir(tmp_path, monkeypatch):
    """fetch makes a private cache; tree refuses a cache directory another user could modify"""
    cache = tmp_path / "cache"
    monkeypatch.setenv("FILMKIT_SHADER_SKILLS", str(cache))
    def fake_git(d, *args):
        if args[0] == "init": (d / ".git").mkdir()
        if args[0] == "rev-parse": raise subprocess.CalledProcessError(1, "git")
        return ""
    with patch.object(S, "git", side_effect=fake_git), patch.object(S, "tree", return_value=cache):
        S.fetch()
    assert (cache.stat().st_mode & 0o077) == 0
    cache.chmod(0o775)
    with patch.object(S, "git", side_effect=[S.SHA, "", ""]):
        with pytest.raises(SystemExit, match="writable by other users"):
            S.tree()


def test_fetch_makes_an_existing_empty_cache_private(tmp_path, monkeypatch):
    cache = tmp_path / "cache"
    cache.mkdir(); cache.chmod(0o775)
    monkeypatch.setenv("FILMKIT_SHADER_SKILLS", str(cache))
    def fake_git(d, *args):
        if args[0] == "init": (d / ".git").mkdir()
        return ""
    with patch.object(S, "git", side_effect=fake_git), patch.object(S, "tree", return_value=cache):
        assert S.fetch() == cache
    assert (cache.stat().st_mode & 0o700) == 0o700 and (cache.stat().st_mode & 0o077) == 0


def test_fetch_refuses_non_private_existing_cache_before_git(tmp_path, monkeypatch):
    cache = tmp_path / "cache"
    (cache / ".git").mkdir(parents=True)
    cache.chmod(0o775)
    monkeypatch.setenv("FILMKIT_SHADER_SKILLS", str(cache))
    calls = []
    def fake_git(d, *args):
        calls.append(args)
        if args[0] == "rev-parse":
            raise subprocess.CalledProcessError(1, "git")
        return ""
    with patch.object(S, "git", side_effect=fake_git), patch.object(S, "tree", return_value=cache):
        with pytest.raises(SystemExit, match="writable by other users"):
            S.fetch()
    assert calls == []


def test_fetch_empty_and_interrupted_cache_without_network(tmp_path, monkeypatch):
    cache = tmp_path / "cache"
    monkeypatch.setenv("FILMKIT_SHADER_SKILLS", str(cache))
    calls = []
    def fake_git(d, *args):
        calls.append(args)
        if args[0] == "init":
            (d / ".git").mkdir()
        if args[0] == "rev-parse":
            raise subprocess.CalledProcessError(1, "git")
        return ""
    with patch.object(S, "git", side_effect=fake_git), patch.object(S, "tree", return_value=cache):
        assert S.fetch() == cache
        assert ("fetch", "-q", "--depth", "1", S.REPO, S.SHA) in calls
        assert ("-c", "core.hooksPath=/dev/null", "checkout", "-q", "--detach", "FETCH_HEAD") in calls
        calls.clear()
        assert S.fetch() == cache
        assert not any(c[0] == "init" for c in calls)


def test_generated_shader_compiles_and_draws_in_webgl(project):
    sys.path.insert(0, str(ROOT / "tests"))
    from pwskip import no_pw
    why = no_pw()
    if why:
        pytest.skip(why)
    film, _ = project
    build(project)
    (film / "shots").mkdir()
    (film / "manifest.json").write_text(json.dumps({"helpers": ["glsl"]}))
    (film / "timeline.json").write_text(json.dumps({"fps": 30, "w": 64, "h": 32, "duration": 1,
        "shots": [{"id": "s", "start": 0, "end": 1, "draw": "shots/s.js", "in": {"type": "cut"}}]}))
    (film / "shots/s.js").write_text("(() => { const s = FK.glsl('glsl/test.glsl'); "
        "FK.shot({id:'s', assets:[], draw(g,t){s.draw(g,t,{u:{uGreen:0.9}});}}); })();")
    out = film / "still.jpg"
    r = subprocess.run(["node", str(ROOT / "filmkit/canvas/render.js"), "--project", str(film),
                        "--still", str(out), "--t", "0.5"], capture_output=True, text=True, timeout=120)
    assert r.returncode == 0, r.stderr
    with Image.open(out) as im:
        left, right = im.convert("RGB").getpixel((2, 16)), im.convert("RGB").getpixel((61, 16))
    assert left[1] > 230 and right[0] - left[0] > 100


def test_listing_by_module_and_signatures():
    item = lambda k, n, m, sig="": SimpleNamespace(kind=k, name=n, module=m, signature=sig)
    lib = SimpleNamespace(modules={"common": "", "noise": ""}, items=[
        item("const", "PI", "common"), item("fn", "hash", "common", "float hash(vec2 p)"),
        item("fn", "fbm", "noise", "float fbm(vec2 p, int o)"), item("fn", "snoise", "noise"), item("fn", "snoise", "noise")])
    assert S.listing(lib) == ["common: hash", "noise: fbm snoise"]
    assert S.listing(lib, "noise") == ["float fbm(vec2 p, int o)", "snoise"]
    with pytest.raises(ValueError, match="unknown module: nope"):
        S.listing(lib, "nope")


def test_wrap_rejects_mainimage_prototype_without_body():
    with pytest.raises(ValueError, match="mainImage"):
        S.wrap("void mainImage(out vec4 c, in vec2 xy);\n")
