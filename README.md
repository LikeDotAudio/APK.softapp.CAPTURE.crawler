# CAPTURE.crawler

> 📷 **Capture Crawler** ("Py Crawl" in its title bar) — a Tkinter desktop tool that crawls a source folder into one readable dump, a map and a comment extract, can rebuild the folder from the dump, and carries a drawer of converters beside it.

📚 **Wiki:** [Documentation/README.md](Documentation/README.md) — [principles](Documentation/%F0%9F%8F%9BPhilosophy/PRINCIPLES.md), [architecture](Documentation/%F0%9F%A7%A9Manual%20and%20Artifacts/ARCHITECTURE.md), [delivery](Documentation/%F0%9F%8C%8DPublishing/DELIVERY.md).

---

## 🧩 Architectural Role
* **Family**: Softapps · `CAPTURE` (data capture, ingestion and scrapers)
* **Category**: `CAPTURE` (`display.json` `"category"`); no `group`/`subGroup`
* **Pipeline Stage**: none declared. It is a desktop tool, not a portal page.

---

## ⚙️ Repository Overview
A Python 3 / Tkinter application. `main.py` builds a `tk.Tk()` root and hands it to `FolderCrawlerApp` (`src/gui_module.py`), the composition root. Twelve tabs sit in one notebook:

| # | Tab | Module | What it does |
|---|---|---|---|
| 1 | Select Folder | `src/tabs/select_folder_tab.py` | Recent projects beside a lazy file tree; picks the crawl target. |
| 2 | File Types | `src/tabs/file_types_tab.py` | Inventories the target's extensions, picks which to crawl; **Respect .gitignore** and **make zip** switches; starts the crawl. |
| 3 | View Logs | `src/tabs/view_logs_tab.py` | `Crawl.log` and `MAP.txt` side by side. |
| 4 | Visual Explorer | `src/tabs/visual_explorer/` | Dependency graph of the crawled code; one class from eight mixins, radial or Sugiyama layout. |
| 5 | Regenerate | `src/tabs/regenerate_tab.py` | Previews an `EVERYTHING.py.LOG` and restores the files from it. |
| 6 | USB Devices | `src/tabs/usb_devices_tab.py` | Lists USB devices: pyusb descriptors → `/sys/bus/usb/devices` → a short vendor table. Disables itself when `pyusb` is missing (it is not in `requirements.txt`). |
| 7 | Web Crawler | `src/tabs/WebCrawler/` | Breadth-first site fetch, same-host only, to `scrapes/crawl-<host>/` and `-MD/` **under the current working directory**. The `-MEDIA/` folder is created and never written. |
| 8 | PDF to MD | `src/tabs/PdfToMd/` | Offline PDF → Markdown with `pymupdf4llm` 0.3.4 (pinned below 1.x to stay model-free). |
| 9 | CSV to JSON | `src/tabs/csv_to_json_tab.py` | CSV/Excel → nested JSON by per-column role (`pandas`, `orjson`). |
| 10 | JSON to CSV | `src/tabs/json_to_csv_tab.py` | Flattens JSON to one row per record. |
| 11 | JSON Format | `src/tabs/json_converter_tab.py` | JSON → YAML or XML. |
| 12 | Pretty Print | `src/tabs/json_pretty_print_tab.py` | JSON in, indented JSON out. |

### The crawl pipeline
Six modules that never import Tk: `crawler_module.py` (the walk; prunes `.gitignore`d directories during the walk), `file_processor_module.py` (lossy per-file summaries for the map), `saver_module.py` (output format), `extractor_module.py` (comment lines from code, all of a `.md`), `regenerator_module.py` (inverse of the saver), `zipper_module.py`.

A crawl of `<target>` writes `<target>/.crawler/<folder>-<timestamp>/`:

| File | Written by | Content |
|---|---|---|
| `MAP.txt` | `DataSaver` | Tree map, drawn during the walk. |
| `EVERYTHING.py.LOG` | `DataSaver` | Every allowed file, separated by 37 `#` and a `### File: <path>` line, with the map prepended at the end of the crawl. |
| `EXTRACTED_COMMENTS_AND_DOCS.LOG` | `CommentAndMarkdownExtractor` | Comments from code files, Markdown files whole. |
| `Crawl.log` | `DataSaver` | The run log. |
| `*.zip` | `zip_output_directory` | Only with **make zip** on. |

