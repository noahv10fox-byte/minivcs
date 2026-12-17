import argparse
import os
import time
import sys
from .repo import (find_root, init_repo, read_head, write_head_commit,
                   current_branch, set_branch, list_branches, create_branch,
                   read_index, write_index)
from .objects import ObjectStore
from .diff import unified_diff
from .merge import three_way_merge


def cmd_init(args):
    root = init_repo(args.path)
    print("Initialized empty minivcs repository in", root)


def get_root():
    root = find_root()
    if root is None:
        print("Not a minivcs repository", file=sys.stderr)
        sys.exit(1)
    return root


def cmd_add(args):
    root = get_root()
    store = ObjectStore(root)
    entries = read_index(root)
    entry_map = {e["path"]: e for e in entries}
    for path in args.paths:
        full = os.path.join(root, path)
        with open(full) as f:
            content = f.read()
        blob_hash = store.put({"type": "blob", "content": content})
        entry_map[path] = {"path": path, "blob": blob_hash}
    write_index(root, list(entry_map.values()))
    print("Added", ", ".join(args.paths))


def build_tree(root, entries):
    tree = {}
    for e in entries:
        tree[e["path"]] = e["blob"]
    return {"type": "tree", "entries": tree}


def cmd_commit(args):
    root = get_root()
    store = ObjectStore(root)
    entries = read_index(root)
    tree_hash = store.put(build_tree(root, entries))
    parent = read_head(root)
    parents = [parent] if parent else []
    commit = {
        "type": "commit",
        "tree": tree_hash,
        "parents": parents,
        "message": args.message,
        "author": "Ciberespai Team",
        "time": int(time.time()),
    }
    commit_hash = store.put(commit)
    write_head_commit(root, commit_hash)
    write_index(root, [])
    print("Committed", commit_hash[:12])


def resolve_commit(root, store, ref):
    heads_dir = os.path.join(root, ".minivcs", "refs", "heads")
    if os.path.exists(os.path.join(heads_dir, ref)):
        with open(os.path.join(heads_dir, ref)) as f:
            return f.read().strip()
    return ref


def get_commit(root, store, ref):
    ref = resolve_commit(root, store, ref)
    return store.get(ref), ref


def cmd_log(args):
    root = get_root()
    store = ObjectStore(root)
    cur = read_head(root)
    while cur:
        c = store.get(cur)
        print(cur[:12], c.get("message"))
        parents = c.get("parents", [])
        cur = parents[0] if parents else None


def cmd_branch(args):
    root = get_root()
    cur = read_head(root)
    if args.name:
        create_branch(root, args.name, cur)
        print("Created branch", args.name)
    else:
        for b in list_branches(root):
            mark = "*" if b == current_branch(root) else " "
            print(mark, b)


def cmd_checkout(args):
    root = get_root()
    store = ObjectStore(root)
    branch = args.target
    heads_dir = os.path.join(root, ".minivcs", "refs", "heads")
    if os.path.exists(os.path.join(heads_dir, branch)):
        set_branch(root, branch)
        commit_hash = open(os.path.join(heads_dir, branch)).read().strip()
    else:
        commit_hash = branch
        with open(os.path.join(root, ".minivcs", "HEAD"), "w") as f:
            f.write(commit_hash + "\n")
    if commit_hash:
        c = store.get(commit_hash)
        tree = store.get(c["tree"])
        for path, blob_hash in tree["entries"].items():
            blob = store.get(blob_hash)
            full = os.path.join(root, path)
            if os.path.dirname(path):
                os.makedirs(os.path.dirname(full), exist_ok=True)
            with open(full, "w") as f:
                f.write(blob["content"])
    print("Checked out", args.target)


