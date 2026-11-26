from __future__ import annotations

import argparse
import importlib
import json
import logging
import os
import re
import secrets
import sys
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import Optional
from urllib.parse import urlparse

HERE = Path(__file__).resolve().parent
os.chdir(HERE)


def _load_cfg() -> dict:
    p = HERE / "config.json"
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return {}


CFG = _load_cfg()
SITE = str(CFG.get("site") or "https://aistudio.tencent.ai").rstrip("/")
API = str(CFG.get("api_host") or "https://api.hy.tencent.ai").rstrip("/")
CAPTCHA_APPID = os.environ.get("HY_CAPTCHA_APPID", "").strip() or str(CFG.get("captcha_appid") or "").strip()
BIRTH_DATE = str(CFG.get("birth_date") or "2000-08-01")

log: Optional[logging.Logger] = None
_SAVE_LOCK = threading.Lock()
_EMAIL_MOD = None


def _flag(value, default: bool = False) -> bool:
    if value is None:
        return default
    if isinstance(value, bool):
        return value
    return str(value).strip().lower() in ("1", "true", "yes", "on")


def clash_proxy() -> str:
    env = (os.environ.get("CLASH_PROXY") or os.environ.get("HY_PROXY") or "").strip()
    if env:
        return env
    return str(CFG.get("clash_proxy") or "http://127.0.0.1:10818").strip()


def proxies() -> dict:
    p = clash_proxy()
    return {"http": p, "https": p} if p else {}


def headless_on() -> bool:

    env = os.environ.get("HY_HEADLESS")
    if env is not None and str(env).strip() != "":
        return _flag(env, False)
    return _flag(CFG.get("headless"), False)


def ilog() -> logging.Logger:
    global log
    if log:
        return log
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    try:
        os.system("chcp 65001 >nul")
    except Exception:
        pass
    (HERE / "logs").mkdir(parents=True, exist_ok=True)
    lp = HERE / "logs" / f"hy_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
    logger = logging.getLogger("hy")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()
    fmt = logging.Formatter("%(asctime)s|%(message)s", "%H:%M:%S")
    fh = logging.FileHandler(lp, encoding="utf-8")
    fh.setFormatter(fmt)
    try:
        out = open(sys.stdout.fileno(), mode="w", encoding="utf-8", errors="replace", closefd=False)
    except Exception:
        out = sys.stdout
    sh = logging.StreamHandler(out)
    sh.setFormatter(fmt)
    logger.addHandler(fh)
    logger.addHandler(sh)
    log = logger
    log.info(f"Log:{lp}")
    return log


def info(msg: str) -> None:
    ilog().info(msg)


def warn(msg: str) -> None:
    ilog().warning(msg)


def _email_channel_name() -> str:
    name = str(CFG.get("email_channel") or os.environ.get("HY_EMAIL_CHANNEL") or "").strip()
    if name.lower().endswith(".py"):
        name = name[:-3]
    name = Path(name).name
    if not name or not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", name):
        raise RuntimeError(
            "config.json 的 email_channel 须为同目录模块名。"
            "模块需提供 make_mailbox 与 wait_code。"
        )
    return name


def email_channel():

    global _EMAIL_MOD
    if _EMAIL_MOD is not None:
        return _EMAIL_MOD
    name = _email_channel_name()
    here = str(HERE)
    if here not in sys.path:
        sys.path.insert(0, here)
    try:
        mod = importlib.import_module(name)
    except Exception as e:
        raise RuntimeError(f"加载邮箱渠道 {name} 失败: {e}") from e
    if not callable(getattr(mod, "make_mailbox", None)) or not callable(getattr(mod, "wait_code", None)):
        raise RuntimeError(f"{name}.py 必须提供 make_mailbox() 和 wait_code(meta, timeout)")
    info(f"邮箱渠道:{name}")
    _EMAIL_MOD = mod
    return mod


def make_mailbox():
    email, meta = email_channel().make_mailbox()
    email = str(email or "").strip()
    if not email:
        raise RuntimeError("邮箱渠道 make_mailbox() 没有返回邮箱")
    if not isinstance(meta, dict):
        meta = {"email": email}
    meta.setdefault("email", email)
    return email, meta


def wait_code(meta, timeout: int = 180):
    return email_channel().wait_code(meta, timeout)


def _playwright_proxy(proxy_url: str) -> dict:
    pu = urlparse(proxy_url)
    out = {"server": f"{pu.scheme}://{pu.hostname}:{pu.port}"}
    if pu.username:
        out["username"] = pu.username
        out["password"] = pu.password or ""
    return out