It also writes a `.gitignore` of `*` inside `.crawler/`, and adds `.crawler/` to the target's own `.gitignore` — appending to an existing one, or **creating one** when the target has none. The separator is the contract between `saver_module.py` and `regenerator_module.py`: change one and regeneration silently writes one big file.

### Config
`src/config.ini` holds the last folder, twenty recent folders, the zip flag, web URL, PDF folders and a `[ProcessLog]` that gains a dated line each run. It is **untracked** and seeded from `src/config.ini.example` on first run (`src/config_manager.py`); it is rewritten every crawl, so hand edits do not survive.

---

## 🚀 Usage & Integration
* **Install**: `python3 installation.py` — `pip install --user -r requirements.txt` for `/usr/bin/python3` (retrying with `--break-system-packages` on a PEP 668 system), then writes `~/.local/share/applications/Crawler.desktop` from the tracked `Crawler.desktop` template with `@PROJECT_DIR@` resolved. The template in git is never rewritten.
* **Run**: `./run_crawler.sh` (cds here, clears `VIRTUAL_ENV`, runs `/usr/bin/python3 main.py`), `run_crawler.bat` on Windows, or `python3 main.py`.
* **Does it start today?** **Yes** (checked 2026-10-30: `timeout 6 python3 main.py` holds the window open until killed). `src/styles.py` walks up from itself to the first ancestor holding `contracts/tokens/brand.json` (the APK.audio root) and reads `accent` and `accentHover`; outside a monorepo checkout it raises `FileNotFoundError` by design ("no fallback").
* **Checked without the GUI** (2026-10-30): `Crawler` + `DataSaver` + `CommentAndMarkdownExtractor` on a scratch folder wrote all four files above, and `ProjectRegenerator` rebuilt the folder from `EVERYTHING.py.LOG`.
* **Tests**: none.
* **Web Portal Entry**: none that opens in a browser. `display.json` names `"entry": "main.py"` without `"tech"`, so the OS application walker (`PODS/POD.THIN/WEB.OsApi/SRC/server.py`, `walk_project()`) lists it with `tech: "web"` — `OS/system/project-apps.json` carries exactly that.
* **Ports / MQTT**: none.
* **Remote Repository**: `https://github.com/LikeDotAudio/APK.softapp.CAPTURE.crawler.git`

---

## 🏛 Philosophy
What the code actually does, in the ecosystem's vocabulary (`Documentation/🏛Philosophy`):

* **Thick pipeline, soft shell.** The six pipeline modules know nothing about Tk; only `gui_module.py` and the tabs import it (`src/gui_module.py` header).
* **One thread owns the widgets.** Crawl and regeneration run on daemon threads and hand UI work back with `root.after(0, …)` (`_crawl_thread`). `_regen_thread` hands its closing `messagebox` back the same way.
* **The format is a contract, written down on both sides.** The 37-`#` separator is described in both `saver_module.py` and `regenerator_module.py`.
* **Machine state is not repository content.** `config.ini` is gitignored and seeded from an empty example; `Crawler.desktop` is a template the installer resolves on the way out, never in place (`src/config_manager.py`, `installation.py`, `.gitignore`).
* **One token, read, not spelled.** The accent colour comes from the brand token file, with no fallback, so a moved token is loud rather than silently stale (`src/styles.py`). The cost of that choice is that the app does not start outside an APK.audio checkout.
* **Degrade a tab, not the app.** USB and PDF tabs import cleanly without `pyusb` / PyMuPDF and disable themselves (`usb_devices_tab.py`, `PdfToMd/converter.py`).
* **Approximate, in the safe direction.** `GitIgnoreMatcher` reads only the root `.gitignore` and over-matches rather than under-matches (`src/utils_module.py`).

---

## ⚠️ Known gaps
* "Zip & Drive" opens a browser only when `drive_url` is set in `src/config.ini`; unset, it logs that and opens nothing.
* The Web Crawler tab writes `scrapes/` into whatever directory the app was started from; `.gitignore` does not cover `scrapes/`.

## 🛣 Plans
Plans live only in `Documentation/🛣Roadmap/roadmap.htm` at the APK.audio root.

<!-- wiki:smoke -->
**Smoke test** — ✅ PASS 1/1 since 2026-10-30 12:51 EDT — [results](Documentation/%F0%9F%A7%A9Manual%20and%20Artifacts/SMOKE.md)
<!-- /wiki:smoke -->
