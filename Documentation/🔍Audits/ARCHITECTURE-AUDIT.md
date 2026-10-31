# 🔍 Architecture audit — CAPTURE.crawler (2026-10-30)

Audited against the APK.audio multi-repo architecture standard: coupling, boundaries, duplication, contracts.
← [Audits](INDEX.md) · Improvements: [🛣Roadmap/IMPROVEMENTS.md](../%F0%9F%9B%A3Roadmap/IMPROVEMENTS.md)

## Bounded context
"Py Crawl": a Python 3 / Tkinter desktop tool that crawls a source folder into one dump (`EVERYTHING.py.LOG`), a map and a comment extract, can regenerate the folder from the dump, and carries a drawer of converters (a front end to CAPTURE.WebScraper, PDF→MD, CSV/JSON/YAML/XML, dependency graph). ~6.7 k lines in `main.py` + `src/`. Not a portal page and not on the bus. Sampled: `main.py`, `installation.py`, `requirements.txt`, `display.json`, the six pipeline modules' imports, `src/tabs/WebCrawler/`, `src/tabs/usb_devices_tab.py`, test search.

## Context map
| Talks to | How (topic / endpoint / file / import) | Relationship |
|---|---|---|
| APK:OS Launch Pad | `display.json` (`entry: main.py`, `tech: python`) | Conformist |
| Local filesystem | reads the target tree; writes only `<target>/.crawler/…` (self-ignored) | own output folder |
| CAPTURE.WebScraper | `import apk_webscraper` (pip package, installed by `installation.py`) — the Web Crawler tab | Customer |
| PyPI libraries | pinned `requirements.txt`, installed into `.venv` | Conformist |
| SCANALYZER.Like.audio | inbound symlink `01_CAPTURES/CAPTURE.crawler` (lives in Scanalyzer) | inbound file coupling |

## Scorecard
| Category | Score (0–3) | Finding |
|---|---|---|
| Coupling & Cohesion | 2 | No paths into sibling repos (WebScraper is a package dependency); writes only its own `.crawler/`. Still many unrelated converters in one notebook. |
| Boundary Integrity | 2 | The crawl modules never import Tk; converters still call pandas / pymupdf4llm directly inside tab code. |
| Duplication Control | 3 | Web crawling is CAPTURE.WebScraper's and USB listing SERIAL_COM's; the separator is written once. |
| Testing & Contracts | 3 | `python3 -m pytest -q tests`: byte-for-byte round trip, gitignore guard, the WebScraper front end. |
| Change management | 2 | Pinned deps in a venv; `config.ini` is still rewritten every run; no versioning. |
Score key: 3 meets the standard · 2 minor gaps · 1 significant gaps · 0 absent / violated.

## Findings
1. **Good — the pipeline is UI-free.** `crawler_module.py`, `file_processor_module.py`, `saver_module.py`, `extractor_module.py`, `regenerator_module.py`, `zipper_module.py` never import Tk; `src/gui_module.py` is the single composition root.
2. **Good — pinned, offline-by-choice dependencies.** `requirements.txt` pins every package and keeps `pymupdf4llm==0.3.4` below 1.x deliberately so PDF→MD stays model-free.
3. **Converters call vendor libraries inside tab code** (`src/tabs/PdfToMd/converter.py`, `csv_to_json_tab.py`). Not an improvement item; noted.
4. **No versioning — Needs owner: publishing release tags.**
