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
| Job | `job_id`, optional `name`, `filename`; `content_b64` (zip) or `files` `[{path, text or content_b64}]`; optional `extensions`, `respect_gitignore` (default `true`) | `worker/crawl_job.py:149-230`, `:278-300` |
| Result | `schema` 1, `job_id`, `tool` `CAPTURE.crawler`, `ok`, `result` (`name`, `files_in`, `files_crawled`, `map`, `everything`, `comments`, `log`), `error`, `elapsed_ms` | `worker/crawl_job.py` |
| Busy | four jobs wait (`JOB_QUEUE`) | `worker/apk_worker_crawler.py:39`, `:110` |
| Path rule | no absolute path, no `..`, no NUL; zip symlinks refused | `worker/crawl_job.py:115-128`, `:197` |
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
