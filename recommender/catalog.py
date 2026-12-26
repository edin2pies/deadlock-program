"""Read the locally cached Deadlock Wiki reference snapshot."""
import json
from functools import lru_cache
from pathlib import Path


@lru_cache(maxsize=1)
def load_catalog():
    return json.loads(Path(__file__).with_name("wiki_catalog.json").read_text(encoding="utf-8"))


def heroes():
    return load_catalog()["heroes"]


def items():
    return load_catalog()["items"]
