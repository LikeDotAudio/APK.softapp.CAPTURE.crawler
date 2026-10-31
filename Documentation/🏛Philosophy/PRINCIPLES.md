# Principles — CAPTURE.crawler

The principles this code keeps, each pointed at the line that keeps it. Ecosystem rules are cited, not copied: [Refusal over fabrication](../../../../../../../Documentation/%F0%9F%8F%9BPhilosophy/Doctrine/readme.Refusal%20over%20fabrication.md), [Soft Apps](../../../../../../../Documentation/%F0%9F%8F%9BPhilosophy/Soft%20Apps/readme.Soft%20Apps.md), [A kind for a desktop application](../../../../../../../Documentation/%F0%9F%8F%9BPhilosophy/Soft%20Apps/A%20kind%20for%20a%20desktop%20application.md).

← [Wiki home](../README.md)

| # | Principle | Kept by |
|---|---|---|
| 1 | **One thread owns the widgets.** Crawl and regeneration run on daemon threads; every widget call, including the regeneration's closing messagebox, is handed back with `root.after(0, …)`. | `src/gui_module.py:215` `_log`, `:294–305` `_crawl_thread`, `:322`/`:325` `_regen_thread` |
| 2 | **One brand token, read not spelled.** Accent and hover come from `contracts/tokens/brand.json`, found by walking up to the monorepo root; no fallback colour, so a moved token is loud. | `src/styles.py:30`, `:45` |
| 3 | **No one's private defaults in source.** `drive_url` is empty unless the user sets it; "Zip & Drive" then opens nothing and says so. `config.ini` is untracked and seeded from `config.ini.example`. | `src/config_manager.py:115`, `:31–32`; `.gitignore` |
| 4 | **The pipeline knows nothing of Tk.** Crawler, processor, saver, extractor, regenerator and zipper import no tkinter; `gui_module` is the composition root. | `src/gui_module.py` header; `src/*_module.py` imports |
| 5 | **Two ends of one contract.** The saver's separator (37 `#` + `### File: <path>`) is what the regenerator splits on; a crawl can be rebuilt from `EVERYTHING.py.LOG`. | `src/saver_module.py:6`, `src/regenerator_module.py:47` |
| 6 | **Prune, don't filter late.** `.gitignore`d directories are skipped during the walk, not after it. | `src/crawler_module.py:77`, `:113` |
| 7 | **Degrade a tab, not the app.** Without PyMuPDF the PDF tab, without `apk_webscraper` the Web Crawler tab, disable themselves. | `src/tabs/PdfToMd/converter.py:27`, `src/tabs/WebCrawler/web_crawler_tab.py` |
| 8 | **One owner per capability.** Site crawling is CAPTURE.WebScraper's (robots, rate limit, provenance); USB listing is the SERIAL_COM plugin's. This app fronts the first and no longer duplicates the second. | `src/tabs/WebCrawler/web_crawler_tab.py`; no USB tab |
| 9 | **An upload is untrusted.** The worker refuses a path that leaves the staging folder and a zip symlink rather than rewriting them, counts unpacked bytes as it decompresses, and removes its staging folder before it answers. | `worker/crawl_job.py` `safe_relpath`, `unzip`, `crawl`; `tests/test_worker.py` |

## Where the code still falls short

- **It writes into the folder it crawls** — `.crawler/` only, self-ignored by its own `.gitignore` of `*`; the target's `.gitignore` is never edited.
- **`GitIgnoreMatcher` reads only the root `.gitignore`** and over-matches (`src/utils_module.py`).
- **Local colours.** Apart from the brand accent, the palette is literals in `src/styles.py` (dark only; no light theme).
- **The Web Crawler tab writes `scrapes/` into the launch directory.**
- `display.json` named `entry: main.py` (now `SRC/main.py`) without `tech`, so the OS walker lists a Tk app as `tech: "web"`.
