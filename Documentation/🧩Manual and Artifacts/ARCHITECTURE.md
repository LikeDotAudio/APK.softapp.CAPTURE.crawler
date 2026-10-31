# Architecture — CAPTURE.crawler

How to use it and how it works inside. A Tk desktop app ("Thick crawler"): crawl a folder into one reviewable log, extract its comments, rebuild a folder from a log, plus a set of conversion tabs.

← [Wiki home](../README.md)

## Use

```bash
python3 installation.py     # pip install --user -r requirements.txt; writes ~/.local/share/applications/Crawler.desktop
./run_crawler.sh            # or: python3 main.py   (run_crawler.bat on Windows)
```

It must run from an APK.audio checkout: `src/styles.py` reads the accent from `contracts/tokens/brand.json` at the monorepo root.

## Entry points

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

No ports, no MQTT.
