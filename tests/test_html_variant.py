import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "duplicacy_pattern_visualizer_html.py"
EXAMPLE = ROOT / "examples" / "input.txt"

INCLUDED = [
    "data/",
    "data/documents/",
    "data/documents/notes.txt",
    "data/documents/report.pdf",
    "data/photos/",
    "data/photos/2024/",
    "data/photos/2024/img_0001.jpg",
    "data/photos/2024/img_0002.jpg",
    "data/photos/2024/img_0003.jpg",
]

EXCLUDED = [
    "data/cache/",
    "data/cache/thumbnails.db",
    "data/documents/~$report.pdf",
    "data/photos/2024/.DS_Store",
    "data/photos/2024/raw/",
    "data/photos/2024/raw/img_0001.dng",
    "data/tmp/",
    "data/tmp/scratch.bin",
]


def test_html_variant_keeps_included_and_drops_excluded_entries(tmp_path):
    shutil.copy(EXAMPLE, tmp_path / "input.txt")

    subprocess.run([sys.executable, str(SCRIPT)], cwd=tmp_path, check=True)

    lines = (tmp_path / "output.txt").read_text(encoding="utf-8").splitlines()
    assert lines == INCLUDED
    assert not set(lines) & set(EXCLUDED)


def test_html_variant_preserves_utf8_paths_in_c_locale(tmp_path):
    path = "data/caf\u00e9/\u6587\u6863\u5939/r\u00e9sum\u00e9.txt"
    log = f"2024-05-01 10:00:00.108 DEBUG PATTERN_INCLUDE {path} is included\n"
    (tmp_path / "input.txt").write_text(log, encoding="utf-8")

    env = dict(os.environ, LC_ALL="C", PYTHONUTF8="0", PYTHONCOERCECLOCALE="0")
    subprocess.run([sys.executable, str(SCRIPT)], cwd=tmp_path, env=env, check=True)

    assert (tmp_path / "output.txt").read_text(encoding="utf-8") == path + "\n"


@pytest.mark.skipif(shutil.which("node") is None, reason="the page's tests need Node.js")
def test_html_page_builds_the_tree():
    subprocess.run(["node", "--test", str(ROOT / "tests" / "tree.test.cjs")], check=True, timeout=30)
