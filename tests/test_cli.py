import os, subprocess, sys


def run(cwd, *args):
    return subprocess.run([sys.executable, "-m", "minivcs.cli", *args], cwd=cwd, capture_output=True, text=True)


def test_init_commit_log(tmp_path):
    r = run(tmp_path, "init")
    assert r.returncode == 0
    (tmp_path / "a.txt").write_text("hello\n")
    run(tmp_path, "add", "a.txt")
    r = run(tmp_path, "commit", "-m", "first")
    assert r.returncode == 0
    r = run(tmp_path, "log")
    assert "first" in r.stdout