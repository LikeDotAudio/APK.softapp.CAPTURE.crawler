# Architecture — CAPTURE.crawler

How to use it and how it works inside. A Tk desktop app ("Thick crawler"): crawl a folder into one reviewable log, extract its comments, rebuild a folder from a log, plus a set of conversion tabs.

← [Wiki home](../README.md)

## Use

```bash
python3 SRC/installation.py # .venv + requirements.txt; writes ~/.local/share/applications/Crawler.desktop
SRC/run_crawler.sh          # or: python3 SRC/main.py   (SRC/run_crawler.bat on Windows)
```

It must run from an APK.audio checkout: `src/styles.py` reads the accent from `contracts/tokens/brand.json` at the monorepo root.

## Entry points

Every path in the tables below is under `SRC/` (the house stack shape: `Docker/` + `SRC/` + README).

| Path | Role |
|---|---|
| `main.py` | `tk.Tk()` → `FolderCrawlerApp(root, start_dir)` → `mainloop()` |
| `src/gui_module.py` | `FolderCrawlerApp`: the notebook, the shared `ConfigManager`, `_crawl_thread`, `_regen_thread`, open-folder / Zip & Drive helpers |
| `src/tabs/` | the tabs: select folder, file types, view logs, visual explorer, regenerate, Web Crawler (front end to CAPTURE.WebScraper's `apk_webscraper`), PDF→MD, CSV→JSON, JSON→CSV, JSON converter, pretty print |
| `src/styles.py` | the palette (accent + hover from the brand token) |
| `src/config_manager.py` | `src/config.ini` (untracked; seeded from `config.ini.example`) |

## The crawl pipeline

```
Select folder ─▶ _crawl_thread (daemon)
                  Crawler.crawl()  ─ walks, prunes .gitignore'd dirs
                    ├─ FileProcessor   per-file summaries for the map
                    ├─ DataSaver       MAP.txt, EVERYTHING.py.LOG, Crawl.log
                    └─ CommentAndMarkdownExtractor → EXTRACTED_COMMENTS_AND_DOCS.LOG
                  zip_output_directory (if make_zip)
                  root.after(0, …) → load logs, analyse, enable buttons
Regenerate ─▶ _regen_thread: ProjectRegenerator splits EVERYTHING.py.LOG on the saver's separator
              and writes the files under a chosen folder; root.after(0, messagebox…)
```

Output: `<target>/.crawler/<folder>-<timestamp>/`. The README's tables list every file and tab.

## Config keys (`src/config.ini`, `[General]`)

`last_folder`, `recent_folders` (20, `||`-joined), `web_url`, `pdf_folder`, `pdf_filter`, `make_zip`, `selected_extensions`, `drive_url` (empty = Zip & Drive opens no browser). `[ProcessLog]` gains a timestamped line per action.

## Verified 2026-10-30

- `timeout 6 python3 main.py` → window stays up until killed (exit 124).
- A stubbed regenerator under `mainloop()`: both messagebox calls ran on the main thread.

## The worker (`worker/`, LOOSE-workers-convert-rest)

The same pipeline, on the bus, as `Worker-CRAWLER` in [POD.workers](../../../../../../POD.workers/README.md):

```
…/crawler/outgoing/job ─▶ apk_worker_crawler.run_job_agent (own MQTT session, network thread)
  {"job_id", "name", "content_b64": <.zip> | "files": [{path, text|content_b64}],
   "extensions"?, "respect_gitignore"?}
                            └─▶ job lane thread: crawl_job.handle_job
                                  safe paths + ceilings ([crawler] in worker/config.ini)
                                  stage under /tmp/crawl-*/in/<name>/ ─▶ Crawler + DataSaver + extractor
                                  read MAP.txt, EVERYTHING.py.LOG, comments, Crawl.log; rm the stage
…/crawler/incoming/result ◀── {"schema":1, "job_id", "tool":"CAPTURE.crawler", "ok", "error", "elapsed_ms",
                               "result": {name, files_in, files_crawled, map, everything, comments, log}}
```

The job carries the folder (a `.zip` or a file list); the worker has no host mount. A path that is
absolute or climbs out with `..`, and a zip symlink, are refused; the upload, unpacked bytes, file
count and answer size each have a ceiling. On the Python runner (`apk_plugin_runner`), so config,
last will, self test and the retained `incoming/api` (`kind: worker`) come with it. Tests:
`tests/test_worker.py`.

No ports. The desktop app itself speaks no MQTT.
