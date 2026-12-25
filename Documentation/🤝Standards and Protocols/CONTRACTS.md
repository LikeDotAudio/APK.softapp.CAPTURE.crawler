# Contracts — CAPTURE.crawler

← [Wiki home](../README.md)

Paths are relative to `SRC/`.

## Manifest
| Key | Value | Kept by |
|---|---|---|
| `name` / `category` / `group` | `Capture Crawler` / `CAPTURE` / `Ingest & Capture` | `../display.json` |
| `entry` / `tech` | `SRC/main.py` / `python` | `../display.json` |
| `requires` | plugin `crawler`, service `broker` | `../display.json` |

## Crawl output (in `<target>/.crawler/<folder>-<YYYYmmddHHMMSS>/`)
| File | Content | Kept by |
|---|---|---|
| `MAP.txt` | tree map with imports, functions and JSON keys | `src/crawler_module.py` |
| `EVERYTHING.py.LOG` | every allowed text file | `src/saver_module.py` |
| `EXTRACTED_COMMENTS_AND_DOCS.LOG` | comments and Markdown | `src/extractor_module.py` |
| `Crawl.log` | run log | `src/saver_module.py` |
| `.crawler/.gitignore` | `*` | `src/gui_module.py:243-248` |
| `<output folder>.zip` | beside the folder, with ZIP OUTPUT | `src/zipper_module.py:24-25` |

## Dump format
| Item | Value | Kept by |
|---|---|---|
| `SEPARATOR` | 37 `#` | `src/saver_module.py:23` |
| Block | separator, `### File: <path>`, separator, content, `BLOCK_TAIL` (two newlines) | `src/saver_module.py:24-30` |
| Reader | splits on `BLOCK_PATTERN` | `src/regenerator_module.py` |
| Text types | `.py .csv .ini .md .json .txt .xml .html .css .js .yml .yaml .cs .sln .csproject` | `src/crawler_module.py:139` |

## config.ini (`src/config.ini`, untracked, seeded from `config.ini.example`)
`[General]` keys: `last_folder`, `recent_folders`, `make_zip`, `selected_extensions`, `web_url`, `pdf_folder`, `pdf_output_folder`, `pdf_filter`, `drive_url` (empty by default, `src/config_manager.py:115-119`). `[ProcessLog]` gets a dated line for each run.

## MQTT worker
| Item | Value | Kept by |
|---|---|---|
| Job topic (QoS 1, not retained) | `APK.audio/System/Protocols/crawler/outgoing/job` | `worker/apk_worker_crawler.py:102`, `:154` |
| Result topic (QoS 1, not retained) | `APK.audio/System/Protocols/crawler/incoming/result` | `worker/apk_worker_crawler.py:106`, `:146` |
| Retained `.../crawler/incoming/api` and `/config` | published by the runner | `worker/apk_worker_crawler.py:244`, `worker/config.ini` |
| Job | `job_id`, optional `name`, `filename`; `content_b64` (zip) or `files` `[{path, text or content_b64}]`; optional `extensions`, `respect_gitignore` (default `true`) | `worker/crawl_job.py:149-181`, `:221-227`, `:278-310` |
| Result | `schema` 1, `job_id`, `tool` `CAPTURE.crawler`, `ok`, `result` (`name`, `files_in`, `files_crawled`, `map`, `everything`, `comments`, `log`), `error`, `elapsed_ms` | `worker/crawl_job.py` |
| Busy | four jobs wait (`JOB_QUEUE`) | `worker/apk_worker_crawler.py:39`, `:110` |
| Path rule | no absolute path, no `..`, no NUL; zip symlinks refused | `worker/crawl_job.py:115-127`, `:196-197` |
| Limits | `max_job_bytes` 8388608, `max_files` 5000, `max_unpacked_bytes` 16777216, `max_result_bytes` 50331648 | `worker/config.ini`, `worker/crawl_job.py:66-71` |
| Telemetry | `GET /status`, `GET /telemetry` on `127.0.0.1:8232`; `APK_TELEMETRY_PORT` | `worker/agent.toml` |

## Container
| Item | Value | Kept by |
|---|---|---|
| Name / project | `Worker-CRAWLER` / `workers` | `../Docker/docker-compose.yml:20-30` |
| Hardening | `cap_drop: [ALL]`, `read_only: true`, no published port | `../Docker/docker-compose.yml:36-38` |
| Environment | `APK_POD`, `MQTT_HOST`, `MQTT_PORT`, `APK_MQTT_USERNAME`, `APK_MQTT_PASSWORD`, `APK_NODE`, `APK_IMAGE_REV` | `../Docker/docker-compose.yml:49-56` |
| SDK | tag `sdk-v2.5` | `../Docker/Dockerfile` |

NOTE: The code passes `pod="POD.THIN"` to the runner (`worker/apk_worker_crawler.py:245`), and the compose file sets `APK_POD: POD.workers`.

## Environment variables of the desktop program and the tests

| Name | Effect | Kept by |
|---|---|---|
| `APK_DEBUG` | `1` shows the traceback of an error that has no catalogue text | `cli_problems.py:136` |
| `APK_PLUGIN_RUNNER_PATH` | folder of `apk_plugin_runner` for a run outside the image | `worker/apk_worker_crawler.py:45` |
| `APK_WEBSCRAPER_SRC` | folder of `apk_webscraper` for the web tab test | `tests/test_web_tab.py:15` |

## Command line errors

`cli_problems.guarded(main)` turns a common mistake into a problem code and exit 1: `config_invalid`, `file_unreadable`, `bad_json`, `bad_input`, `timeout`, `fetch_failed`, `script_error`. A stop by the keyboard exits 130 (`cli_problems.py:129-131`).

