from __future__ import annotations

import argparse
import base64
import hashlib
import json
import os
import random
import re
import time
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import parse_qs, urlencode

import requests

UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/145.0.0.0 Safari/537.36"
)
SITE = "https://aistudio.tencent.ai"
CAPTCHA_HOST = "https://sg.captcha.qcloud.com"
# 验证码 appid 不再硬编码。跑之前设环境变量 HY_CAPTCHA_APPID，
# 或者在本目录 config.json 里填 "captcha_appid"。
CAPTCHA_APPID = os.environ.get("HY_CAPTCHA_APPID", "").strip()


def require_appid(appid: str = "") -> str:
    """取 appid：显式参数 > 环境变量 > config.json；都没有就明确报错，不发空 aid 的请求。"""
    v = str(appid or CAPTCHA_APPID or "").strip()
    if not v:
        try:
            cfg = json.loads((Path(__file__).resolve().parent / "config.json").read_text(encoding="utf-8"))
            v = str(cfg.get("captcha_appid") or "").strip()
        except Exception:
            v = ""
    if not v:
        raise SystemExit("缺少验证码 appid：设置环境变量 HY_CAPTCHA_APPID，或在本目录 config.json 里填 captcha_appid")
    return v


CAPTCHA_SCRIPT = "https://global.captcha.gtimg.com/TCaptcha-global.js"
CAPTCHA_SCRIPTS = (
    CAPTCHA_SCRIPT,
    "https://sg.captcha.qcloud.com/TCaptcha.js",
)
SCRIPT_DIR = Path(__file__).resolve().parent
OUT_ROOT = SCRIPT_DIR / "runs_captcha_protocol"

_LOG_FN = None

FIND_SLIDER_JS = """() => {
  const box = (sel) => {
    const el = document.querySelector(sel);
    if (!el) return null;
    const r = el.getBoundingClientRect();
    if (r.width < 5 || r.height < 5) return null;
    return {x:r.x,y:r.y,w:r.width,h:r.height,cls:String(el.className||''),id:el.id||''};
  };
  const captcha = !!document.querySelector('.tc-captcha, #tcWrap, #slideBg, .tc-slider-normal');
  const handle = box('.tc-slider-normal') || box('#tcaptcha_drag_thumb') || box('#tcaptcha_drag_button') || box('.tc-slider-ie') || box('.tc-drag-button');
  const bg = box('#slideBg') || box('.tc-bg-img') || box('#slideBgWrap') || box('.tc-imgarea');
  const piece = box('.tc-fg-item');
  return {handle, bg, piece, captcha, href: String(location.href || '')};
}"""


SHOW_CAPTCHA_JS = """async ({appid, scriptUrl}) => {
  window.__RES = null;
  window.__DONE = false;
  await new Promise((resolve, reject) => {
    if (typeof window.TencentCaptcha === 'function') return resolve();
    const s = document.createElement('script');
    s.src = scriptUrl;
    s.onload = () => resolve();
    s.onerror = () => reject(new Error('TCaptcha load fail ' + scriptUrl));
    document.head.appendChild(s);
  });
  if (window.__CAP && typeof window.__CAP.destroy === 'function') {
    try { window.__CAP.destroy(); } catch (e) {}
  }
  const c = new window.TencentCaptcha(String(appid), (res) => {
    window.__RES = res;
    if (res && res.ticket && String(res.ticket).indexOf('trerror') !== 0 && res.randstr) {
      window.__DONE = true;
    }
  });
  window.__CAP = c;
  c.show();
}"""


def set_logger(fn) -> None:
    global _LOG_FN
    _LOG_FN = fn


def log(msg: str) -> None:
    if _LOG_FN:
        try:
            _LOG_FN(msg)
            return
        except Exception:
            pass
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def proxies_dict(proxy: Optional[str]) -> Optional[dict]:
    if not proxy:
        return None
    return {"http": proxy, "https": proxy}


def is_valid_ticket(ticket: str) -> bool:
    t = (ticket or "").strip()
    if not t or t.startswith("trerror") or len(t) < 40:
        return False
    return t.startswith("t03") or t.startswith("tr") or t.startswith("t0")


def now_stamp() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


@dataclass
class RiskContext:
    user_agent: str = UA
    languages: str = "zh-CN,zh;q=0.9,en;q=0.8"
    timezone: str = "Asia/Shanghai"
    platform: str = "Win32"
    exit_ip: str = ""
    notes: List[str] = field(default_factory=list)


@dataclass
class ProtocolTicket:
    ok: bool = False
    ticket: str = ""
    randstr: str = ""
    appid: str = CAPTCHA_APPID
    aid_encrypted: str = ""
    aid_encrypted_type: str = "cbc"
    sess: str = ""
    ans: str = ""
    pow_answer: str = ""
    collect_len: int = 0
    via: str = ""
    risk: Dict[str, Any] = field(default_factory=dict)
    evidence_dir: str = ""
    error: str = ""
    raw: Dict[str, Any] = field(default_factory=dict)


class HttpSession:
    def __init__(self, proxy: Optional[str] = None):
        self.proxy = proxy or ""
        self.px = proxies_dict(proxy)
        self.s = requests.Session()
        self.s.headers.update(
            {
                "User-Agent": UA,
                "Accept": "*/*",
                "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
            }
        )

    def get(self, url: str, **kw) -> requests.Response:
        kw.setdefault("proxies", self.px)
        kw.setdefault("timeout", 30)
        return self.s.get(url, **kw)

    def post(self, url: str, **kw) -> requests.Response:
        kw.setdefault("proxies", self.px)
        kw.setdefault("timeout", 40)
        return self.s.post(url, **kw)


