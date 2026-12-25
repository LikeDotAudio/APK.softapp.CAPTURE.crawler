# CAPTURE.crawler

> 📷 **Capture Crawler** ("Py Crawl" in its title bar) — a Tkinter desktop tool that crawls a source folder into one readable dump, a map and a comment extract, can rebuild the folder from the dump, and carries a drawer of converters beside it.

📖 **Read more:** [Manual](Documentation/%F0%9F%A7%A9Manual%20and%20Artifacts/MANUAL.md) · [Contracts](Documentation/%F0%9F%A4%9DStandards%20and%20Protocols/CONTRACTS.md) · [Character](Documentation/%F0%9F%8F%9BPhilosophy/CHARACTER.md) · [Development ideas](Documentation/%F0%9F%92%A1Notes%20and%20Ideas/DEVELOPMENT-IDEAS.md)

📚 **Wiki:** [Documentation/README.md](Documentation/README.md) — [principles](Documentation/%F0%9F%8F%9BPhilosophy/PRINCIPLES.md), [architecture](Documentation/%F0%9F%A7%A9Manual%20and%20Artifacts/ARCHITECTURE.md), [delivery](Documentation/%F0%9F%8C%8DPublishing/DELIVERY.md).

---

## 🧩 Architectural Role
* **Family**: Softapps · `CAPTURE` (data capture, ingestion and scrapers)
* **Category**: `CAPTURE`; group `Ingest & Capture` (`display.json`)
* **Pipeline Stage**: none declared. It is a desktop tool, not a portal page.

---

## ⚙️ Repository Overview
**Layout** (the house stack shape): `Docker/` (the worker image), `SRC/` (all the source — `main.py`, `src/`, `worker/`, `tests/`, `requirements.txt`, the installer, launch scripts and desktop template), `Documentation/`, `display.json` (`"entry": "SRC/main.py"`) and this README. Source paths below are relative to `SRC/`.
A Python 3 / Tkinter application. `main.py` builds a `tk.Tk()` root and hands it to `FolderCrawlerApp` (`src/gui_module.py`), the composition root. Eleven tabs sit in one notebook:

| # | Tab | Module | What it does |
|---|---|---|---|
| 1 | Select Folder | `src/tabs/select_folder_tab.py` | Recent projects beside a lazy file tree; picks the crawl target. |
| 2 | File Types | `src/tabs/file_types_tab.py` | Inventories the target's extensions, picks which to crawl; **Respect .gitignore** and **make zip** switches; starts the crawl. |
| 3 | View Logs | `src/tabs/view_logs_tab.py` | `Crawl.log` and `MAP.txt` side by side. |
| 4 | Visual Explorer | `src/tabs/visual_explorer/` | Dependency graph of the crawled code; one class from eight mixins, radial or Sugiyama layout. |
| 5 | Regenerate | `src/tabs/regenerate_tab.py` | Previews an `EVERYTHING.py.LOG` and restores the files from it. |
| 6 | Web Crawler | `src/tabs/WebCrawler/` | A front end to **CAPTURE.WebScraper** (`apk_webscraper.crawl()`): the target's robots.txt, the per-host rate limit and size cap from WebScraper's `config.ini`, a `.provenance.json` per fetched file, media from the target host only, `scrapes/INDEX.json`. Output under `scrapes/` of the launch directory, in WebScraper's layout. Inert (and says so) when `apk_webscraper` is not installed. |
| 7 | PDF to MD | `src/tabs/PdfToMd/` | Offline PDF → Markdown with `pymupdf4llm` 0.3.4 (pinned below 1.x to stay model-free). |
| 8 | CSV to JSON | `src/tabs/csv_to_json_tab.py` | CSV/Excel → nested JSON by per-column role (`pandas`, `orjson`). |
| 9 | JSON to CSV | `src/tabs/json_to_csv_tab.py` | Flattens JSON to one row per record. |
| 10 | JSON Format | `src/tabs/json_converter_tab.py` | JSON → YAML or XML. |
| 11 | Pretty Print | `src/tabs/json_pretty_print_tab.py` | JSON in, indented JSON out. |

### The crawl pipeline
Six modules that never import Tk: `crawler_module.py` (the walk; prunes `.gitignore`d directories during the walk), `file_processor_module.py` (lossy per-file summaries for the map), `saver_module.py` (output format), `extractor_module.py` (comment lines from code, all of a `.md`), `regenerator_module.py` (inverse of the saver), `zipper_module.py`.

A crawl of `<target>` writes `<target>/.crawler/<folder>-<timestamp>/`:

| File | Written by | Content |
|---|---|---|
| `MAP.txt` | `DataSaver` | Tree map, drawn during the walk. |
| `EVERYTHING.py.LOG` | `DataSaver` | Every allowed file, separated by 37 `#` and a `### File: <path>` line, with the map prepended at the end of the crawl. |
| `EXTRACTED_COMMENTS_AND_DOCS.LOG` | `CommentAndMarkdownExtractor` | Comments from code files, Markdown files whole. |
| `Crawl.log` | `DataSaver` | The run log. |
| `<folder>-<timestamp>.zip` | `zip_output_directory` | Only with **make zip** on; written beside the output folder, not inside it. |

It also writes a `.gitignore` of `*` inside `.crawler/`, which makes git ignore the folder and itself; the target's own `.gitignore` is **not touched** (since 2026-10-30). The separator is the contract between `saver_module.py` and `regenerator_module.py`; it is written once (`SEPARATOR`, `BLOCK_PATTERN`, `BLOCK_TAIL`, `format_block` in `saver_module.py`), the regenerator imports it, and `tests/test_roundtrip.py` checks save → regenerate byte for byte.

