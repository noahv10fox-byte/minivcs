import os
import json
import time


def find_root(start=None):
    cur = os.path.abspath(start or os.getcwd())
    while True:
        if os.path.isdir(os.path.join(cur, ".minivcs")):
            return cur
        parent = os.path.dirname(cur)
        if parent == cur:
            return None
        cur = parent


def init_repo(path):
    root = os.path.abspath(path)
    mv = os.path.join(root, ".minivcs")
    os.makedirs(os.path.join(mv, "objects"), exist_ok=True)
    os.makedirs(os.path.join(mv, "refs", "heads"), exist_ok=True)
    with open(os.path.join(mv, "HEAD"), "w") as f:
        f.write("ref: refs/heads/main\n")
    with open(os.path.join(mv, "index"), "w") as f:
        json.dump([], f)
    return root


def read_head(root):
    with open(os.path.join(root, ".minivcs", "HEAD")) as f:
        content = f.read().strip()
    if content.startswith("ref: "):
        ref = content[5:]
        ref_path = os.path.join(root, ".minivcs", ref)
        if os.path.exists(ref_path):
            with open(ref_path) as f:
                return f.read().strip() or None
        return None
    return content or None


def write_head_commit(root, commit_hash):
    head = open(os.path.join(root, ".minivcs", "HEAD")).read().strip()
    if head.startswith("ref: "):
        ref = head[5:]
        ref_path = os.path.join(root, ".minivcs", ref)
        os.makedirs(os.path.dirname(ref_path), exist_ok=True)
        with open(ref_path, "w") as f:
            f.write(commit_hash + "\n")
    else:
        with open(os.path.join(root, ".minivcs", "HEAD"), "w") as f:
            f.write(commit_hash + "\n")


def current_branch(root):
    head = open(os.path.join(root, ".minivcs", "HEAD")).read().strip()
    if head.startswith("ref: refs/heads/"):
        return head[len("ref: refs/heads/"):]
    return None


def set_branch(root, name):
    with open(os.path.join(root, ".minivcs", "HEAD"), "w") as f:
        f.write("ref: refs/heads/" + name + "\n")


def list_branches(root):
    d = os.path.join(root, ".minivcs", "refs", "heads")
    if not os.path.isdir(d):
        return []
    return sorted(os.listdir(d))


def create_branch(root, name, commit_hash):
    path = os.path.join(root, ".minivcs", "refs", "heads", name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write((commit_hash or "") + "\n")


def read_index(root):
    p = os.path.join(root, ".minivcs", "index")
    with open(p) as f:
        return json.load(f)


def write_index(root, entries):
    p = os.path.join(root, ".minivcs", "index")
    with open(p, "w") as f:
        json.dump(entries, f, indent=2)