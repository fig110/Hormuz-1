"""
Tiny .env loader for secrets (CLAUDE.md secret-handling: .env is gitignored).

Usage:
    from env_loader import require_env
    key = require_env("EIA_API_KEY")

No third-party dependency. Reads <repo-root>/.env once on first call,
populates os.environ for any keys not already set, never overwrites
existing environment values. Surfaces a clear error if the key is
missing — does not echo the value.
"""
from __future__ import annotations

import os
from pathlib import Path

_REPO = Path(__file__).resolve().parents[2]
_LOADED = False


def _load_dotenv_once() -> None:
    global _LOADED
    if _LOADED:
        return
    _LOADED = True
    dotenv = _REPO / ".env"
    if not dotenv.exists():
        return
    for raw in dotenv.read_text().splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if "=" not in line:
            continue
        k, v = line.split("=", 1)
        k = k.strip()
        v = v.strip().strip('"').strip("'")
        if k and k not in os.environ:
            os.environ[k] = v


def require_env(name: str) -> str:
    """Return env var value or raise RuntimeError. Never logs the value."""
    _load_dotenv_once()
    val = os.environ.get(name)
    if not val:
        raise RuntimeError(
            f"Required environment variable {name} is not set. "
            f"Add it to <repo-root>/.env (gitignored) or export it in your shell."
        )
    return val


def get_env(name: str, default: str | None = None) -> str | None:
    _load_dotenv_once()
    return os.environ.get(name, default)
