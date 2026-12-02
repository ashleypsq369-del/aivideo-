"""Single source of truth for all visual styling. Load from style_tokens.json."""
import json
from functools import lru_cache
from pathlib import Path

TOKEN_FILE = Path(__file__).resolve().parent / "style_tokens.json"


@lru_cache(maxsize=1)
def load_tokens() -> dict:
    return json.loads(TOKEN_FILE.read_text(encoding="utf-8"))


def theme(name: str = "auto") -> dict:
    """Return a theme dict. Values are RGB tuples (converted from lists)."""
    tokens = load_tokens()
    t = tokens["themes"].get(name) or tokens["themes"]["auto"]
    return {k: tuple(v) if isinstance(v, list) else v for k, v in t.items()}


def layout() -> dict:
    return load_tokens()["layout"]


def typography() -> dict:
    return load_tokens()["typography"]


def animation_settings(quality: str = "standard") -> dict:
    return load_tokens()["animation"].get(quality, load_tokens()["animation"]["standard"])
