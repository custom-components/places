"""Parsing and formatting helpers for the Places integration."""

from __future__ import annotations

import re
from typing import Any


def is_float(value: Any) -> bool:
    """Return whether a value can be safely converted to ``float``.

    Args:
        value (Any):
            Candidate value to validate.

    Returns:
        bool:
            ``True`` when ``float(value)`` succeeds and ``value`` is not ``None``.
    """
    if value is None:
        return False
    try:
        float(value)
    except ValueError, TypeError:
        return False
    else:
        return True


def clear_since_from_state(orig_state: str, since_suffix: str = "") -> str:
    """Remove the since suffix that Places appended to a state.

    Args:
        orig_state (str):
            Sensor state that may include a trailing since suffix.
        since_suffix (str):
            Exact suffix recorded when the state was written, in any language.
            Blank for states saved by versions that only wrote the English
            ``(since HH:MM)`` or ``(since MM/DD)`` and did not record it.

    Returns:
        str:
            State string without the generated suffix.
    """
    if since_suffix:
        return orig_state.removesuffix(since_suffix)
    return re.sub(r" \(since \d\d[:/]\d\d\)", "", orig_state)


def safe_truncate(val: object | None, max_len: int) -> str:
    """Convert a value to text and cap it to a maximum length.

    Args:
        val (object | None):
            Value to stringify. ``None`` is treated as an empty string.
        max_len (int):
            Maximum number of characters to return.

    Returns:
        str:
            String representation truncated to ``max_len`` characters.
    """
    s = str(val) if val is not None else ""
    return s[:max_len] if len(s) > max_len else s
