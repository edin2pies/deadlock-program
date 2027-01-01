"""Read the locally cached Deadlock Wiki reference snapshot."""
import json
from functools import lru_cache
from pathlib import Path


CATALOG_PATH = Path(__file__).with_name("wiki_catalog.json")


@lru_cache(maxsize=1)
def _read_catalog(modified_ns):
    return json.loads(CATALOG_PATH.read_text(encoding="utf-8"))


def load_catalog():
    return _read_catalog(CATALOG_PATH.stat().st_mtime_ns)


def heroes():
    return load_catalog()["heroes"]


def items():
    return load_catalog()["items"]