def cmd_diff(args):
    root = get_root()
    store = ObjectStore(root)
    if len(args.refs) == 0:
        head = read_head(root)
        if not head:
            print("No commits")
            return
        c = store.get(head)
        tree = store.get(c["tree"])
        for path, blob_hash in tree["entries"].items():
            blob = store.get(blob_hash)
            full = os.path.join(root, path)
            if os.path.exists(full):
                with open(full) as f:
                    cur = f.read()
                if cur != blob["content"]:
                    print(unified_diff(blob["content"], cur, fromfile=path, tofile=path))
        return
    c1, _ = get_commit(root, store, args.refs[0])
    if len(args.refs) < 2:
        print("Need two refs")
        return
    c2, _ = get_commit(root, store, args.refs[1])
    t1 = store.get(c1["tree"])
    t2 = store.get(c2["tree"])
    paths = set(t1["entries"]) | set(t2["entries"])
    for p in sorted(paths):
        old = store.get(t1["entries"][p])["content"] if p in t1["entries"] else ""
        new = store.get(t2["entries"][p])["content"] if p in t2["entries"] else ""
        if old != new:
            print(unified_diff(old, new, fromfile=p, tofile=p))


def cmd_merge(args):
    root = get_root()
    store = ObjectStore(root)
    target = args.branch
    heads_dir = os.path.join(root, ".minivcs", "refs", "heads")
    target_commit = open(os.path.join(heads_dir, target)).read().strip() if os.path.exists(os.path.join(heads_dir, target)) else target
    ours_commit = read_head(root)

    def parents_of(h):
        if not h:
            return []
        c = store.get(h)
        return c.get("parents", [])

    ancestors = set()
    stack = [ours_commit]
    while stack:
        h = stack.pop()
        if h in ancestors:
            continue
        ancestors.add(h)
        stack.extend(parents_of(h))
    base = None
    stack = [target_commit]
    visited = set()
    while stack:
        h = stack.pop()
        if h in visited:
            continue
        visited.add(h)
        if h in ancestors:
            base = h
            break
        stack.extend(parents_of(h))

    def tree_of(commit_hash):
        if not commit_hash:
            return {}
        c = store.get(commit_hash)
        return store.get(c["tree"])["entries"]

    base_tree = tree_of(base)
    ours_tree = tree_of(ours_commit)
    theirs_tree = tree_of(target_commit)
    all_paths = set(base_tree) | set(ours_tree) | set(theirs_tree)
    for p in sorted(all_paths):
        base_content = store.get(base_tree[p])["content"] if p in base_tree else ""
        ours_content = store.get(ours_tree[p])["content"] if p in ours_tree else ""
        theirs_content = store.get(theirs_tree[p])["content"] if p in theirs_tree else ""
        if ours_content == theirs_content:
            merged = ours_content
        else:
            merged = three_way_merge(base_content, ours_content, theirs_content)
        full = os.path.join(root, p)
        if os.path.dirname(p):
            os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w") as f:
            f.write(merged)
        blob_hash = store.put({"type": "blob", "content": merged})
        entries = read_index(root)
        entries = [e for e in entries if e["path"] != p]
        entries.append({"path": p, "blob": blob_hash})
        write_index(root, entries)
    print("Merged", target, "- staged; run commit to finalize")


def cmd_status(args):
    root = get_root()
    print("On branch", current_branch(root))
    print("Staged:", len(read_index(root)))


def main():
    parser = argparse.ArgumentParser(prog="minivcs")
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("init")
    p.add_argument("path", nargs="?", default=".")
    p.set_defaults(func=cmd_init)

    p = sub.add_parser("add")
    p.add_argument("paths", nargs="+")
    p.set_defaults(func=cmd_add)

    p = sub.add_parser("commit")
    p.add_argument("-m", "--message", required=True)
    p.set_defaults(func=cmd_commit)

    p = sub.add_parser("log")
    p.set_defaults(func=cmd_log)

    p = sub.add_parser("branch")
    p.add_argument("name", nargs="?")
    p.set_defaults(func=cmd_branch)

    p = sub.add_parser("checkout")
    p.add_argument("target")
    p.set_defaults(func=cmd_checkout)

    p = sub.add_parser("diff")
    p.add_argument("refs", nargs="*")
    p.set_defaults(func=cmd_diff)

    p = sub.add_parser("merge")
    p.add_argument("branch")
    p.set_defaults(func=cmd_merge)

    p = sub.add_parser("status")
    p.set_defaults(func=cmd_status)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()