def b64_ua(ua: str = UA) -> str:
    return base64.b64encode(ua.encode("utf-8")).decode("ascii")


def parse_jsonp(text: str) -> dict:
    text = (text or "").strip()
    if not text:
        return {}
    if text[0] in "{[":
        return json.loads(text)
    i1, i2 = text.find("{"), text.rfind("}")
    if i1 >= 0 and i2 > i1:
        return json.loads(text[i1 : i2 + 1])
    raise ValueError("not json/jsonp")


def prehandle(http: HttpSession, appid: str, aid_encrypted: str, out_dir: Path) -> dict:

    cb = "_aq_" + str(random.randint(100000, 999999))
    params = {
        "aid": appid,
        "protocol": "https",
        "accver": "1",
        "showtype": "popup",
        "ua": b64_ua(),
        "noheader": "1",
        "fb": "0",
        "aged": "0",
        "enableAged": "0",
        "enableDarkMode": "0",
        "grayscale": "1",
        "dyeid": "0",
        "clientype": "2",
        "userLanguage": "zh-cn",
        "lang": "zh-cn",
        "entry_url": SITE + "/",
        "elder_captcha": "0",
        "js": "/tcaptcha-frame.c67d254a.js",
        "support_media": "1",
        "wb": "1",
        "subsid": "1",
        "callback": cb,
        "sess": "",
    }
    if aid_encrypted:
        params["aidEncrypted"] = aid_encrypted
    url = f"{CAPTCHA_HOST}/cap_union_prehandle?{urlencode(params)}"
    r = http.get(url, headers={"Referer": SITE + "/"})
    r.raise_for_status()
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "prehandle_raw.txt").write_text(r.text[:200000], encoding="utf-8")
    data = parse_jsonp(r.text)
    (out_dir / "prehandle.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return data


def extract_show(pre: dict) -> Tuple[dict, dict]:
    data = pre.get("data") or {}
    comm = data.get("comm_captcha_cfg") or {}
    show = data.get("dyn_show_info") or {}
    return comm, show


def solve_pow(prefix: str, target_md5: str, max_iter: int = 5_000_000) -> Tuple[str, int]:
    t0 = time.time()
    prefix = prefix or ""
    target = (target_md5 or "").lower()
    for i in range(max_iter):
        s = f"{prefix}{i}"
        if hashlib.md5(s.encode("utf-8")).hexdigest() == target:
            ms = int((time.time() - t0) * 1000)
            return f"{prefix}#{i}" if "#" not in prefix else f"{prefix}{i}", max(ms, 1)
        s2 = f"{prefix}{i}" if prefix.endswith("#") else f"{prefix}#{i}"
        if hashlib.md5(s2.encode("utf-8")).hexdigest() == target:
            ms = int((time.time() - t0) * 1000)
            return s2 if "#" in s2 else f"{prefix}#{i}", max(ms, 1)
    raise RuntimeError("pow not found")


def download_image(http: HttpSession, path_or_url: str) -> bytes:
    url = path_or_url if path_or_url.startswith("http") else CAPTCHA_HOST + path_or_url
    r = http.get(url, headers={"Referer": SITE + "/"})
    r.raise_for_status()
    return r.content


def estimate_gap_from_show(http: HttpSession, show: dict, out_dir: Path) -> Tuple[int, int, str]:
    import cv2
    import numpy as np
    from PIL import Image

    bg_url = (show.get("bg_elem_cfg") or {}).get("img_url") or ""
    sprite_url = show.get("sprite_url") or ""
    fg = None
    for item in show.get("fg_elem_list") or []:
        if item.get("id") == 1 and item.get("sprite_pos") and item.get("size_2d"):
            fg = item
            break
    if not (bg_url and sprite_url and fg):
        raise RuntimeError("show missing bg/sprite/fg")

    bg_img = Image.open(BytesIO(download_image(http, bg_url))).convert("RGB")
    sprite = Image.open(BytesIO(download_image(http, sprite_url))).convert("RGBA")
    sx, sy = fg["sprite_pos"]
    sw, sh = fg["size_2d"]
    init_x = int(fg.get("init_pos", [50, 0])[0])
    init_y = int(fg.get("init_pos", [50, 0])[1])
    piece = sprite.crop((sx, sy, sx + sw, sy + sh))
    alpha = np.array(piece.getchannel("A"))
    mask = (alpha > 20).astype("uint8") * 255
    bg_gray = np.array(bg_img.convert("L"))
    piece_gray = np.array(piece.convert("L"))
    bg_edges = cv2.Canny(bg_gray, 50, 150)
    piece_edges = cv2.Canny(piece_gray, 50, 150)
    mask_edges = cv2.Canny(mask, 50, 150)
    tmpl = cv2.bitwise_or(piece_edges, mask_edges)
    res = cv2.matchTemplate(bg_edges, tmpl, cv2.TM_CCOEFF_NORMED, mask=mask)
    best = None
    for yy in range(res.shape[0]):
        for xx in range(res.shape[1]):
            if xx < 70 or abs(xx - init_x) < 80:
                continue
            v = float(res[yy, xx])
            if not np.isfinite(v):
                continue
            if best is None or v > best[0]:
                best = (v, xx, yy)
    if not best:
        raise RuntimeError("gap match failed")
    score, best_x, best_y = best
    ans = json.dumps(
        [{"elem_id": 1, "type": "DynAnswerType_POS", "data": f"{best_x},{init_y}"}],
        separators=(",", ":"),
    )
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "gap_match.json").write_text(
        json.dumps(
            {"score": score, "x": best_x, "y": best_y, "init": [init_x, init_y], "ans": ans},
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    try:
        mark = np.array(bg_img)
        cv2.rectangle(mark, (best_x, init_y), (best_x + sw, init_y + sh), (0, 0, 255), 2)
        cv2.imwrite(str(out_dir / "gap_match.png"), cv2.cvtColor(mark, cv2.COLOR_RGB2BGR))
    except Exception:
        pass
    return best_x, init_y, ans


def build_collect_placeholder(sess: str, ans: str) -> Tuple[str, str]:
    seed = f"{sess[:32]}|{ans}|{time.time()}|{random.random()}".encode("utf-8")
    raw = hashlib.sha512(seed).digest() + os.urandom(700)
    collect = base64.b64encode(raw).decode("ascii")
    eks = base64.b64encode(hashlib.sha256(seed).digest() + os.urandom(100)).decode("ascii")
    return collect, eks


def pure_http_verify(
    http: HttpSession,
    pre: dict,
    ans: str,
    pow_answer: str,
    pow_ms: int,
    out_dir: Path,
    collect: str = "",
    eks: str = "",
) -> dict:
    sess = str(pre.get("sess") or "")
    if not collect or not eks:
        collect, eks = build_collect_placeholder(sess, ans)
    form = {
        "collect": collect,
        "tlg": str(len(collect)),
        "eks": eks,
        "sess": sess,
        "ans": ans,
        "pow_answer": pow_answer,
        "pow_calc_time": str(max(int(pow_ms), 1)),
    }
    r = http.post(
        f"{CAPTCHA_HOST}/cap_union_new_verify",
        data=form,
        headers={
            "Content-Type": "application/x-www-form-urlencoded",
            "Origin": CAPTCHA_HOST,
            "Referer": f"{SITE}/",
            "User-Agent": UA,
        },
    )
    try:
        body = r.json()
    except Exception:
        body = {"raw": r.text[:500], "status": r.status_code}
    meta = {k: (len(str(v)) if k in {"collect", "eks", "sess"} else v) for k, v in form.items()}
    (out_dir / "pure_http_verify.json").write_text(
        json.dumps({"form_meta": meta, "body": body}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return body if isinstance(body, dict) else {"raw": body}


def _ingest_verify_body(body: str, got: dict) -> None:
    if not body:
        return
    try:
        d = json.loads(body)
    except Exception:
        return
    got["verify_n"] = int(got.get("verify_n") or 0) + 1
    got["last_error"] = str(d.get("errorCode") or "")
    t = str(d.get("ticket") or "")
    if is_valid_ticket(t) and str(d.get("errorCode")) in {"0", "0.0", ""}:
        got["ticket"] = t
        got["randstr"] = str(d.get("randstr") or "")
        log(f"[Proto] VERIFY OK ticket_len={len(t)} randstr={got['randstr']}")
        return
    log(f"[Proto] VERIFY fail errorCode={got['last_error']}")


def _ingest_collect_post(post: str, result: ProtocolTicket, got: dict) -> None:
    if not post or "collect=" not in post:
        return
    try:
        form = {k: v[0] for k, v in parse_qs(post, keep_blank_values=True).items()}
        got["collect_len"] = len(form.get("collect") or "")
        result.sess = form.get("sess") or result.sess
        result.ans = form.get("ans") or result.ans
        result.pow_answer = form.get("pow_answer") or result.pow_answer
        result.collect_len = got["collect_len"]
        ans = form.get("ans") or ""
        if ans:
            log(f"[Proto] collect ans={ans[:120]} tlg={got['collect_len']}")
    except Exception:
        pass


def _watch_url(url: str) -> bool:
    keys = (
        "cap_union", "tdc.js", "TCaptcha", "TJCaptcha", "verify",
        "prehandle", "getsig", "getcapbysig", "gtimg.com",
    )
    return any(k in url for k in keys)


def _best_gap_on_res(res, init_x: int, init_y: int, y_pad: int = 18):
    import numpy as np

    h, w = res.shape[:2]
    y0 = max(0, init_y - y_pad)
    y1 = min(h, init_y + y_pad + 1)
    best = None
    for yy in range(y0, y1):
        row = res[yy]
        for xx in range(w):
            if xx < 70 or abs(xx - init_x) < 80:
                continue
            v = float(row[xx])
            if np.isfinite(v) and (best is None or v > best[0]):
                best = (v, int(xx), int(yy))
    return best


def _match_gap_methods(bg_gray, piece_gray, mask, init_x: int, init_y: int) -> dict:

    import cv2

    out = {}
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3))
    shape = cv2.morphologyEx(mask, cv2.MORPH_GRADIENT, kernel)
    if cv2.countNonZero(shape) < 30:
        shape = cv2.Canny(mask, 40, 120)

    try:
        res = cv2.matchTemplate(bg_gray, piece_gray, cv2.TM_CCOEFF_NORMED, mask=mask)
        out["texture"] = _best_gap_on_res(res, init_x, init_y)
    except Exception:
        out["texture"] = None

    try:
        bg_edges = cv2.Canny(cv2.GaussianBlur(bg_gray, (3, 3), 0), 60, 180)
        res = cv2.matchTemplate(bg_edges, shape, cv2.TM_CCOEFF_NORMED)
        out["shape"] = _best_gap_on_res(res, init_x, init_y)
    except Exception:
        out["shape"] = None

    try:

        hat = cv2.morphologyEx(
            bg_gray,
            cv2.MORPH_BLACKHAT,
            cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11)),
        )
        hat = cv2.normalize(hat, None, 0, 255, cv2.NORM_MINMAX)
        res = cv2.matchTemplate(hat, mask, cv2.TM_CCOEFF_NORMED)
        out["hole"] = _best_gap_on_res(res, init_x, init_y)
    except Exception:
        out["hole"] = None

    try:

        sharp = cv2.Canny(bg_gray, 100, 255)
        res = cv2.matchTemplate(sharp, shape, cv2.TM_CCOEFF_NORMED)
        out["sharp"] = _best_gap_on_res(res, init_x, init_y)
    except Exception:
        out["sharp"] = None

    return out


