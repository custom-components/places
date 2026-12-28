"""Unit tests for helper functions in the places custom component."""

from __future__ import annotations

import pytest

from custom_components.places import helpers
from custom_components.places.helpers import safe_truncate


@pytest.mark.parametrize(
    ("input_str", "max_len", "expected"),
    [
        ("abc", 5, "abc"),  # shorter
        ("abcde", 5, "abcde"),  # exact
        ("abcdef", 4, "abcd"),  # longer
        (None, 3, ""),  # None
    ],
)
def test_safe_truncate(input_str: str | None, max_len: int, expected: str) -> None:
    """Test that safe_truncate returns the correct truncated string for various inputs.

    Args:
        input_str (str | None):
            Text to truncate safely.
        max_len (int):
            Maximum output length enforced by truncation.
        expected (str):
            Expected result for this parametrized case.
    """
    assert safe_truncate(input_str, max_len) == expected


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (1.23, True),
        ("2.34", True),
        (0, True),
        ("0", True),
        (-5.6, True),
        (123, True),
        (123.45, True),
        ("1.23", True),
        (None, False),
        ("abc", False),
        ({}, False),
        ([], False),
        ("not-a-number", False),
    ],
)
def test_is_float_param(value: object, expected: bool) -> None:
    """is_float returns expected boolean for a variety of inputs.

    Args:
        value (object):
            Candidate input checked for float compatibility.
        expected (bool):
            Expected result for this parametrized case.
    """
    assert helpers.is_float(value) is expected
