# Part of the APK.audio project — http://APK.audio — made by Anthony Kuzub
# MIT Licence. Free, for everyone, for ever. Full text in LICENSE at the root.
"""One crawl job, read once and answered once — the whole tool, with no bus in it.

    job     {"job_id": "<caller's>", "name": "project",
             "filename": "project.zip", "content_b64": "<the .zip bytes>"}
            or, file by file,
            {"job_id": "...", "name": "project",
             "files": [{"path": "pkg/util.py", "text": "..."},
                       {"path": "logo.svg", "content_b64": "..."}]}
            optional: "extensions": [".py", ".md"]  (absent or null = every file),
                      "respect_gitignore": true      (the GUI's switch; default on)
    result  {"schema": 1, "job_id", "tool", "ok", "result", "error", "elapsed_ms"}
            result = {"name", "files_in", "files_crawled",
                      "map", "everything", "comments", "log"}

THE JOB CARRIES THE FILES (LOOSE-workers-convert-rest). The desktop tool crawls
a folder on the operator's disk and writes `<target>/.crawler/`; a worker has
no such folder and gets no host mount. So the files arrive in the job, are
staged in a private temporary directory under `/tmp` (the one writable path of
the worker's read-only root), crawled there by the SAME pipeline the GUI drives
(`src/crawler_module.py`, `saver_module.py`, `extractor_module.py` — none of
them imports Tk), and the four outputs come back as text in the result. The
staging directory is removed before the answer is sent.

AN UPLOAD IS UNTRUSTED. A path that is absolute, climbs out with `..`, or names
a drive is refused, not rewritten; a zip member that is a symlink is refused; the
decoded upload, the unpacked bytes and the file count each have a ceiling from
`config.ini` ([crawler]); a zip whose headers lie about sizes is caught by
counting what is actually decompressed.

`handle_job` never raises on input: a malformed, oversized or failed job is
answered `ok: false` with an `error`, under its `job_id` when it had one.
"""

from __future__ import annotations

import base64
import binascii
import io
import json
import os
import re
import shutil
import stat
import sys
import tempfile
import time
import zipfile
from typing import Any, Dict, List, Optional, Tuple

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from src.crawler_module import Crawler  # noqa: E402  (the GUI's own pipeline)
from src.extractor_module import CommentAndMarkdownExtractor  # noqa: E402
from src.saver_module import BLOCK_PATTERN, DataSaver  # noqa: E402

MODULE = "crawler"
TOOL = "CAPTURE.crawler"
SCHEMA = 1

# Used when config.ini does not say. config.ini's [crawler] is the source.
DEFAULTS = {
    "max_job_bytes": 8 * 1024 * 1024,
    "max_files": 5000,
    "max_unpacked_bytes": 16 * 1024 * 1024,
    "max_result_bytes": 48 * 1024 * 1024,
}

_NAME_OK = re.compile(r"[^A-Za-z0-9._ -]+")


class JobError(Exception):
    """A job refused for a reason the caller can act on."""


def settings(config: Dict[str, Dict[str, str]]) -> Dict[str, int]:
    """The ceilings from `[crawler]`, each a positive whole number, else the default."""
    section = config.get(MODULE) or {}
    out = {}
    for key, default in DEFAULTS.items():
        raw = section.get(key)
        try:
            value = int(str(raw).strip()) if raw is not None else default
        except ValueError:
            raise ValueError("config.ini [%s] %s = %r is not a whole number" % (MODULE, key, raw))
        if value <= 0:
            raise ValueError("config.ini [%s] %s = %d must be above zero" % (MODULE, key, value))
        out[key] = value
    return out


def job_id_of(payload: bytes) -> Any:
    """The `job_id` a job carries, or None — what every answer is filed under."""
    try:
        job = json.loads(payload)
    except Exception:                                   # noqa: BLE001
        return None
    if isinstance(job, dict):
        job_id = job.get("job_id")
        if isinstance(job_id, str) and job_id:
            return job_id
    return None


def failure(job_id: Any, error: str, started: float) -> Dict[str, Any]:
    """The runner's failure document (`apk_plugin_runner::jobs::failure`) plus `schema`."""
    return {"job_id": job_id, "tool": TOOL, "ok": False, "result": None,
            "error": error, "elapsed_ms": int((time.monotonic() - started) * 1000), "schema": SCHEMA}