def _pick_gap(methods: dict):

    shape = methods.get("shape")
    sharp = methods.get("sharp")
    hole = methods.get("hole")
    texture = methods.get("texture")
    cluster = [(n, h) for n, h in (("shape", shape), ("sharp", sharp)) if h and h[0] > 0.12]
    if len(cluster) >= 2 and abs(cluster[0][1][1] - cluster[1][1][1]) <= 8:
        return max(cluster, key=lambda it: it[1][0])
    if cluster:
        if hole and hole[0] > 0.12 and any(abs(hole[1] - h[1][1]) <= 8 for _, h in cluster):
            return max(cluster + [("hole", hole)], key=lambda it: it[1][0])
        return max(cluster, key=lambda it: it[1][0])
    if hole and hole[0] > 0.12:
        return "hole", hole
    if texture:
        return "texture", texture
    return None, None


def _shape_peaks(bg_gray, mask, init_x: int, init_y: int, min_score: float = 0.10):
    import cv2

    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3))
    shape = cv2.morphologyEx(mask, cv2.MORPH_GRADIENT, kernel)
    if cv2.countNonZero(shape) < 30:
        shape = cv2.Canny(mask, 40, 120)
    bg_edges = cv2.Canny(cv2.GaussianBlur(bg_gray, (3, 3), 0), 50, 150)
    res = cv2.matchTemplate(bg_edges, shape, cv2.TM_CCOEFF_NORMED)
    y0 = max(0, init_y - 20)
    y1 = min(res.shape[0], init_y + 21)
    pts = []
    for yy in range(y0, y1):
        for xx in range(res.shape[1]):
            if xx < 80 or abs(xx - init_x) < 80:
                continue
            v = float(res[yy, xx])
            if v >= min_score:
                pts.append((v, int(xx), int(yy)))
    pts.sort(reverse=True)
    kept = []
    for v, x, y in pts:
        if any(abs(x - kx) < 28 for _, kx, _ in kept):
            continue
        kept.append((v, x, y))
        if len(kept) >= 6:
            break
    return kept


