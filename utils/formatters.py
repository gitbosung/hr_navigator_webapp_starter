from __future__ import annotations

from datetime import datetime
from typing import Any


def to_date_label(value: str | None) -> str:
    if not value:
        return "-"
    try:
        return datetime.fromisoformat(value).strftime("%Y-%m-%d")
    except ValueError:
        return value


def chips(items: list[str]) -> str:
    if not items:
        return "-"
    return "  ".join([f"`#{tag}`" for tag in items])


def ensure_list(value: Any) -> list[Any]:
    if value is None:
        return []
    if isinstance(value, list):
        return value
    return [value]
