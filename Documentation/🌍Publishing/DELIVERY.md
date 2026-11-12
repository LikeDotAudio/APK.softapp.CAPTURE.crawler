# Delivery — CAPTURE.crawler

How it is built, tested and shipped, and where it lands.

← [Wiki home](../README.md)

| Step | What happens | Automated? |
|---|---|---|
| Build | None: Python 3 + Tk. Dependencies pinned in `requirements.txt` (bs4, markdownify, pymupdf / pymupdf4llm 0.3.4, pandas, openpyxl, …). | — |
| Install | `python3 SRC/installation.py`: creates `.venv` (system site packages visible for tkinter), installs `requirements.txt` and CAPTURE.WebScraper into it, then resolves `@PROJECT_DIR@` in the `Crawler.desktop` template into `~/.local/share/applications/Crawler.desktop`. | By hand, per workstation. |
| Check | `python3 -m pytest -q SRC/tests`; `timeout 6 python3 SRC/main.py` (exit 124 = window held open). | By hand — the one command; no CI by the root's hand-run rule. |
| Lands | On the desktop of whoever installs it, launched from the app menu or `SRC/run_crawler.sh`. | — |
| Image | The Softapps tree is copied into **WEB.Frontend-Assets** (`Portal-WebStatic`), but the root `.dockerignore` drops `Softapps/**/*.py` and nginx 404s `.sh`/`.ini`; what lands at `/APK:Softapps/CAPTURE/CAPTURE.crawler/` is `display.json`, the icon, the desktop template and docs. The app does not run there. | Copy automatic on `up-stack.sh WEB.Frontend-Assets`. |
| Worker image | `Docker/Dockerfile` → `worker-crawler:local`, container `Worker-CRAWLER` in project `workers`. Context is this repository (`.dockerignore` trims it); the Python runner and `contracts/python` are cloned from APK.plugin.SDK `sdk-v0.9` (commit `132cdae` checked); only the six pipeline modules (`SRC/src/`) and `SRC/worker/` are copied. Up with `docker compose -f PODS/POD.workers/Docker/docker-compose.yml up -d --build crawler`. | By hand. |
| Publish | `git push` to <https://github.com/LikeDotAudio/APK.softapp.CAPTURE.crawler>; `.apk.scripts/deploy_all.py` pushes every submodule. No public URL. | Run by hand. |
| Smoke | `.apk.scripts/smoke.py` checks HEAD is on origin ([SMOKE](../%F0%9F%A7%A9Manual%20and%20Artifacts/SMOKE.md)). | Run by hand. |

Not automated: installation, any GUI test, and checking the app still starts after the brand token or a tab changes.

