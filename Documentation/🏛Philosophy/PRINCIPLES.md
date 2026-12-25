# Principles — CAPTURE.crawler

The principles this code keeps, each pointed at the line that keeps it. Ecosystem rules are cited, not copied: [Refusal over fabrication](../../../../../../../Documentation/%F0%9F%8F%9BPhilosophy/Doctrine/readme.Refusal%20over%20fabrication.md), [Soft Apps](../../../../../../../Documentation/%F0%9F%8F%9BPhilosophy/Soft%20Apps/readme.Soft%20Apps.md).

← [Wiki home](../README.md)

| # | Principle | Kept by |
|---|---|---|
| 1 | **One thread owns the widgets.** | `src/gui_module.py:208` `_log`, `:256` `_crawl_thread`, `:300` `_regen_thread` |
| 2 | **One brand token, read not spelled.** | `src/styles.py:30`, `:45` |
| 3 | **No private defaults in source.** `drive_url` is empty. | `src/config_manager.py:115-119` |
| 4 | **The pipeline knows nothing of Tk.** | `src/*_module.py` imports |
| 5 | **Two ends of one contract.** Writer and reader share the separator. | `src/saver_module.py:23-30`, `tests/test_roundtrip.py` |
| 6 | **Prune during the walk.** | `src/crawler_module.py:70-80` |
| 7 | **Degrade a tab, not the app.** | `src/tabs/PdfToMd/converter.py`, `src/tabs/WebCrawler/web_crawler_tab.py` |
| 8 | **One owner per capability.** Web copying is CAPTURE.WebScraper's. | `src/tabs/WebCrawler/web_crawler_tab.py` |
| 9 | **An upload is untrusted.** | `worker/crawl_job.py:115`, `:184-220`; `tests/test_worker.py` |

## Where the code falls short
- A crawl deletes `__pycache__` folders in the target (`src/crawler_module.py:58-65`).
- The dump leaves out `__init__.py` (`src/crawler_module.py:108`), so a rebuild is not complete.
- The regenerator writes any path in the dump, also outside the chosen folder (`src/regenerator_module.py:91`).
- The zip is written beside the output folder, but the drive button looks inside it (`src/zipper_module.py:24-25`, `src/gui_module.py:346-355`).
- `GitIgnoreMatcher` reads only the root `.gitignore`.
