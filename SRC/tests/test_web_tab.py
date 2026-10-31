"""The Web Crawler tab is a front end to CAPTURE.WebScraper (apk_webscraper), not a second scraper.

Needs apk_webscraper importable: installed (installation.py), or the sibling
checkout via APK_WEBSCRAPER_SRC / the monorepo layout for this test only. Skips
otherwise. No external request: a local http.server is the site."""
import http.server
import importlib
import os
import sys
import threading

import pytest

# tests/ -> SRC/ -> CAPTURE.crawler/ -> CAPTURE/, where the sibling stack sits.
SIBLING = os.environ.get("APK_WEBSCRAPER_SRC") or os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), "CAPTURE.WebScraper")
try:
    import apk_webscraper  # noqa: F401
except ImportError:
    if os.path.isdir(os.path.join(SIBLING, "apk_webscraper")):
        sys.path.insert(0, SIBLING)
apk_webscraper = pytest.importorskip("apk_webscraper")
tk = pytest.importorskip("tkinter")


def test_no_scraper_of_its_own():
    here = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src", "tabs", "WebCrawler")
    assert not os.path.exists(os.path.join(here, "downloader.py"))
    assert not os.path.exists(os.path.join(here, "parser.py"))
    source = open(os.path.join(here, "web_crawler_tab.py"), encoding="utf-8").read()
    assert "requests" not in source.split('"""', 2)[2] and "markdownify" not in source.split('"""', 2)[2]


def test_tab_drives_apk_webscraper(tmp_path):
    tab = importlib.import_module("src.tabs.WebCrawler.web_crawler_tab")
    assert tab.apk_webscraper is not None

    class H(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            pages = {"/": b"<html><body><a href='/a'>a</a></body></html>", "/a": b"<html><body>A</body></html>"}
            body = pages.get(self.path)
            self.send_response(200 if body else 404)
            self.send_header("Content-Type", "text/html")
            self.end_headers()
            self.wfile.write(body or b"")

        def log_message(self, *a):
            pass

    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        url = f"http://127.0.0.1:{server.server_address[1]}/"
        written, lines = [], []
        cfg = tmp_path / "c.ini"
        cfg.write_text("[DEFAULT]\nrequest_delay = 0.01\n")
        stats = tab.apk_webscraper.crawl(url, out=str(tmp_path), config_path=str(cfg),
                                         logger=lines.append, on_file=written.append)
        html_dir, md_dir = tab.output_paths(url, str(tmp_path))
        assert stats["pages"] == 2
        assert os.path.isfile(os.path.join(html_dir, "index.html.provenance.json"))
        assert any(p.startswith(md_dir) for p in written) and lines
    finally:
        server.shutdown()
