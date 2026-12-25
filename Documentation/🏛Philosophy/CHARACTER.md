# Character — CAPTURE.crawler

← [Wiki home](../README.md)

This is a workshop tool: many drawers, a talkative log, and careful handling of uploads.

## The pipeline talks
The crawl logs emoji lines such as `[DELETING]` and `[APPENDING]` to the console (`src/crawler_module.py`). The file analyser says `Parsing! 🧐` in its debug line.

## One thread owns the widgets
Crawl and regeneration run on other threads and hand the screen work back to the main loop (`src/gui_module.py:256-330`).

## The worker does not trust an upload
> A path that is absolute, climbs out with `..`, or names a drive is refused, not rewritten
> — `worker/crawl_job.py:26-27`

The desktop regenerator does not have this check (`src/regenerator_module.py:91`). That is the sharpest difference between the two halves.

## Scars in the comments
The old code used `.strip()` on each rebuilt file and ate its own white space. A test now compares bytes:

> the old .strip() ate the file's own leading/trailing whitespace, so a regenerated file was never byte-identical.
> — `src/regenerator_module.py`

The output folder once edited the `.gitignore` of the target. It now writes its own inside `.crawler/`.

## A fixed look
One accent colour comes from the brand token file, with no fallback. A moved file stops the program loudly (`src/styles.py:45`).