@contextmanager
def launch_plain_browser(headed: Optional[bool] = None):

    from playwright.sync_api import sync_playwright

    proxy_url = clash_proxy()
    hl = (not headed) if headed is not None else headless_on()
    args = [
        "--disable-infobars",
        "--inprivate",
        "--disable-blink-features=AutomationControlled",
        "--disable-quic",
        "--force-webrtc-ip-handling-policy=disable_non_proxied_udp",
        "--webrtc-ip-handling-policy=disable_non_proxied_udp",
    ]
    p = sync_playwright().start()
    browser = None
    context = None
    try:
        browser = p.chromium.launch(
            channel="msedge",
            headless=hl,
            args=args,
            ignore_default_args=["--enable-automation"],
        )
        ctx_kw = {
            "ignore_https_errors": True,
            "locale": "zh-CN",
            "viewport": {"width": 1366, "height": 768},
        }
        if proxy_url:
            ctx_kw["proxy"] = _playwright_proxy(proxy_url)
        context = browser.new_context(**ctx_kw)
        page = context.new_page()
        info(f"Edge 无伪装 InPrivate headless={hl}")
        yield page, context, browser
    finally:
        try:
            if context:
                context.close()
        except Exception:
            pass
        try:
            if browser:
                browser.close()
        except Exception:
            pass
        try:
            p.stop()
        except Exception:
            pass


def hy_fetch(page, method: str, path: str, body=None) -> dict:
    url = path if path.startswith("http") else API + path
    return page.evaluate(
        """async ({method, url, body}) => {
          const opt = {
            method,
            credentials: 'include',
            headers: { 'content-type': 'application/json', 'x-source': 'web' },
          };
          if (body !== null && body !== undefined) opt.body = JSON.stringify(body);
          const r = await fetch(url, opt);
          const text = await r.text();
          let json = null;
          try { json = text ? JSON.parse(text) : null; } catch (e) {}
          return {status: r.status, text, json};
        }""",
        {"method": method, "url": url, "body": body},
    )


def _safe_email_name(email: str) -> str:
    return re.sub(r"[^A-Za-z0-9._+-]+", "_", email)


def save_account(
    email: str,
    userinfo: dict,
    cookies: list,
    used_fp: bool,
    mail_meta: Optional[dict] = None,
    login: Optional[dict] = None,
    certify: Optional[dict] = None,
    code: str = "",
    password: str = "",
) -> Path:

    acc_dir = HERE / "accounts"
    ck_dir = HERE / "cookies"
    acc_dir.mkdir(parents=True, exist_ok=True)
    ck_dir.mkdir(parents=True, exist_ok=True)
    now = datetime.now()
    ts = now.strftime("%Y%m%d_%H%M%S")
    clock = now.strftime("%Y-%m-%d %H:%M:%S")
    mail_meta = mail_meta or {}
    password = str(password or mail_meta.get("password") or "").strip()
    rec = {
        "ok": True,
        "email": email,
        "password": password,
        "userId": (userinfo or {}).get("userId"),
        "loginType": (userinfo or {}).get("loginType"),
        "registered": (userinfo or {}).get("registered"),
        "certInfo": (userinfo or {}).get("certInfo"),
        "birthDate": BIRTH_DATE,
        "fingerprint": used_fp,
        "saved_at": ts,
        "time": clock,
        "mail_token": str(mail_meta.get("tok") or mail_meta.get("token") or ""),
        "verification_code": code,
        "userinfo": userinfo or {},
        "login": login or {},
        "certify": certify or {},
        "cookies": cookies or [],
    }
    if password:
        ok_line = f"{email}----------{password}------{clock}\n"
    else:
        ok_line = f"{email}-----{clock}\n"
    path = acc_dir / f"hy_{_safe_email_name(email)}_{ts}.json"
    with _SAVE_LOCK:
        path.write_text(json.dumps(rec, ensure_ascii=False, indent=2), encoding="utf-8")
        with (acc_dir / "ok.txt").open("a", encoding="utf-8") as f:
            f.write(ok_line)
        ck_dir.joinpath(f"{_safe_email_name(email)}.json").write_text(
            json.dumps(cookies or [], ensure_ascii=False, indent=2), encoding="utf-8"
        )
    info(f"成功 {ok_line.strip()}")
    info(f"写入 {acc_dir / 'ok.txt'}")
    return path


