"""The crawl worker's job, with no broker: worker/crawl_job.handle_job (LOOSE-workers-convert-rest)."""
import base64
import io
import json
import os
import re
import stat
import sys
import zipfile

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "worker"))
import crawl_job  # noqa: E402
from src.regenerator_module import ProjectRegenerator  # noqa: E402

LIMITS = crawl_job.settings({})
FILES = {
    "main.py": "# a comment\nprint('hi')\n",
    "pkg/util.py": "\n\ndef f():\n    return 1   \n\n\n",
    "pkg/data.json": '{"a": [1, 2]}',
    "docs/notes.md": "# Title\n\nprose\n",
}


def job(**body):
    return json.dumps(body).encode()


def files_job(job_id="j1", **extra):
    return job(job_id=job_id, name="project", files=[{"path": p, "text": t} for p, t in FILES.items()], **extra)


def zip_bytes(entries):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for name, text in entries.items():
            zf.writestr(name, text)
    return buf.getvalue()


def test_a_files_job_is_crawled_and_answered_under_its_id():
    out = crawl_job.handle_job(files_job(), LIMITS)
    assert out["ok"] is True, out
    assert out["job_id"] == "j1" and out["tool"] == "CAPTURE.crawler" and out["schema"] == 1
    r = out["result"]
    assert r["files_in"] == 4 and r["files_crawled"] == 4
    assert "### File: project/pkg/util.py" in r["everything"]
    assert "main.py (Lines: 2)" in r["map"]
    assert "# a comment" in r["comments"] and "prose" in r["comments"]
    assert "/tmp" not in r["log"] and "crawl-" not in r["log"], "the staging path leaked"


def test_the_dump_regenerates_the_files_byte_for_byte(tmp_path):
    out = crawl_job.handle_job(files_job(), LIMITS)
    log = tmp_path / "EVERYTHING.py.LOG"
    log.write_text(out["result"]["everything"], encoding="utf-8")
    assert ProjectRegenerator().regenerate(str(log), str(tmp_path / "regen"))
    for rel, text in FILES.items():
        assert (tmp_path / "regen" / "project" / rel).read_bytes() == text.encode()


def test_a_zip_job_is_the_same_as_its_files():
    a = crawl_job.handle_job(files_job(), LIMITS)["result"]
    z = base64.b64encode(zip_bytes(FILES)).decode()
    b = crawl_job.handle_job(job(job_id="z", filename="project.zip", content_b64=z), LIMITS)
    assert b["ok"] is True, b
    strip = lambda s: re.sub(r"\d{4}-\d\d-\d\d \d\d:\d\d:\d\d", "T", s)  # noqa: E731
    assert strip(b["result"]["everything"]) == strip(a["everything"])
    assert b["result"]["name"] == "project"


def test_extensions_narrow_the_crawl():
    out = crawl_job.handle_job(files_job(extensions=["md"]), LIMITS)
    assert out["result"]["files_crawled"] == 1
    assert "### File: project/docs/notes.md" in out["result"]["everything"]


def test_the_staging_folder_is_removed(tmp_path, monkeypatch):
    monkeypatch.setattr(crawl_job.tempfile, "tempdir", str(tmp_path))
    crawl_job.handle_job(files_job(), LIMITS)
    assert list(tmp_path.iterdir()) == []


@pytest.mark.parametrize("path", ["/etc/passwd", "../up.py", "a/../../up.py", "C:/x.py", ""])
def test_a_path_that_leaves_the_folder_is_refused(path):
    out = crawl_job.handle_job(job(job_id="p", files=[{"path": path, "text": "x"}]), LIMITS)
    assert out["ok"] is False and out["job_id"] == "p", out


def test_a_zip_slip_member_is_refused():
    z = base64.b64encode(zip_bytes({"../evil.py": "x"})).decode()
    out = crawl_job.handle_job(job(job_id="s", content_b64=z), LIMITS)
    assert out["ok"] is False and "leaves the folder" in out["error"]


