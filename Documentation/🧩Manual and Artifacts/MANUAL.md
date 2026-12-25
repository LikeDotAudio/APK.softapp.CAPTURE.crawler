# Manual — CAPTURE.crawler

← [Wiki home](../README.md)

## Purpose
Capture Crawler (title `Py Crawl`) reads a source folder and writes one readable dump of it, a map and a list of comments. It can build files again from the dump. It also has some file converters.

## Before you start
1. Use an APK.audio checkout. The program reads the brand colour file and stops without it.
2. Use Python 3 with tkinter.
3. Make a copy of important folders first.

WARNING: A crawl **deletes every `__pycache__` folder** in the target folder.

## Install and start
1. Run the installer.

```bash
python3 SRC/installation.py
```

2. Start the program.

```bash
SRC/run_crawler.sh
```

## Crawl a folder
1. Open tab **1. SELECT FOLDER**.
2. Select the folder.
3. Select **SELECT THIS FOLDER**.
4. Open tab **2. FILE TYPES**.
5. Select the file types.
6. Set **RESPECT .GITIGNORE** and **ZIP OUTPUT** as you need.
7. Select **START CRAWL**.
8. Read the result on tab **3. VIEW LOGS**.

![File types tab with three file types selected](../%F0%9F%93%B8Shots/crawler-types.png)

*The file types of a small sample folder made for these pictures.*

![View logs tab with Crawl.log and MAP.txt](../%F0%9F%93%B8Shots/crawler-logs.png)

*Crawl.log and MAP.txt after the crawl.*

The output is in `<target>/.crawler/<folder>-<time>/`. A `.gitignore` in `.crawler/` hides it from git.

NOTE: The zip file is beside the output folder, not in it. The button **FIND ZIP AND OPEN GOOGLE DRIVE** looks in the output folder, so it does not find the zip.

## Build files again
CAUTION: Regeneration overwrites files with the same name without a question.

WARNING: Load only a dump that you trust. A path in a dump can write outside the folder that you choose.

1. Open tab **5. REGENERATE**.
2. Select **LOAD LOG FILE**.
3. Choose `EVERYTHING.py.LOG`.
4. Select **REGENERATE PROJECT**.
5. Choose an empty folder.

![Regenerate tab with a loaded dump](../%F0%9F%93%B8Shots/crawler-regen.png)

*A loaded dump of the sample folder.*

CAUTION: The dump does not hold `__init__.py` files, other file types, or folders that start with a dot. A rebuilt project is not complete.

## Other tabs
| Tab | Use |
|---|---|
| 4. VISUAL EXPLORER | A graph of the code. |
| 6. WEB CRAWLER | Copy a website with CAPTURE.WebScraper. Output goes to `scrapes/` in the start folder. |
| 7. PDF TO MD | Make Markdown from PDF files. |
| 8 to 11 | Convert CSV, JSON, YAML and XML. |

## Use the bus worker
1. Start the stack in `Docker/`.
2. Publish a job to `APK.audio/System/Protocols/crawler/outgoing/job`.
3. Read the reply on `APK.audio/System/Protocols/crawler/incoming/result`.

## Troubleshooting
| Problem | Cause | Action |
|---|---|---|
| The program stops at start with `brand.json` | It is not in an APK.audio checkout. | Run it from the monorepo. |
| The Web Crawler tab does nothing | `apk_webscraper` is not installed. | Run the installer. |
| The PDF tab is off | PyMuPDF is not installed. | Install `pymupdf4llm` 0.3.4. |
| The worker says `busy` | Four jobs wait. | Send the job again later. |

## Limits
- Only text types go into the dump.
- The crawler reads only the root `.gitignore`.
- Worker limits: 8 MiB upload, 5000 files, 16 MiB unpacked, 48 MiB reply.