def _pick_from_peaks(peaks: list):

    if not peaks:
        return None
    best = peaks[0][0]
    good = [p for p in peaks if p[0] >= max(0.12, best * 0.72)]
    if len(good) >= 2:
        return max(good, key=lambda p: p[1])
    return peaks[0]
    methods = _match_gap_methods(bg_gray, piece_gray, mask, init_x, init_y)
    _name, hit = _pick_gap(methods)
    return hit


def _display_scale(bg: Optional[dict], img_w: int) -> float:
    img_w = max(1, int(img_w))
    disp_w = float(bg.get("w") or 0) if bg else 0.0
    if 160 <= disp_w <= img_w * 1.2:
        return disp_w / float(img_w)
    return 1.0 if img_w <= 420 else 0.5


def _pil_png(img) -> bytes:
    buf = BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def _max_drag_px(fg: dict, img_w: int, piece_w: int, scale: float) -> int:
    limit = str((fg.get("move_cfg") or {}).get("track_limit") or "")
    m = re.search(r"x\s*<=\s*(\d+)", limit)
    init_x = int((fg.get("init_pos") or [50, 0])[0])
    max_x = int(m.group(1)) if m else max(init_x + 80, img_w - piece_w)
    return max(80, int(round((max_x - init_x) * scale)) + 8)


