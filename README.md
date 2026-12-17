# minivcs

A small content-addressed version control system written in pure Python.
It stores blobs, trees and commits by content hash, supports branches,
three-way merge and a command line interface. It does not call git.

## Quick start

```sh
minivcs init
echo hello > a.txt
minivcs add a.txt
minivcs commit -m "first"
minivcs branch feature
minivcs checkout feature
echo world >> a.txt
minivcs add a.txt
minivcs commit -m "feature change"
minivcs checkout main
minivcs merge feature
```

## Limits

- Text files only; no binary diff.
- No remote repositories, hooks or pack files.
- Merge is line based and may leave conflict markers.
- Performance is not a goal.