## Desktop start and install

| Item | Contract | Kept by |
|---|---|---|
| `run_crawler.sh` | runs `.venv/bin/python main.py`, else `/usr/bin/python3 main.py` | `run_crawler.sh` |
| `installation.py` | makes `.venv` with system site packages, installs `requirements.txt` and `CAPTURE.WebScraper` (the sibling checkout, else its repository), writes the desktop launcher | `installation.py:20-43`, `:46-81` |
| `Crawler.desktop` | a template; `@PROJECT_DIR@` is replaced; the installer does not change it | `Crawler.desktop` |

## Other tabs: files in and out

| Tab | Contract | Kept by |
|---|---|---|
| JSON to CSV | nested keys joined with `.`; the first list in an object becomes rows; column order is first-seen | `src/tabs/json_to_csv_tab.py:72-123` |
| JSON converter | JSON to `yaml`, or to `xml` with the root element `root` | `src/tabs/json_converter_tab.py:68` |
| PDF to MD | `<name>.md` beside the PDF, or under the output folder | `src/tabs/PdfToMd/converter.py:167-175` |
| Web crawler | calls `apk_webscraper.crawl()`, so `robots.txt`, rate limit, `.provenance.json` and `INDEX.json` are those of CAPTURE.WebScraper | `src/tabs/WebCrawler/web_crawler_tab.py:129-131` |

## Dump, map and crawl rules

| Rule | Kept by |
|---|---|
| A path in a dump is used as written when the folder is rebuilt: nothing keeps it inside the destination, and file content that looks like a block header starts a new file. Regenerate only a dump you trust. | `src/regenerator_module.py:47-104` |
| The separator is also written out a third time, in the Regenerate tab | `src/tabs/regenerate_tab.py:141`, `:319` |
| Skipped folders: `crawl`, `.crawler`, 14-digit names, names that start with a dot, ignored ones | `src/crawler_module.py:74-81` |
| A crawl deletes each `__pycache__` folder in the target, and leaves out `__init__.py` | `src/crawler_module.py:59-68`, `:108` |
| Map lines: `(Lines: n)` on a file; `-> Import:`, `-> Class:`, `-> Function:`, `-> Key:` under it. The Visual Explorer reads them back. | `src/crawler_module.py:129`, `src/tabs/visual_explorer/data_mixin.py:158-195` |
| A JSON summary shows at most 10 keys | `src/file_processor_module.py:41-55` |
| Comments are extracted for `.py`, `.js`, `.cs`, `.css`, `.cpp`, `.c`, `.h`, `.html`, `.xml`; Markdown is copied whole | `src/extractor_module.py:47-127` |
| `.gitignore`: only the root file is read | `src/utils_module.py:33-52` |

## Desktop settings and files

| Item | Contract | Kept by |
|---|---|---|
| Lists in `config.ini` | `recent_folders` (20 at most) and `selected_extensions` are joined with `\|\|` | `src/config_manager.py:57-58`, `:105-113` |
| `[ProcessLog]` key | `%Y-%m-%d_%H-%M-%S` | `src/config_manager.py:121-129` |
| Brand tokens | `contracts/tokens/brand.json`: `accent.hex`, `accentHover.hex`; found by walking up; no fallback | `src/styles.py:30-59` |
| File type groups and size colours | 10, 50 and 100 MB | `src/tabs/file_types_tab.py:42-57`, `:82-88` |
| CSV to JSON roles | `Hierarchical Key`, `Sub Key`, `Simple Value`, `Value as Key`, `Key Name and Value`, `Skip`; root key `root`, part name `parts` | `src/tabs/csv_to_json_tab.py:146`, `:254-259`, `:345` |
| JSON to XML | values are not escaped | `src/tabs/json_converter_tab.py:52-66` |
| Visual Explorer layout file | JSON `{node id: {x, y}}` | `src/tabs/visual_explorer/persistence_mixin.py:8-52` |
| PDF filter | comma list; a part with `*`, `?` or `[` is a glob, else a substring | `src/tabs/PdfToMd/converter.py:54-89` |
| PDF with text | at least 20 characters a page on 10 % of pages (at least one page) | `src/tabs/PdfToMd/converter.py:110-154` |
| Python requirements | pinned; `pymupdf4llm` 0.3.4 on purpose | `requirements.txt` |
| `main.py` | takes no argument | `main.py` |

## Worker details

| Rule | Kept by |
|---|---|
| The `busy` answer has no `schema` key | `worker/apk_worker_crawler.py:110-114` |
| `extensions` entries are lower-cased and get a leading dot | `worker/crawl_job.py:221-227` |
| `name` is reduced to `A-Za-z0-9._ -`, at most 80 characters, default `upload` | `worker/crawl_job.py:130-137` |
| A payload over `max_job_bytes` x 4/3 + 64 KiB is refused before it is parsed | `worker/crawl_job.py:281-283` |
| Staging is a temporary folder that is removed before the answer; staging paths are removed from the text | `worker/crawl_job.py:233-275` |
| SDK commit is checked at build | `../Docker/Dockerfile:26-31` |

## Audit coverage

Read in full: all first-party Python under `SRC/` (entry, pipeline modules, all tabs, the Visual Explorer mixins, the worker, the tests), `worker/config.ini`, `worker/agent.toml`, `config.ini.example`, `requirements.txt`, the launch scripts and desktop template, the Docker files and ignore files, `display.json`, `README.md`. Not read: `crawler_icon.svg`, the licence. The tests were not run and no container was built.
