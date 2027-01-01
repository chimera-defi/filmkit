"""Google Gemini image provider via generativelanguage.googleapis.com generateContent."""
import base64, json, math, mimetypes, os, pathlib, re, uuid
import requests
from .gen import Provider, Refused, load_key

DEFAULT_COST = 0.04
ASPECTS = ("1:1", "2:3", "3:2", "3:4", "4:3", "4:5", "5:4", "9:16", "16:9", "21:9")


def _aspect(size):
    """Map '16:9' or '1024x1024' to a Gemini-supported aspectRatio string, or None."""
    if not size or not isinstance(size, str):
        return None
    s = size.strip()
    if s in ASPECTS:
        return s
    m = re.fullmatch(r"(\d+)\s*[xX:]\s*(\d+)", s)
    if not m:
        return None
    try:
        w, h = int(m[1]), int(m[2])
        if w <= 0 or h <= 0:
            return None
        g = math.gcd(w, h)
        red = f"{w // g}:{h // g}"
        if red in ASPECTS:
            return red
        return min(ASPECTS, key=lambda a: abs((w / h) - (int(a.split(":")[0]) / int(a.split(":")[1]))))
    except (ValueError, OverflowError):
        return None


def _load_prices():
    """Return {model: (cost, cost_note)} from models.json image rows."""
    db = json.loads(pathlib.Path(__file__).with_name("models.json").read_text())
    return {m["model"]: (m["cost"], m.get("cost_note", "")) for m in db.get("image", []) if m.get("cost") is not None}


def estimate_cost(model, usage=None, prices=None):
    """Return (usd_cost, note) for a Gemini image call; unknown prices default to 0.04 ('estimate')."""
    table = _load_prices() if prices is None else prices
    cost, note = table.get(model, (DEFAULT_COST, "estimate"))
    return float(cost), ("estimate" if note == "estimate" else "")


class Gemini(Provider):
    """Synchronous Gemini generateContent image client wrapped onto Provider submit/poll."""

    name = "gemini"
    base = os.environ.get("GEMINI_BASE_URL", "https://generativelanguage.googleapis.com")
    default_image = "gemini-3.1-flash-image"
    sync = True

    def __init__(self, base=None):
        self._k = load_key(self.name)
        if base:
            self.base = base
        self.h = {"x-goog-api-key": self._k, "Content-Type": "application/json"}
        self._cache = {}
        self.last_status = None

    def _red(self, text):
        return text.replace(self._k, "[REDACTED]") if self._k else text

    def submit_image(self, model, prompt, refs, size):
        if not isinstance(model, str) or not re.fullmatch(r"[A-Za-z0-9._-]+", model):
            raise Refused("gemini: invalid model name: " + self._red(str(model))[:120])
        parts = []
        for p in refs or ():
            name = str(p)[:120]
            try:
                path = pathlib.Path(p)
                name = path.name
                raw = path.read_bytes()
            except (OSError, TypeError) as e:
                raise Refused(f"gemini: cannot read reference {name}: {getattr(e, 'strerror', None) or e}") from e
            mime = mimetypes.guess_type(path.name)[0] or "image/png"
            parts.append({"inlineData": {"mimeType": mime, "data": base64.b64encode(raw).decode()}})
        parts.append({"text": prompt})
        gen_cfg = {"responseModalities": ["IMAGE"]}
        ar = _aspect(size)
        if ar:
            gen_cfg["imageConfig"] = {"aspectRatio": ar}
        url = f"{self.base.rstrip('/')}/v1beta/models/{model}:generateContent"
        resp = requests.post(url, headers=self.h, json={"contents": [{"parts": parts}], "generationConfig": gen_cfg}, timeout=180)
        self.last_status = resp.status_code
        if 400 <= resp.status_code < 500:
            raise Refused(f"submit refused: HTTP {resp.status_code} " + self._red(resp.text)[:500])
        if resp.status_code >= 500:
            raise RuntimeError(f"gemini HTTP {resp.status_code}: " + self._red(resp.text)[:500])
        r = resp.json()
        b64, mime = self._extract_image(r)
        if not b64:
            raise Refused("gemini returned no image: " + self._red(str(r))[:300])
        if not isinstance(mime, str) or not mime.lower().startswith("image/"):
            raise RuntimeError("gemini returned a non-image media type: " + self._red(str(mime))[:120])
        if not isinstance(b64, str):
            raise RuntimeError("gemini returned an unreadable image payload")
        try:
            raw = base64.b64decode("".join(b64.split()), validate=True)
        except (ValueError, TypeError):
            raise RuntimeError("gemini returned an unreadable image payload")
        if not raw:
            raise RuntimeError("gemini returned an empty image")
        cost, note = estimate_cost(model, r.get("usageMetadata"))
        tid = f"gem-{uuid.uuid4().hex[:12]}"
        self._cache[tid] = (f"data:{mime};base64,{base64.b64encode(raw).decode()}", cost, note)
        return tid

    @staticmethod
    def _extract_image(reply):
        for cand in reply.get("candidates") or ():
            for part in (cand.get("content") or {}).get("parts") or ():
                inline = part.get("inlineData") or part.get("inline_data")
                if isinstance(inline, dict) and inline.get("data"):
                    return inline["data"], inline.get("mimeType") or inline.get("mime_type") or "image/png"
        return None, None

    def submit_video(self, model, prompt, image, seconds):
        raise Refused("gemini: video generation is not supported")

    def poll(self, tid):
        item = self._cache.get(tid)
        return ("done", item[0], item[1]) if item else ("failed", None, None)

    def note(self, tid):
        item = self._cache.get(tid)
        return item[2] if item else ""