def distance_from_events(
    events: List[dict],
    bg: Optional[dict],
    out_dir: Path,
    attempt: int,
    proxy: Optional[str],
) -> dict:
    import cv2
    import numpy as np
    from PIL import Image

    body = ""
    for e in reversed(events):
        u = e.get("url") or ""
        b = e.get("body") or ""
        hit = (
            "cap_union_new_getsig" in u
            or "cap_union_new_getcapbysig" in u
            or "cap_union_prehandle" in u
        )
        if hit and b and ("bg_elem_cfg" in b or "sprite_url" in b):
            if b.lstrip().startswith("_aq_") or "({" in b[:40]:
                i1, i2 = b.find("{"), b.rfind("}")
                body = b[i1 : i2 + 1] if i1 >= 0 and i2 > i1 else b
            else:
                body = b
            break
    if not body:
        return {}
    cfg = json.loads(body)
    data = cfg.get("data") or {}
    show = (
        data.get("dyn_show_info")
        if isinstance(data, dict) and "dyn_show_info" in data
        else (data if isinstance(data, dict) else {})
    )
    bg_url = (show.get("bg_elem_cfg") or {}).get("img_url")
    sprite_url = show.get("sprite_url")
    fg = None
    for item in show.get("fg_elem_list") or []:
        if item.get("id") == 1 and item.get("sprite_pos") and item.get("size_2d"):
            fg = item
            break
    if not (bg_url and sprite_url and fg):
        return {}
    px = proxies_dict(proxy)
    headers = {"User-Agent": UA, "Referer": SITE + "/"}
    bg_full = bg_url if str(bg_url).startswith("http") else CAPTCHA_HOST + bg_url
    sp_full = sprite_url if str(sprite_url).startswith("http") else CAPTCHA_HOST + sprite_url
    try:
        bg_img = Image.open(BytesIO(requests.get(bg_full, headers=headers, proxies=px, timeout=15).content)).convert("RGB")
        sprite = Image.open(BytesIO(requests.get(sp_full, headers=headers, proxies=px, timeout=15).content)).convert("RGBA")
    except Exception as e:
        log(f"[Proto] gap image: {e}")
        return {}
    sx, sy = fg["sprite_pos"]
    sw, sh = fg["size_2d"]
    init_x = int(fg.get("init_pos", [50, 0])[0])
    init_y = int(fg.get("init_pos", [50, 0])[1])
    piece = sprite.crop((sx, sy, sx + sw, sy + sh))
    alpha = np.array(piece.getchannel("A"))
    mask = (alpha > 20).astype("uint8") * 255
    bg_gray = np.array(bg_img.convert("L"))
    piece_gray = np.array(piece.convert("L"))
    methods = _match_gap_methods(bg_gray, piece_gray, mask, init_x, init_y)
    peaks = _shape_peaks(bg_gray, mask, init_x, init_y)
    peak = _pick_from_peaks(peaks)
    best_name, best = _pick_gap(methods)
    if peak:
        if len([p for p in peaks if p[0] >= max(0.12, peaks[0][0] * 0.72)]) >= 2:
            best_name, best = "shape-right", peak
        elif not best:
            best_name, best = "shape", peak
    if not best:
        return {}
    scale = _display_scale(bg, bg_img.width)
    dist = int(round((best[1] - init_x) * scale))
    max_dist = _max_drag_px(fg, bg_img.width, sw, scale)
    out_dir.mkdir(parents=True, exist_ok=True)
    rec = {
        "dist": dist,
        "method": best_name,
        "best": best,
        "best_x": best[1],
        "scale": scale,
        "init": [init_x, init_y],
        "init_x": init_x,
        "img": [bg_img.width, bg_img.height],
        "disp_w": (bg or {}).get("w"),
        "max_dist": max_dist,
        "score": best[0],
        "raw_dist": dist,
        "methods": {k: (list(v) if v else None) for k, v in methods.items()},
        "peaks": [list(p) for p in peaks],
    }
    (out_dir / f"gap_{attempt}.json").write_text(
        json.dumps(rec, indent=2), encoding="utf-8"
    )
    try:
        (out_dir / f"bg_{attempt}.png").write_bytes(_pil_png(bg_img))
        (out_dir / f"piece_{attempt}.png").write_bytes(_pil_png(piece))
    except Exception:
        pass
    try:
        mark = np.array(bg_img)
        colors = {
            "texture": (255, 0, 0),
            "shape": (0, 255, 0),
            "hole": (0, 220, 255),
            "sharp": (255, 0, 255),
        }
        for name, hit in methods.items():
            if not hit:
                continue
            c = colors.get(name, (180, 180, 180))
            thick = 3 if name == best_name else 1
            cv2.rectangle(mark, (hit[1], init_y), (hit[1] + sw, init_y + sh), c, thick)
            cv2.putText(mark, f"{name}:{hit[0]:.2f}", (hit[1], max(18, init_y - 6)), cv2.FONT_HERSHEY_SIMPLEX, 0.45, c, 1, cv2.LINE_AA)
        ok, buf = cv2.imencode(".png", cv2.cvtColor(mark, cv2.COLOR_RGB2BGR))
        if ok:
            (out_dir / f"gap_{attempt}.png").write_bytes(buf.tobytes())
    except Exception:
        pass
    log(
        f"[Proto] gap method={best_name} x={best[1]} score={best[0]:.3f} dist={dist} "
        f"peaks={[(round(p[0], 3), p[1]) for p in peaks[:4]]}"
    )
    if best[0] < 0.18:
        log(f"[Proto] gap score too low {best[0]:.3f}")
        rec["dist"] = 0
        return rec
    if not (40 <= dist <= max_dist):
        log(f"[Proto] gap dist {dist} out of 40..{max_dist} scale={scale:.3f}")
        rec["dist"] = 0
        return rec
    rec["dist"] = dist
    return rec


def physics_drag_sync(page, sx: float, sy: float, ex: float, ey: float) -> None:

    total = ex - sx
    if total <= 1:
        return
    n = max(22, min(42, int(abs(total) / 5) + 18))
    page.mouse.move(sx, sy)
    page.wait_for_timeout(random.randint(70, 140))
    page.mouse.down()
    page.wait_for_timeout(random.randint(40, 80))
    for i in range(1, n + 1):
        t = i / n
        eased = 1.0 - (1.0 - t) ** 3
        nx = sx + total * eased
        if nx > ex:
            nx = ex
        page.mouse.move(nx, sy + random.uniform(-0.5, 0.5))
        page.wait_for_timeout(random.randint(8, 15))
    page.mouse.move(ex, ey)
    page.wait_for_timeout(random.randint(140, 220))
    page.mouse.up()


