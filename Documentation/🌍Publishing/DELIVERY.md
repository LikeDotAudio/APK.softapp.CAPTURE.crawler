# Delivery — CAPTURE.crawler

How it is built, tested and shipped, and where it lands.

← [Wiki home](../README.md)

| Step | What happens | Automated? |
|---|---|---|
| Build | None: Python 3 + Tk. Dependencies pinned in `requirements.txt` (bs4, markdownify, pymupdf / pymupdf4llm 0.3.4, pandas, openpyxl, …). | — |
| Install | `python3 installation.py`: `pip install --user -r requirements.txt` for `/usr/bin/python3` (retries with `--break-system-packages` on PEP 668), then resolves `@PROJECT_DIR@` in the `Crawler.desktop` template into `~/.local/share/applications/Crawler.desktop`. | By hand, per workstation. |
| Check | `python3 -m py_compile src/*.py`; `timeout 6 python3 main.py` (exit 124 = window held open). | No CI (no `.github/`), no tests. |
| Lands | On the desktop of whoever installs it, launched from the app menu or `run_crawler.sh`. | — |
| Image | The Softapps tree is copied into **WEB.Frontend-Assets** (`Portal-WebStatic`), but the root `.dockerignore` drops `Softapps/**/*.py` and nginx 404s `.sh`/`.ini`; what lands at `/APK:Softapps/CAPTURE/CAPTURE.crawler/` is `display.json`, the icon, the desktop template and docs. The app does not run there. | Copy automatic on `up-stack.sh WEB.Frontend-Assets`. |
| Publish | `git push` to <https://github.com/LikeDotAudio/APK.softapp.CAPTURE.crawler>; `.apk.scripts/deploy_all.py` pushes every submodule. No public URL. | Run by hand. |
| Smoke | `.apk.scripts/smoke.py` checks HEAD is on origin ([SMOKE](../%F0%9F%A7%A9Manual%20and%20Artifacts/SMOKE.md)). | Run by hand. |

Not automated: installation, any GUI test, and checking the app still starts after the brand token or a tab changes.
