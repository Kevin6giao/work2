from ensure_deps import ensure_deps

ensure_deps(fingerprint=False)

from hunyuan_common import launch_plain_browser, main

if __name__ == "__main__":
    raise SystemExit(main(launch_plain_browser, False))