def _loc_box(locator):
    try:
        if locator.count() < 1:
            return None
        b = locator.first.bounding_box()
        if not b or b["width"] < 5 or b["height"] < 5:
            return None
        return {"x": b["x"], "y": b["y"], "w": b["width"], "h": b["height"]}
    except Exception:
        return None


def _is_captcha_frame(frame, page) -> bool:
    if frame == page.main_frame:
        return False
    blob = f"{frame.url or ''} {frame.name or ''}".lower()
    hints = (
        "captcha.gtimg.com",
        "captcha.qcloud.com",
        "t.captcha.qq.com",
        "captcha.qq.com",
        "drag_ele",
        "tcaptcha",
    )
    if any(h in blob for h in hints):
        return True
    try:
        return bool(
            frame.evaluate("() => !!document.querySelector('.tc-captcha,#tcWrap,#slideBg,.tc-slider-normal')")
        )
    except Exception:
        return False


def _wait_captcha_frame(page, timeout_ms: int = 22000):
    t0 = time.time()
    last = "no captcha iframe"
    while (time.time() - t0) * 1000 < timeout_ms:
        rows = []
        for fr in page.frames:
            rows.append(f"{fr.name!r}:{(fr.url or '')[:90]}")
            if not _is_captcha_frame(fr, page):
                continue
            try:
                fr.wait_for_selector("#slideBg, .tc-bg-img, .tc-slider-normal, .tc-captcha", timeout=2500)
            except Exception as e:
                last = f"{(fr.url or '')[:90]} {e}"
                continue
            try:
                fr.wait_for_selector(".tc-cover.tc-loading", state="hidden", timeout=2500)
            except Exception:
                pass
            try:
                fr.wait_for_selector(".tc-slider-normal, #tcaptcha_drag_thumb, .tc-slider-ie", timeout=4000)
            except Exception as e:
                last = f"slider {(fr.url or '')[:90]} {e}"
            return fr
        last = "frames=" + " | ".join(rows)
        page.wait_for_timeout(300)
    log(f"[Proto] iframe dump {last[:400]}")
    raise RuntimeError(last[:240])


def _refresh_captcha(frame) -> None:
    if frame is None:
        return
    for sel in (".refreshButton button", ".tc-refresh-icon", "#embedRefreshButton"):
        try:
            loc = frame.locator(sel)
            if loc.count() < 1:
                continue
            loc.first.click(timeout=1500)
            log("[Proto] refresh captcha")
            frame.wait_for_timeout(1400)
            return
        except Exception:
            continue


def _fg_piece_box(frame):
    try:
        loc = frame.locator(".tc-fg-item")
        n = loc.count()
    except Exception:
        return None
    for i in range(n):
        try:
            b = loc.nth(i).bounding_box()
        except Exception:
            continue
        if not b:
            continue
        if 40 <= b["width"] <= 96 and 40 <= b["height"] <= 96:
            return {"x": b["x"], "y": b["y"], "w": b["width"], "h": b["height"]}
    return None


def _slider_moved(handle: Optional[dict], bg: Optional[dict]) -> bool:
    if not handle or not bg:
        return False
    return float(handle["x"]) > float(bg["x"]) + 70


def _find_slider(page):
    frame = None
    for fr in page.frames:
        if _is_captcha_frame(fr, page):
            frame = fr
            break
    if frame is None:
        return None, None, None, None
    handle = (
        _loc_box(frame.locator(".tc-slider-normal"))
        or _loc_box(frame.locator("#tcaptcha_drag_thumb"))
        or _loc_box(frame.locator("#tcaptcha_drag_button"))
        or _loc_box(frame.locator(".tc-slider-ie"))
    )
    bg = (
        _loc_box(frame.locator("#slideBg"))
        or _loc_box(frame.locator(".tc-bg-img"))
        or _loc_box(frame.locator("#slideBgWrap"))
    )
    piece = _fg_piece_box(frame)
    if not handle:
        try:
            info = frame.evaluate(FIND_SLIDER_JS)
        except Exception:
            info = None
        if info and info.get("captcha") and info.get("handle"):
            handle = info.get("handle")
            bg = info.get("bg") or bg
            piece = info.get("piece") or piece
            try:
                box = frame.frame_element().bounding_box()
                if box:
                    for obj in (handle, bg, piece):
                        if obj:
                            obj["x"] += box["x"]
                            obj["y"] += box["y"]
            except Exception:
                pass
    return handle, bg, piece, frame


def _take_callback(page, got: dict) -> bool:
    try:
        cb = page.evaluate("() => window.__RES")
    except Exception:
        cb = None
    if isinstance(cb, dict):
        t = str(cb.get("ticket") or "")
        if is_valid_ticket(t) and cb.get("ret") in (0, "0", None):
            got["ticket"] = t
            got["randstr"] = str(cb.get("randstr") or "")
            return True
    return is_valid_ticket(got.get("ticket") or "")


