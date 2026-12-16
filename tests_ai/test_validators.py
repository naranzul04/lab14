"""Ажил 2. Cursor, Grok 4.7, 2026-12-16.

validators.py-г бүтнээр нь (docstring + код) өгсөн. Код зөрвөл
хүлээлт нь СПЕЦИФИКАЦИ.
"""

import pytest

from validators import is_valid_email, password_strength


@pytest.mark.parametrize(
    "email",
    ["user@b.co", "a@b.com", "a@.com", "a@nottest.com"],
)
def test_email_accepted_when_spec_rules_hold(email):
    assert is_valid_email(email) is True


@pytest.mark.parametrize(
    "email",
    [
        "userexample.com",
        "a@@b.com",
        "a@b@c.com",
        "a@bcom",
        "@b.com",
        "a@test.com",
        "A@TEST.COM",
        "",
    ],
)
def test_email_rejected_when_a_spec_rule_fails(email):
    assert is_valid_email(email) is False


@pytest.mark.parametrize(
    ("pw", "expected"),
    [
        ("short", "weak"),
        ("1234567", "weak"),
        ("", "weak"),
        ("12345678", "medium"),
        ("abcdefgh", "medium"),
        ("abcdefg1", "strong"),
        ("abc12345", "strong"),
    ],
)
def test_password_strength_follows_spec(pw, expected):
    assert password_strength(pw) == expected
