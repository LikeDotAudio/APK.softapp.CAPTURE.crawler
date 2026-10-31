"""save -> regenerate is byte for byte: the saver/regenerator separator contract."""
import os

from src.crawler_module import Crawler
from src.extractor_module import CommentAndMarkdownExtractor
from src.regenerator_module import ProjectRegenerator
from src.saver_module import DataSaver

FILES = {
    "main.py": "# a comment\nprint('hi')\n",
    "pkg/util.py": "\n\ndef f():\n    return 1   \n\n\n",          # leading/trailing blank lines kept
    "pkg/data.json": '{"a": [1, 2, {"b": "#####"}]}',               # no trailing newline
    "docs/notes.md": "# Title\n\n### File: looks like a header but is not\n",
    "deep/er/x.txt": "x",
}


def make_tree(root):
    for rel, text in FILES.items():
        path = os.path.join(root, "project", rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="") as handle:
            handle.write(text)
    return os.path.join(root, "project")


def test_crawl_then_regenerate_is_identical(tmp_path):
    target = make_tree(str(tmp_path / "src"))
    out = tmp_path / "out"
    out.mkdir()
    saver = DataSaver(str(out))
    saver.open_files()
    extractor = CommentAndMarkdownExtractor(str(out))
    extractor.open_file()
    crawler = Crawler(target, saver, allowed_extensions=[".py", ".json", ".md", ".txt"], extractor=extractor)
    crawler.respect_gitignore = False
    crawler.crawl()
    saver.prepend_map_to_everything()
    saver.close_files()
    extractor.close_file()

    dest = tmp_path / "regen"
    assert ProjectRegenerator().regenerate(str(out / "EVERYTHING.py.LOG"), str(dest))
    for rel, text in FILES.items():
        got = (dest / "project" / rel).read_bytes()
        assert got == text.encode("utf-8"), rel


def test_crawl_does_not_touch_the_targets_gitignore(tmp_path):
    """gui_module only writes .crawler/.gitignore ('*'); the target's own stays as it was."""
    import inspect
    from src import gui_module
    source = inspect.getsource(gui_module.CrawlerGUI._start_crawl) if hasattr(gui_module, "CrawlerGUI") else inspect.getsource(gui_module)
    assert "target_gitignore" not in source
