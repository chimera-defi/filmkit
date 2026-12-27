"""Style packs (each a folder of JS helpers + Python build, see vox_map) and named looks (looks.json: `look: <name>` in a brief)."""
import json, pathlib

LOOKS = {k: v for k, v in json.loads(pathlib.Path(__file__).with_name("looks.json").read_text()).items() if not k.startswith("_")}
DEFAULT = "watercolour-anime"

def look(name=None):
    """The named look (style, sprite, grade, fx); no name -> the default; an unknown name -> None (the brief text is used as a style)."""
    if name is None: return LOOKS.get(DEFAULT)
    if not isinstance(name, str): return None
    return LOOKS.get(name.strip().lower() or DEFAULT)
