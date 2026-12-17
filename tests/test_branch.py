import os, subprocess, sys
from pathlib import Path


def run(cwd, *args):
    return subprocess.run([sys.executable, "-m", "minivcs.cli", *args], cwd=cwd, capture_output=True, text=True)


def test_branch_merge(tmp_path):
    run(tmp_path, "init")
    (tmp_path / "a.txt").write_text("line\n")
    run(tmp_path, "add", "a.txt")
    run(tmp_path, "commit", "-m", "base")
    run(tmp_path, "branch", "feature")
    run(tmp_path, "checkout", "feature")
    (tmp_path / "a.txt").write_text("line\nfeature\n")
    run(tmp_path, "add", "a.txt")
    run(tmp_path, "commit", "-m", "feat")
    run(tmp_path, "checkout", "main")
    r = run(tmp_path, "merge", "feature")
    assert r.returncode == 0
    assert "feature" in (tmp_path / "a.txt").read_text()