def safe_relpath(raw: Any) -> str:
    """A relative POSIX path that stays inside the staging folder, or JobError."""
    if not isinstance(raw, str) or not raw.strip():
        raise JobError("a file has no path")
    path = raw.replace("\\", "/")
    if path.startswith("/") or re.match(r"^[A-Za-z]:", path):
        raise JobError("path %r is absolute; send it relative to the folder" % raw)
    parts = [p for p in path.split("/") if p not in ("", ".")]
    if not parts or any(p == ".." for p in parts):
        raise JobError("path %r leaves the folder" % raw)
    if any("\x00" in p for p in parts):
        raise JobError("path %r holds a NUL" % raw)
    return "/".join(parts)


def folder_name(job: Dict[str, Any]) -> str:
    """The crawled folder's name — the first component of every path in the dump."""
    raw = job.get("name")
    if not isinstance(raw, str) or not raw.strip():
        filename = job.get("filename")
        raw = os.path.splitext(os.path.basename(filename))[0] if isinstance(filename, str) else ""
    name = _NAME_OK.sub("_", (raw or "").strip()).strip(". ")
    return name[:80] or "upload"


def _b64(raw: Any, what: str) -> bytes:
    if not isinstance(raw, str):
        raise JobError("%s: content_b64 is not a string" % what)
    try:
        return base64.b64decode(raw, validate=True)
    except (binascii.Error, ValueError) as error:
        raise JobError("%s: content_b64 is not base64 (%s)" % (what, error))


def read_files(job: Dict[str, Any], limits: Dict[str, int]) -> List[Tuple[str, bytes]]:
    """(relative path, bytes) for every file the job carries, limits enforced."""
    if "content_b64" in job:
        archive = _b64(job["content_b64"], "the archive")
        if len(archive) > limits["max_job_bytes"]:
            raise JobError("the archive is %d bytes; at most %d" % (len(archive), limits["max_job_bytes"]))
        return unzip(archive, limits)
    files = job.get("files")
    if not isinstance(files, list) or not files:
        raise JobError("the job carries no files: send content_b64 (a .zip) or files [{path, text|content_b64}]")
    if len(files) > limits["max_files"]:
        raise JobError("%d files; at most %d" % (len(files), limits["max_files"]))
    out, total, seen = [], 0, set()
    for entry in files:
        if not isinstance(entry, dict):
            raise JobError("each file is {path, text|content_b64}")
        rel = safe_relpath(entry.get("path"))
        if rel in seen:
            raise JobError("path %r is sent twice" % rel)
        seen.add(rel)
        if "text" in entry:
            if not isinstance(entry["text"], str):
                raise JobError("%s: text is not a string" % rel)
            data = entry["text"].encode("utf-8")
        elif "content_b64" in entry:
            data = _b64(entry["content_b64"], rel)
        else:
            raise JobError("%s: neither text nor content_b64" % rel)
        total += len(data)
        if total > limits["max_job_bytes"]:
            raise JobError("the files are over %d bytes" % limits["max_job_bytes"])
        out.append((rel, data))
    return out


def unzip(archive: bytes, limits: Dict[str, int]) -> List[Tuple[str, bytes]]:
    """Every regular file in a .zip, read with the unpacked-bytes ceiling counted live."""
    try:
        zf = zipfile.ZipFile(io.BytesIO(archive))
    except zipfile.BadZipFile as error:
        raise JobError("content_b64 is not a .zip (%s)" % error)
    out, total, seen = [], 0, set()
    with zf:
        members = [m for m in zf.infolist() if not m.is_dir()]
        if len(members) > limits["max_files"]:
            raise JobError("%d files in the archive; at most %d" % (len(members), limits["max_files"]))
        for member in members:
            if stat.S_ISLNK(member.external_attr >> 16):
                raise JobError("%s is a symlink; the archive must hold files only" % member.filename)
            rel = safe_relpath(member.filename)
            if rel in seen:
                raise JobError("path %r is in the archive twice" % rel)
            seen.add(rel)
            chunks = []
            try:
                with zf.open(member) as handle:
                    while True:
                        chunk = handle.read(64 * 1024)
                        if not chunk:
                            break
                        total += len(chunk)
                        if total > limits["max_unpacked_bytes"]:
                            raise JobError("the archive unpacks to more than %d bytes" % limits["max_unpacked_bytes"])
                        chunks.append(chunk)
            except (zipfile.BadZipFile, RuntimeError, NotImplementedError, EOFError) as error:
                raise JobError("%s does not unpack (%s)" % (member.filename, error))
            out.append((rel, b"".join(chunks)))
    if not out:
        raise JobError("the archive holds no files")
    return out


