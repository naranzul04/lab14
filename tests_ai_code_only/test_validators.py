"""Ажил 2-ын туршилт. Зөвхөн функцийн кодыг өгсөн, docstring-ийг өгөөгүй.

Хүлээлт нь одоогийн хэрэгжүүлэлт: '@' байвал True, төгсгөл нь
@test.com бол False. Цэг, '@'-ийн тоо, локал хэсгийг шалгахгүй.
"""

from validators import is_valid_email, password_strength


def test_no_at_is_invalid():
    assert is_valid_email("userexample.com") is False


def test_any_single_at_without_test_domain_is_valid():
    assert is_valid_email("a@bcom") is True
    assert is_valid_email("a@@b.com") is True
    assert is_valid_email("@b.com") is True


def test_endswith_test_com_is_invalid():
    assert is_valid_email("a@test.com") is False


def test_upper_test_com_is_valid_because_code_is_case_sensitive():
    assert is_valid_email("A@TEST.COM") is True


def test_password_thresholds_match_the_function():
    assert password_strength("1234567") == "weak"
    assert password_strength("12345678") == "medium"
    assert password_strength("abcdefgh") == "medium"
    assert password_strength("abcdefg1") == "strong"
