from __future__ import annotations

import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _pip(*args: str) -> None:
    cmd = [sys.executable, "-m", "pip", "install", "-U", *args]
    print(" ".join(cmd), flush=True)
    subprocess.check_call(cmd)


def _can_import(name: str) -> bool:
    try:
        __import__(name)
        return True
    except Exception:
        return False


def ensure_deps(fingerprint: bool = False) -> None:
    req = HERE / "requirements.txt"
    if not req.is_file():
        raise FileNotFoundError(f"缺少 {req}")
    need = not all(_can_import(m) for m in ("playwright", "requests", "cv2", "PIL", "curl_cffi", "numpy"))
    if fingerprint and not _can_import("browserforge"):
        need = True
    if need:
        print("正在安装依赖...", flush=True)
        _pip("-r", str(req))
        if fingerprint:
            fp = HERE / "requirements-fp.txt"
            if fp.is_file():
                _pip("-r", str(fp))
            else:
                _pip("browserforge")
        try:
            subprocess.check_call([sys.executable, "-m", "playwright", "install", "msedge"])
        except Exception as e:
            print(f"playwright install msedge 跳过（将使用系统已装 Edge）: {e}", flush=True)
    else:
        print("依赖已就绪", flush=True)
