# Architecture — CAPTURE.crawler

← [Wiki home](../README.md)

```
main.py --> FolderCrawlerApp (gui_module) --> tabs
                 |
                 v thread
   crawler_module --> file_processor, saver, extractor --> zipper
   regenerator_module <-- EVERYTHING.py.LOG
MQTT job --> worker/apk_worker_crawler --> crawl_job (staging folder) --> the same pipeline --> result
```

| Path | What it is |
|---|---|
| `SRC/main.py` | Entry. |
| `SRC/src/` | GUI, pipeline and tabs. |
| `SRC/worker/` | Bus worker, its config and agent file. |
| `SRC/tests/` | `python3 -m pytest -q SRC/tests`, 22 tests. |
| `SRC/installation.py`, `run_crawler.sh`, `run_crawler.bat` | Install and start. |
| `Docker/` | Worker image and compose file. |
| `display.json` | Manifest for the OS walker. |

The eleven tabs are: Select Folder, File Types, View Logs, Visual Explorer, Regenerate, Web Crawler, PDF to MD, CSV to JSON, JSON to CSV, JSON Format, Pretty Print.
