import hashlib
import json
import os


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()


def hash_object(obj):
    return sha256_bytes(canonical(obj))


class ObjectStore:
    def __init__(self, root):
        self.root = root
        self.dir = os.path.join(root, ".minivcs", "objects")

    def put(self, obj):
        h = hash_object(obj)
        path = os.path.join(self.dir, h[:2], h[2:])
        os.makedirs(os.path.dirname(path), exist_ok=True)
        if not os.path.exists(path):
            with open(path, "wb") as f:
                f.write(canonical(obj))
        return h

    def get(self, h):
        path = os.path.join(self.dir, h[:2], h[2:])
        with open(path, "rb") as f:
            return json.loads(f.read().decode())

    def exists(self, h):
        path = os.path.join(self.dir, h[:2], h[2:])
        return os.path.exists(path)