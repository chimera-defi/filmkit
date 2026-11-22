"""Headless-Chromium frame renderer. Optional dep: `pip install playwright && playwright install chromium`.
render(spec, assets, out_dir, fps, dur): assets {id: png path}; frames land in out_dir/f%05d.png (then ffmpeg -> clip)."""
import base64, pathlib
JS = pathlib.Path(__file__).with_name("lib.js").read_text()

def render(spec, assets, out_dir, fps=30, dur=1.0, frames=None):
    from playwright.sync_api import sync_playwright  # optional dependency
    out = pathlib.Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": spec["w"], "height": spec["h"]})
        pg.set_content(f'<body style="margin:0"><canvas id="c" width="{spec["w"]}" height="{spec["h"]}"></canvas>')
        pg.add_script_tag(content=JS)
        for k, f in assets.items():
            pg.evaluate("([k,u])=>new Promise(r=>{const i=new Image();i.onload=()=>{lib9.imgs[k]=i;r()};i.src=u})",
                        [k, "data:image/png;base64," + base64.b64encode(pathlib.Path(f).read_bytes()).decode()])
        for i in range(frames if frames is not None else round(fps * dur)):
            pg.evaluate("([s,t])=>lib9.frame(s,t)", [spec, i / fps])
            (out / f"f{i:05d}.png").write_bytes(base64.b64decode(pg.evaluate("document.getElementById('c').toDataURL('image/png')").split(",")[1]))
        b.close()