> **WARNING:** a crawl deletes every `__pycache__` folder in the target and leaves `__init__.py` out of the dump.

### Config
`src/config.ini` holds the last folder, twenty recent folders, the zip flag, web URL, PDF folders and a `[ProcessLog]` that gains a dated line each run. It is **untracked** and seeded from `src/config.ini.example` on first run (`src/config_manager.py`); it is rewritten every crawl, so hand edits do not survive.

---

## 🚀 Usage & Integration
* **Install**: `python3 SRC/installation.py` — creates `.venv` (`--system-site-packages`, so the distro's tkinter is visible), installs `requirements.txt` and CAPTURE.WebScraper (the sibling checkout, else its git repository) into it — never the system Python — then writes `~/.local/share/applications/Crawler.desktop` from the tracked `Crawler.desktop` template with `@PROJECT_DIR@` resolved. The template in git is never rewritten.
* **Run**: `SRC/run_crawler.sh` (cds into `SRC/`, clears `VIRTUAL_ENV`, runs `.venv/bin/python main.py`, else `/usr/bin/python3 main.py`), `run_crawler.bat` on Windows, or `python3 main.py`.
* **Does it start today?** **Yes** (checked 2026-10-30: `timeout 6 python3 main.py` holds the window open until killed). `src/styles.py` walks up from itself to the first ancestor holding `contracts/tokens/brand.json` (the APK.audio root) and reads `accent` and `accentHover`; outside a monorepo checkout it raises `FileNotFoundError` by design ("no fallback").
* **Checked without the GUI** (2026-10-30): `Crawler` + `DataSaver` + `CommentAndMarkdownExtractor` on a scratch folder wrote all four files above, and `ProjectRegenerator` rebuilt the folder from `EVERYTHING.py.LOG`.
* **Tests**: `python3 -m pytest -q SRC/tests` — the save → regenerate round trip (byte for byte, whitespace kept), the target's `.gitignore` left alone, and the Web Crawler tab driving `apk_webscraper` against a local `http.server` (skipped when WebScraper is not importable). 4 passed on 2026-10-30; with `tests/test_worker.py` (the worker's job, no broker) 21 passed.
* **Web Portal Entry**: none that opens in a browser. `display.json` names `"entry": "SRC/main.py"` and `"tech": "python"`.
* **Ports / MQTT**: the desktop app none. **As a worker** (`worker/`, `Docker/`): `Worker-CRAWLER` in POD.workers answers `APK.audio/System/Protocols/crawler/outgoing/job` on `…/incoming/result` — the job carries the folder (a `.zip` as `content_b64`, or `files: [{path, text|content_b64}]`), the answer carries `MAP.txt`, `EVERYTHING.py.LOG`, the comment extract and `Crawl.log` as text. No port. Checked over the bus 2026-10-30: a 40-file zip of `src/` → `ok`, 34 files crawled, 45 ms.
* **Remote Repository**: `https://github.com/LikeDotAudio/APK.softapp.CAPTURE.crawler.git`

---

## 🏛 Philosophy
What the code actually does, in the ecosystem's vocabulary (`Documentation/🏛Philosophy`):

* **Thick pipeline, soft shell.** The six pipeline modules know nothing about Tk; only `gui_module.py` and the tabs import it (`src/gui_module.py` header).
* **One thread owns the widgets.** Crawl and regeneration run on daemon threads and hand UI work back with `root.after(0, …)` (`_crawl_thread`). `_regen_thread` hands its closing `messagebox` back the same way.
* **The format is a contract, written down on both sides.** The 37-`#` separator is described in both `saver_module.py` and `regenerator_module.py`.
* **Machine state is not repository content.** `config.ini` is gitignored and seeded from an empty example; `Crawler.desktop` is a template the installer resolves on the way out, never in place (`src/config_manager.py`, `installation.py`, `.gitignore`).
* **One token, read, not spelled.** The accent colour comes from the brand token file, with no fallback, so a moved token is loud rather than silently stale (`src/styles.py`). The cost of that choice is that the app does not start outside an APK.audio checkout.
* **Degrade a tab, not the app.** The PDF tab imports cleanly without PyMuPDF and disables itself (`PdfToMd/converter.py`); the Web Crawler tab without `apk_webscraper` likewise.
* **One crawler, one USB listing.** Web crawling is CAPTURE.WebScraper's; USB devices are the SERIAL_COM plugin's (the USB tab and its vendor table were dropped).
* **Approximate, in the safe direction.** `GitIgnoreMatcher` reads only the root `.gitignore` and over-matches rather than under-matches (`src/utils_module.py`).

---

## ⚠️ Known gaps
* "Zip & Drive" opens a browser only when `drive_url` is set in `src/config.ini`; unset, it logs that and opens nothing.
* The Web Crawler tab writes `scrapes/` into whatever directory the app was started from.

## 🛣 Plans
Plans live only in `Documentation/🛣Roadmap/roadmap.htm` at the APK.audio root.

<!-- wiki:smoke -->
**Smoke test** — ✅ PASS 2/2 since 2026-11-12 00:39 EST — [results](Documentation/%F0%9F%A7%A9Manual%20and%20Artifacts/SMOKE.md)
<!-- /wiki:smoke -->
