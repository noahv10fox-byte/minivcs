import os, tempfile
from minivcs.objects import ObjectStore


def test_put_get():
    with tempfile.TemporaryDirectory() as d:
        os.makedirs(os.path.join(d, ".minivcs", "objects"))
        store = ObjectStore(d)
        h = store.put({"type": "blob", "content": "hi"})
        assert store.exists(h)
        assert store.get(h)["content"] == "hi"
        h2 = store.put({"type": "blob", "content": "hi"})
        assert h == h2