def register_one(browser_factory, used_fp: bool, headed: Optional[bool] = None) -> dict:
    import tencent_captcha_protocol as proto

    proto.set_logger(info)
    email, meta = make_mailbox()
    info(f"mailbox:{email}")
    timeout = int(CFG.get("email_timeout") or 180)
    attempts = int(CFG.get("captcha_attempts") or 12)
    with browser_factory(headed=headed) as (page, context, _browser):
        info(f"goto {SITE}/")
        page.goto(SITE + "/", wait_until="domcontentloaded", timeout=90000)
        page.wait_for_timeout(1500)
        title = page.title()
        info(f"title={title!r} url={page.url}")
        if "拦截" in (page.content() or "") or "Restricted Access" in (page.content() or ""):
            raise RuntimeError("EdgeOne 拦截了 aistudio 首页，换出口或改 headed 再试")
        cap_dir = HERE / "runs_captcha" / (
            f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_"
            f"{threading.get_ident()}_{secrets.token_hex(3)}"
        )
        ticket = proto.solve_on_page_sync(
            page,
            cap_dir,
            attempts=attempts,
            proxy=clash_proxy(),
            appid=CAPTCHA_APPID,
        )
        if not ticket.ok:
            raise RuntimeError(ticket.error or "captcha fail")
        info(f"ticket_len={len(ticket.ticket)} randstr={ticket.randstr}")
        send = hy_fetch(
            page,
            "POST",
            "/api/new-portal/login/email/getverificationcode",
            {
                "email": email,
                "captchaTicket": ticket.ticket,
                "captchaRandstr": ticket.randstr,
                "captchaType": 9,
                "v": 1,
            },
        )
        info(f"getverificationcode status={send.get('status')} body={(send.get('text') or '')[:200]}")
        if int(send.get("status") or 0) >= 400:
            raise RuntimeError(f"send code http {send}")
        body_json = send.get("json")
        if isinstance(body_json, dict) and body_json.get("error") and body_json.get("code") not in (0, "0", None, ""):
            raise RuntimeError(f"send code api {body_json}")
        code = wait_code(meta, timeout=timeout)
        if not code:
            raise RuntimeError("邮箱渠道未收到验证码")
        login = hy_fetch(
            page,
            "POST",
            "/api/new-portal/login/email/login",
            {"email": email, "verificationCode": code},
        )
        info(f"login status={login.get('status')} body={(login.get('text') or '')[:300]}")
        if int(login.get("status") or 0) >= 400:
            raise RuntimeError(f"login http {login}")
        user = hy_fetch(page, "GET", "/api/new-portal/getuserinfo")
        info(f"getuserinfo {(user.get('text') or '')[:300]}")
        info_json = user.get("json") if isinstance(user.get("json"), dict) else {}
        certify = hy_fetch(
            page,
            "POST",
            "/api/account/certify/upsert",
            {"verifyType": "age", "birthDate": BIRTH_DATE},
        )
        info(f"certify status={certify.get('status')} body={(certify.get('text') or '')[:200]}")
        user2 = hy_fetch(page, "GET", "/api/new-portal/getuserinfo")
        info_json = user2.get("json") if isinstance(user2.get("json"), dict) else info_json
        cookies = context.cookies()
        if not (info_json or {}).get("userId") and not (info_json or {}).get("registered"):
            raise RuntimeError(f"登录后无用户信息，未记成功号: {info_json}")
        path = save_account(
            email,
            info_json or {},
            cookies,
            used_fp,
            mail_meta=meta,
            login=login,
            certify=certify,
            code=str(code),
        )
        return {
            "ok": True,
            "email": email,
            "userId": (info_json or {}).get("userId"),
            "path": str(path),
        }


def _ask_positive(title: str, default: int = 1) -> int:
    while True:
        try:
            raw = input(f"{title} [默认 {default}]: ").strip()
        except EOFError:
            return default
        if not raw:
            return default
        try:
            n = int(raw)
            if n >= 1:
                return n
        except ValueError:
            pass
        print("请输入大于等于 1 的整数", flush=True)


def main(browser_factory, used_fp: bool) -> int:
    ilog()
    email_channel()
    ap = argparse.ArgumentParser()
    ap.add_argument("--count", type=int, default=None, help="创建账号次数；不传则启动时询问")
    ap.add_argument("--threads", type=int, default=None, help="线程数；不传则启动时询问")
    ap.add_argument("--headed", action="store_true", help="强制弹出 Edge 窗口（过 EdgeOne）")
    ap.add_argument("--headless", action="store_true", help="强制无头；EdgeOne 几乎必拦")
    ap.add_argument("--no-proxy", action="store_true")
    args = ap.parse_args()
    if args.no_proxy:
        os.environ["CLASH_PROXY"] = ""
        CFG["clash_proxy"] = ""
    count = args.count if args.count and args.count >= 1 else _ask_positive("创建账号次数", 1)
    threads = args.threads if args.threads and args.threads >= 1 else _ask_positive("线程数", 1)
    threads = min(threads, count)
    force_headed = True if args.headed else (False if args.headless else None)
    info(
        f"混元注册 | fp={used_fp} mail={_email_channel_name()} "
        f"headless={headless_on() if force_headed is None else (not force_headed)} "
        f"proxy={clash_proxy() or 'direct'} count={count} threads={threads}"
    )

    ok = 0
    fail = 0

    def _job(idx: int):
        info(f"===== account {idx}/{count} =====")
        rec = register_one(browser_factory, used_fp, headed=force_headed)
        info(f"DONE {rec}")
        return rec

    if threads <= 1:
        for i in range(1, count + 1):
            try:
                _job(i)
                ok += 1
            except Exception as e:
                fail += 1
                warn(f"{type(e).__name__}: {e}")
    else:
        with ThreadPoolExecutor(max_workers=threads) as pool:
            futs = [pool.submit(_job, i) for i in range(1, count + 1)]
            for fut in as_completed(futs):
                try:
                    fut.result()
                    ok += 1
                except Exception as e:
                    fail += 1
                    warn(f"{type(e).__name__}: {e}")
    info(f"Done:ok={ok} fail={fail} total={count}")
    return 0 if ok else 1