## Delivered from the 2026-10-30 audit
- **Save → regenerate round-trip test** — `tests/test_roundtrip.py` crawls a fixture tree (leading/trailing blank lines, no final newline, a `### File:` line inside content), regenerates and compares byte for byte. It found a real defect: the regenerator `.strip()`ped every file. The separator is now written once in `saver_module.py` (`SEPARATOR`, `BLOCK_PATTERN`, `BLOCK_TAIL`, `format_block`), `crawler_module` writes through `format_block` and `regenerator_module` imports the pattern and removes exactly `BLOCK_TAIL`. Verified: `python3 -m pytest -q tests` → 4 passed.
- **Web Crawler tab fronts CAPTURE.WebScraper** — `downloader.py` / `parser.py` (spoofed Chrome UA, no delay, no robots, no provenance) deleted; `web_crawler_tab.py` calls `apk_webscraper.crawl()` (WebScraper's new package) with a log callback and a per-file callback, and is inert with a message when the package is missing. The crawl now honours robots.txt, the per-host rate limit, the size cap and writes manifests and `scrapes/INDEX.json`. Verified: `tests/test_web_tab.py` against a local `http.server`.
- **USB tab dropped** — `src/tabs/usb_devices_tab.py` (sysfs walk + `COMMON_VENDORS` table) removed; the SERIAL_COM plugin's bus listing (OS Serial tab) is the one USB listing. Recoverable from history.
- **The target's `.gitignore` is not edited** — `gui_module._start_crawl` writes only `.crawler/.gitignore` (`*`, which ignores the folder and itself). Verified: `tests/test_roundtrip.py::test_crawl_does_not_touch_the_targets_gitignore`; `timeout 8 python3 main.py` still starts (exit 124).
- **Installer uses a venv** — `installation.py` creates `.venv` (`--system-site-packages` for tkinter), installs `requirements.txt` and CAPTURE.WebScraper into it, no `--user`/`--break-system-packages`; `run_crawler.sh` prefers `.venv/bin/python`; `.venv/` gitignored. Verified: `py_compile`, `bash -n`, and a `--system-site-packages` venv sees tkinter; the installer itself was not run (it installs from the network).
- **The worker says `kind = worker` through the runner** (dc9a277) — the sdk-v0.8 Python runner takes `kind`, so `apk_worker_crawler.main()` passes `kind="worker"` to `runner.main()` and the `functools.partial` patch of `PluginApi` is gone. Verified 2026-10-31: `python3 -m pytest -q tests` → 21 passed; `Worker-CRAWLER` healthy.
- **Runner and contracts from `sdk-v0.9`** (PLAN-3432.01) — `Docker/Dockerfile` clones `SDK_TAG=sdk-v0.9`, checks `SDK_COMMIT=132cdae…`, and now also copies the tag's `contracts/python/apkaudio_contracts` beside the runner on `PYTHONPATH`, so `incoming/api` reports `contract_version` instead of null. Verified 2026-10-31: `docker build` of the image, then `python3 -c "import apk_plugin_api; print(apk_plugin_api.contract_version())"` inside it prints `0.3.0`.

### Source under SRC/ (2026-10-31, unity)

- **The house stack shape** — `main.py`, `src/`, `worker/`, `tests/`, `requirements.txt`, `installation.py`,
  `run_crawler.sh/.bat`, `Crawler.desktop` and `crawler_icon.svg` moved under `SRC/` (`git mv`); the root keeps
  `Docker/`, `SRC/`, `Documentation/`, `README.md`, `display.json` and the dotfiles. `display.json` `entry` is
  `SRC/main.py` (WEB.OsApi `apps.py` `declared_entry_file()` takes a relative path; `OS/system/project-apps.json`
  regenerated by `build_os_manifests.py`). `Docker/Dockerfile` COPYs from `SRC/src/` and `SRC/worker/` (context
  still this repository); `.dockerignore` and `.gitignore` follow. `installation.py` and `tests/test_web_tab.py`
  find the sibling CAPTURE.WebScraper one level further up. naming.sh's root-level `entry` allowance is gone
  (this was its only user).
- Verified: `python3 -m pytest -q SRC/tests` 21 passed; `docker compose -f Docker/docker-compose.yml config -q`;
  the image builds; `check.sh softapp-entries` and `naming.sh` pass.

## Delivered 2026-11-11 – 2026-11-12

From this repository's own commits (the commit message is the record):

- pin sdk-v2.4 (ROAD-3731: contracts 2.4.0 published) (`3e9b3b1`)
- wiki: lanes, README and smoke result refreshed (wiki.py + smoke.py) (`3523459`)
- docs(smoke): pass — results in the wiki (`ab13698`)
- Dockerfile: SDK_COMMIT is sdk-v2.4's own (24496d9) — it pinned v2.3's 46bba0a under the v2.4 tag, so the sdk stage's clone check failed every rebuild (`0303969`)
- Dockerfile: take the runner as the SDK tag holds it — module or package — staged in /out/runner (ROAD-3775) (`ba67c63`)

## Releases
- **Released `2.0.0`, tag `v2.0.0`** (2026-11-01, ROAD-3452, the owner's V2) — on `sdk-v2.0` (contracts 2.0.0); every manifest says 2.0.0; GitHub release `v2.0.0`.