def _show_captcha(page, appid: str) -> str:
    last = ""
    for script_url in CAPTCHA_SCRIPTS:
        last = script_url
        try:
            page.evaluate(SHOW_CAPTCHA_JS, {"appid": appid, "scriptUrl": script_url})
            log(f"[Proto] TCaptcha loaded {script_url}")
            return script_url
        except Exception as e:
            log(f"[Proto] script fail {script_url}: {e}")
    raise RuntimeError(f"TCaptcha scripts all failed, last={last}")


def solve_on_page_sync(
    page,
    out_dir: Path,
    attempts: int = 12,
    proxy: Optional[str] = None,
    appid: str = CAPTCHA_APPID,
) -> ProtocolTicket:

    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    result = ProtocolTicket(appid=str(appid), evidence_dir=str(out_dir), via="page_official")
    got = {"ticket": "", "randstr": "", "collect_len": 0}
    events: List[dict] = []

    def on_response(resp):
        url = resp.url
        if not _watch_url(url):
            return
        body = ""
        post = ""
        try:
            body = resp.text()
        except Exception:
            pass
        try:
            post = resp.request.post_data or ""
        except Exception:
            pass
        events.append(
            {
                "url": url,
                "status": resp.status,
                "method": resp.request.method,
                "postData": post[:30000],
                "body": body[:80000],
            }
        )
        if "cap_union_new_verify" in url:
            log(f"[Proto] verify http={resp.status} {(body or '')[:180]}")
            _ingest_verify_body(body, got)
        _ingest_collect_post(post, result, got)

    page.on("response", on_response)
    cb = None
    try:
        _show_captcha(page, str(appid))
        cap_frame = None
        try:
            cap_frame = _wait_captcha_frame(page)
            log(f"[Proto] iframe {(cap_frame.url or '')[:140]}")
        except Exception as e:
            log(f"[Proto] iframe wait: {e}")
            page.wait_for_timeout(2500)
        for attempt in range(1, attempts + 1):
            if _take_callback(page, got):
                break
            handle, bg, piece, cap_frame = _find_slider(page)
            if handle and _slider_moved(handle, bg):
                log("[Proto] handle not at origin, refresh")
                _refresh_captcha(cap_frame)
                page.wait_for_timeout(1600)
                handle, bg, piece, cap_frame = _find_slider(page)
            if not handle:
                log(f"[Proto] attempt {attempt}: no captcha handle")
                page.wait_for_timeout(900)
                continue
            try:
                page.wait_for_timeout(400)
                shot = out_dir / f"widget_{attempt}.png"
                if cap_frame:
                    cap_frame.locator("#slideBg, .tc-bg-img, .tc-captcha").first.screenshot(path=str(shot), timeout=4000)
                else:
                    page.screenshot(path=str(shot))
            except Exception:
                try:
                    page.screenshot(path=str(out_dir / f"page_{attempt}.png"))
                except Exception:
                    pass
            gap = {}
            try:
                gap = distance_from_events(events, bg, out_dir, attempt, proxy) or {}
            except Exception as e:
                log(f"[Proto] gap parse: {e}")
                gap = {}
            dist = int(gap.get("dist") or 0)
            if piece and bg and gap.get("best_x") is not None:
                target = float(bg["x"]) + float(gap["best_x"]) * float(gap.get("scale") or 0.5)
                remain = int(round(target - float(piece["x"])))
                log(
                    f"[Proto] scale_dist={dist} remain={remain} "
                    f"piece={int(piece['x'])},{int(piece['y'])} "
                    f"target={int(target)} bgx={int(bg['x'])} best_x={gap['best_x']}"
                )
                if 40 <= remain <= int(gap.get("max_dist") or 280):
                    dist = remain
            if not dist:
                track = int(float((bg or {}).get("w") or 340) * 0.48)
                dist = max(60, min(220, track - 40))
                log(f"[Proto] gap fallback dist={dist}")
            sx = float(handle["x"]) + float(handle["w"]) / 2
            sy = float(handle["y"]) + float(handle["h"]) / 2
            n0 = int(got.get("verify_n") or 0)
            log(
                f"[Proto] drag attempt={attempt} dist={dist} "
                f"handle={int(handle['w'])}x{int(handle['h'])}@{int(sx)},{int(sy)} "
                f"bg={int((bg or {}).get('x') or 0)},{int((bg or {}).get('w') or 0)}"
            )
            physics_drag_sync(page, sx, sy, sx + dist, sy)
            submitted = False
            for _ in range(32):
                page.wait_for_timeout(250)
                if _take_callback(page, got):
                    submitted = True
                    break
                if int(got.get("verify_n") or 0) > n0:
                    submitted = True
                    break
            if _take_callback(page, got):
                break
            err = str(got.get("last_error") or "")
            if not submitted:
                log("[Proto] drag missed widget (no verify)")
            elif err not in ("", "0", "0.0"):
                log(f"[Proto] need retry errorCode={err}")
            if not _take_callback(page, got):
                _refresh_captcha(cap_frame)
                page.wait_for_timeout(1200)
        try:
            cb = page.evaluate("() => window.__RES")
        except Exception:
            cb = None
        (out_dir / "events.json").write_text(
            json.dumps(events, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        (out_dir / "callback.json").write_text(
            json.dumps(cb, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        try:
            page.evaluate(
                """() => { try { if (window.__CAP && window.__CAP.destroy) window.__CAP.destroy(); } catch(e) {} }"""
            )
        except Exception:
            pass
    finally:
        try:
            page.remove_listener("response", on_response)
        except Exception:
            pass

    if is_valid_ticket(got["ticket"]):
        result.ok = True
        result.ticket = got["ticket"]
        result.randstr = got["randstr"]
        result.raw = {"ticket": got["ticket"], "randstr": got["randstr"]}
        log(f"[Proto] SUCCESS ticket_len={len(result.ticket)}")
    else:
        result.error = f"no valid ticket after {attempts} attempts; last={cb}"
        result.raw = {"callback": cb}
        log(f"[Proto] FAIL {str(result.error)[:180]}")
    (out_dir / "result.json").write_text(
        json.dumps(
            {
                **asdict(result),
                "ticket": (result.ticket[:28] + f"...(len={len(result.ticket)})") if result.ticket else "",
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    return result


def solve_ticket_protocol(
    email: str = "",
    proxy: Optional[str] = "http://127.0.0.1:10818",
    attempts: int = 12,
    out_dir: Optional[Path] = None,
    pure_http_probe: bool = False,
    headed: bool = True,
) -> ProtocolTicket:

    out_dir = out_dir or (OUT_ROOT / f"proto-{now_stamp()}")
    out_dir.mkdir(parents=True, exist_ok=True)
    http = HttpSession(proxy)
    ticket = ProtocolTicket(appid=require_appid(), evidence_dir=str(out_dir))
    if pure_http_probe:
        try:
            pre = prehandle(http, require_appid(), "", out_dir)
            comm, show = extract_show(pre)
            pow_answer, pow_ms = "", 0
            pow_cfg = (comm.get("pow_cfg") or {}) if isinstance(comm, dict) else {}
            if pow_cfg.get("prefix") and pow_cfg.get("md5"):
                try:
                    pow_answer, pow_ms = solve_pow(str(pow_cfg["prefix"]), str(pow_cfg["md5"]))
                except Exception as e:
                    pow_answer, pow_ms = f"{pow_cfg.get('prefix')}0", 120
                    log(f"[Proto] pow soft-fail: {e}")
            ans = ""
            if show:
                try:
                    _, _, ans = estimate_gap_from_show(http, show, out_dir)
                except Exception as e:
                    log(f"[Proto] gap fail: {e}")
            if pre and ans:
                body = pure_http_verify(http, pre, ans, pow_answer, pow_ms, out_dir)
                log(f"[Proto] pure-http verify: {json.dumps(body, ensure_ascii=False)[:220]}")
                t = str(body.get("ticket") or "")
                if is_valid_ticket(t) and str(body.get("errorCode")) in {"0", "0.0", ""}:
                    ticket.ok = True
                    ticket.ticket = t
                    ticket.randstr = str(body.get("randstr") or "")
                    ticket.via = "pure_http"
                    ticket.raw = body
                    return ticket
                ticket.error = f"pure_http verify fail: {body}"
        except Exception as e:
            ticket.error = f"pure_http: {type(e).__name__}: {e}"
            log(f"[Proto] {ticket.error}")

    from playwright.sync_api import sync_playwright

    pxy = None
    if proxy:
        p = proxy if "://" in proxy else "http://" + proxy
        pxy = {"server": p}
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            channel="msedge",
            headless=not headed,
            args=["--inprivate", "--disable-blink-features=AutomationControlled", "--disable-infobars"],
            ignore_default_args=["--enable-automation"],
        )
        context = browser.new_context(
            proxy=pxy,
            locale="zh-CN",
            timezone_id="Asia/Shanghai",
            viewport={"width": 1366, "height": 768},
            ignore_https_errors=True,
        )
        page = context.new_page()
        page.goto(SITE + "/", wait_until="domcontentloaded", timeout=90000)
        page.wait_for_timeout(800)
        ht = solve_on_page_sync(page, out_dir / "page", attempts=attempts, proxy=proxy)
        browser.close()
    if ht.ok:
        return ht
    ticket.error = (ticket.error or "") + " | page: " + (ht.error or "fail")
    return ticket


def main() -> int:
    ap = argparse.ArgumentParser(description="混元腾讯滑块出票")
    ap.add_argument("--proxy", default=os.getenv("HY_PROXY", "http://127.0.0.1:10818"))
    ap.add_argument("--no-proxy", action="store_true")
    ap.add_argument("--attempts", type=int, default=12)
    ap.add_argument("--pure-http-probe", action="store_true")
    ap.add_argument("--headed", action="store_true", default=True)
    ap.add_argument("--headless", action="store_true")
    args = ap.parse_args()
    if args.no_proxy:
        args.proxy = ""
    headed = False if args.headless else True
    try:
        require_appid()
        _appid_state = "已配置"
    except SystemExit:
        _appid_state = "未配置(设 HY_CAPTCHA_APPID 或 config.json)"
    log(f"混元滑块 | sg.captcha.qcloud.com | appid={_appid_state}")
    t = solve_ticket_protocol(
        proxy=args.proxy,
        attempts=args.attempts,
        pure_http_probe=args.pure_http_probe,
        headed=headed,
    )
    print(json.dumps({
        "ok": t.ok,
        "ticket": (t.ticket[:28] + f"...(len={len(t.ticket)})") if t.ticket else "",
        "randstr": t.randstr,
        "via": t.via,
        "error": t.error,
        "evidence_dir": t.evidence_dir,
    }, ensure_ascii=False, indent=2))
    return 0 if t.ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
