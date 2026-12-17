import difflib


def unified_diff(old_text, new_text, fromfile="a", tofile="b"):
    old = old_text.splitlines(keepends=True)
    new = new_text.splitlines(keepends=True)
    return "".join(difflib.unified_diff(old, new, fromfile=fromfile, tofile=tofile))