def test_a_symlink_member_is_refused():
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        info = zipfile.ZipInfo("link")
        info.external_attr = (stat.S_IFLNK | 0o777) << 16
        zf.writestr(info, "/etc/passwd")
    out = crawl_job.handle_job(job(job_id="l", content_b64=base64.b64encode(buf.getvalue()).decode()), LIMITS)
    assert out["ok"] is False and "symlink" in out["error"]


def test_a_zip_bomb_stops_at_the_unpacked_ceiling():
    limits = dict(LIMITS, max_unpacked_bytes=1000)
    z = base64.b64encode(zip_bytes({"big.txt": "0" * 100000})).decode()
    out = crawl_job.handle_job(job(job_id="b", content_b64=z), limits)
    assert out["ok"] is False and "unpacks to more than 1000" in out["error"]


def test_bad_jobs_are_answered_not_dropped():
    assert crawl_job.handle_job(b"not json", LIMITS)["job_id"] is None
    assert crawl_job.handle_job(job(files=[]), LIMITS)["ok"] is False
    out = crawl_job.handle_job(job(job_id="e"), LIMITS)
    assert out["ok"] is False and out["job_id"] == "e" and "no files" in out["error"]
    out = crawl_job.handle_job(job(job_id="b64", content_b64="%%%"), LIMITS)
    assert out["ok"] is False and "base64" in out["error"]
    out = crawl_job.handle_job(job(job_id="nz", content_b64=base64.b64encode(b"plain").decode()), LIMITS)
    assert out["ok"] is False and "not a .zip" in out["error"]


def test_an_oversized_job_or_result_is_refused():
    out = crawl_job.handle_job(files_job(), dict(LIMITS, max_job_bytes=10))
    assert out["ok"] is False and "over 10 bytes" in out["error"]
    out = crawl_job.handle_job(files_job(), dict(LIMITS, max_result_bytes=100))
    assert out["ok"] is False and "narrow it" in out["error"]


def test_the_ceilings_come_from_config_ini():
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    import configparser
    cp = configparser.ConfigParser()
    cp.read(os.path.join(here, "worker", "config.ini"))
    got = crawl_job.settings({s: dict(cp[s]) for s in cp.sections()})
    assert got == {"max_job_bytes": 8388608, "max_files": 5000,
                   "max_unpacked_bytes": 16777216, "max_result_bytes": 50331648}
    with pytest.raises(ValueError):
        crawl_job.settings({"crawler": {"max_files": "0"}})


def test_the_result_shape_is_pinned():
    out = crawl_job.handle_job(files_job(), LIMITS)
    assert sorted(out) == ["elapsed_ms", "error", "job_id", "ok", "result", "schema", "tool"]
    assert sorted(out["result"]) == ["comments", "everything", "files_crawled", "files_in", "log", "map", "name"]


def test_the_manifest_parses_and_reads_every_config_key():
    """worker/agent.toml — what the runner reads at start for the loopback
    telemetry (ROAD-3472) — parses, names port 8232 and lists every [crawler]
    key code reads. The runner by APK_PLUGIN_RUNNER_PATH or the monorepo's."""
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for path in (os.environ.get("APK_PLUGIN_RUNNER_PATH"),
                 os.path.join(here, *[".."] * 5, "POD.THICK", "DISCOVERY.Engine", "SRC", "RUNNER", "python")):
        if path and os.path.isdir(path) and path not in sys.path:
            sys.path.insert(0, path)
    runner = pytest.importorskip("apk_plugin_runner")
    with open(os.path.join(here, "worker", "agent.toml"), encoding="utf-8") as handle:
        manifest = runner.Manifest.parse(handle.read())
    assert (manifest.name, manifest.kind, manifest.telemetry_port) == (crawl_job.MODULE, "worker", 8232)
    with open(os.path.join(here, "worker", "config.ini"), encoding="utf-8") as handle:
        keys = runner.ini_to_json(handle.read())[crawl_job.MODULE].keys()
    assert manifest.unread_config_keys(keys) == 0
