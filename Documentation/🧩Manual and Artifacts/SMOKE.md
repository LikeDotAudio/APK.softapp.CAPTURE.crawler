# Smoke test — CAPTURE.crawler

Is `CAPTURE.crawler` deployed? Written by `.apk.scripts/smoke.py` from the module's own shape; what each check means is in that script's header.

← [Wiki home](../README.md)

**❌ FAIL** — 2/3 checks, since 2026-11-12 00:15 EST

| Check | Target | Result | Detail |
|---|---|---|---|
| pushed | [APK.softapp.CAPTURE.crawler](https://github.com/LikeDotAudio/APK.softapp.CAPTURE.crawler.git) | ✅ | HEAD is on origin |
| container | `Worker-CRAWLER` | ✅ | running, healthy |
| web | [SRC/main.py](https://apk.audio/APK%3ASoftapps/CAPTURE/CAPTURE.crawler/SRC/main.py) | ❌ | HTTPError: HTTP Error 404: Not Found |

Re-run: `python3 .apk.scripts/smoke.py PODS/POD.THIN/Softapps/CAPTURE/CAPTURE.crawler`

<!-- smoke:sig 2f455d001a8a since 2026-11-12 00:15 EST -->