def extensions_of(job: Dict[str, Any]) -> Optional[List[str]]:
    raw = job.get("extensions")
    if raw is None:
        return None
    if not isinstance(raw, list) or not all(isinstance(e, str) and e.strip() for e in raw):
        raise JobError("extensions is a list of strings such as [\".py\", \".md\"]")
    return [e.strip().lower() if e.strip().startswith(".") else "." + e.strip().lower() for e in raw]


def crawl(name: str, files: List[Tuple[str, bytes]], extensions: Optional[List[str]],
          respect_gitignore: bool) -> Dict[str, Any]:
    """Stage `files` under <tmp>/in/<name>/, run the GUI's pipeline, read back the four outputs."""
    stage = tempfile.mkdtemp(prefix="crawl-")
    try:
        target = os.path.join(stage, "in", name)
        out = os.path.join(stage, "out")
        os.makedirs(target)
        os.makedirs(out)
        for rel, data in files:
            path = os.path.join(target, *rel.split("/"))
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "wb") as handle:
                handle.write(data)

        saver = DataSaver(out)
        saver.open_files()
        extractor = CommentAndMarkdownExtractor(out)
        extractor.open_file()
        try:
            crawler = Crawler(target, saver, allowed_extensions=extensions, extractor=extractor)
            crawler.respect_gitignore = respect_gitignore
            crawler.crawl()
        finally:
            saver.close_files()
            extractor.close_file()
        # What file_types_tab does after a crawl: the map heads the dump.
        saver.prepend_map_to_everything()

        def read(leaf):
            with open(os.path.join(out, leaf), encoding="utf-8", errors="replace") as handle:
                # The staging path means nothing to the caller; the folder name does.
                return handle.read().replace(os.path.join(stage, "in") + os.sep, "")

        everything = read("EVERYTHING.py.LOG")
        return {
            "name": name,
            "files_in": len(files),
            "files_crawled": len(re.findall(BLOCK_PATTERN, everything)),
            "map": read("MAP.txt"),
            "everything": everything,
            "comments": read("EXTRACTED_COMMENTS_AND_DOCS.LOG"),
            "log": read("Crawl.log"),
        }
    finally:
        shutil.rmtree(stage, ignore_errors=True)


def handle_job(payload: bytes, limits: Dict[str, int]) -> Dict[str, Any]:
    """Answer one job. Always returns a result document; never raises on input."""
    started = time.monotonic()
    if len(payload) > limits["max_job_bytes"] * 4 // 3 + 64 * 1024:
        return failure(job_id_of(payload), "the job is %d bytes; at most %d of files (base64 grows them by a third)"
                       % (len(payload), limits["max_job_bytes"]), started)
    try:
        job = json.loads(payload)
    except Exception as error:                          # noqa: BLE001
        return failure(None, "the job is not JSON (%s)" % error, started)
    if not isinstance(job, dict):
        return failure(None, "the job is not a JSON object", started)
    job_id = job.get("job_id")
    if not isinstance(job_id, str) or not job_id:
        return failure(None, "the job has no job_id", started)
    try:
        files = read_files(job, limits)
        extensions = extensions_of(job)
        respect = job.get("respect_gitignore", True)
        if not isinstance(respect, bool):
            raise JobError("respect_gitignore is true or false")
        result = crawl(folder_name(job), files, extensions, respect)
    except JobError as error:
        return failure(job_id, str(error), started)
    except Exception as error:                          # noqa: BLE001
        return failure(job_id, "the crawl failed: %s: %s" % (type(error).__name__, error), started)
    answer = {"schema": SCHEMA, "job_id": job_id, "tool": TOOL, "ok": True, "result": result,
              "error": None, "elapsed_ms": int((time.monotonic() - started) * 1000)}
    size = len(json.dumps(answer))
    if size > limits["max_result_bytes"]:
        return failure(job_id, "the crawl came to %d bytes; at most %d — narrow it with extensions"
                       % (size, limits["max_result_bytes"]), started)
    return answer
