"""
Дүрэм бол КОД — тиймээс дүрмийг ч тестлэнэ (Лекц 8).
Хэмжүүр бүрд дор хаяж: нэг "зөрчил олох ёстой" тест, нэг "цэвэр мөрийг
зөрчил гэж тоолохгүй" тест бич (false positive-оос сэргийлнэ).

Ажиллуулах:  pytest -v
"""
from check_staff import (
    check_accuracy,
    check_completeness,
    check_consistency,
    check_timeliness,
    check_uniqueness,
    check_validity,
    k_anonymity,
)

UNITS = {"U01": "Компьютерийн ухааны тэнхим"}


def row(**kw):
    """Толины бүх дүрмийг хангасан ЦЭВЭР мөр. Шаардлагатай талбараа kw-ээр дар."""
    base = {
        "staff_id": "S10001", "lastname": "Бат", "firstname": "Болд",
        "unit_id": "U01", "unit_name": "Компьютерийн ухааны тэнхим",
        "job_title": "Багш", "education": "Магистр",
        "email": "bold.b@example.edu", "ext_phone": "1234", "room": "304",
        "hire_date": "2015-09-01", "updated_at": "2026-03-01",
    }
    base.update(kw)
    return base


def rows_of(*dicts):
    return [(n, d) for n, d in enumerate(dicts, start=2)]


def test_u1_exact_duplicate_is_found():
    rows = rows_of(row(), row())
    assert [n for n, _ in check_uniqueness(rows)] == [3]


def test_u1_clean_rows_have_no_duplicates():
    rows = rows_of(row(), row(staff_id="S10002", firstname="Сүх", email="sukh.b@example.edu"))
    assert check_uniqueness(rows) == []


def test_u2_same_id_different_person_is_found():
    rows = rows_of(row(), row(lastname="Дорж", firstname="Сар", email="sar.d@example.edu"))
    reasons = check_uniqueness(rows)
    assert reasons == [(3, "U2 staff_id өөр хүнд давхардсан")]


def test_u2_same_person_different_email_is_not_a_duplicate_person():
    rows = rows_of(row(), row(email="bold2.b@example.edu", ext_phone="2222"))
    assert check_uniqueness(rows) == []


def test_completeness_finds_placeholder_email():
    rows = rows_of(row(email="мэдээлэл байхгvй"))
    assert any(code.startswith("C1 email") for _, code in check_completeness(rows))


def test_completeness_clean_row_is_not_flagged():
    assert check_completeness(rows_of(row())) == []


def test_completeness_allows_empty_optional_phone():
    assert check_completeness(rows_of(row(ext_phone=""))) == []


def test_completeness_flags_whitespace_only_room():
    rows = rows_of(row(room=" "))
    assert check_completeness(rows) == [(2, "C2 room орлуулагч")]


def test_validity_finds_bad_email_and_future_hire():
    rows = rows_of(row(email="bold@@example.edu", hire_date="2026-09-02"))
    codes = [code for _, code in check_validity(rows)]
    assert "V2 email формат" in codes
    assert "V3 hire_date as-of-оос хойш" in codes


def test_validity_rejects_trailing_dot_in_email():
    rows = rows_of(row(email="nomin.n@example.edu."))
    assert check_validity(rows) == [(2, "V2 email формат")]


def test_validity_does_not_format_check_a_placeholder():
    rows = rows_of(row(email="-", ext_phone="0"))
    assert check_validity(rows) == []


def test_validity_clean_row_is_not_flagged():
    assert check_validity(rows_of(row())) == []


def test_consistency_finds_latin_letter_in_name():
    rows = rows_of(row(firstname="Tэмүүлэн"))
    assert check_consistency(rows) == [(2, "K2 firstname латин үсэг")]


def test_consistency_clean_cyrillic_name_is_not_flagged():
    rows = rows_of(row(lastname="Сүх", firstname="Мөнхзул"))
    assert check_consistency(rows) == []


def test_accuracy_finds_unit_name_mismatch():
    rows = rows_of(row(unit_name="Номын сан"))
    assert check_accuracy(rows, UNITS) == [(2, "A2 unit_name лавлахтай таарахгүй")]


def test_accuracy_clean_reference_match_is_not_flagged():
    assert check_accuracy(rows_of(row()), UNITS) == []


def test_timeliness_finds_stale_update():
    rows = rows_of(row(updated_at="2024-08-31"))
    assert check_timeliness(rows) == [(2, "T1 updated_at хуучирсан")]


def test_timeliness_boundary_day_is_still_fresh():
    rows = rows_of(row(updated_at="2024-09-01"))
    assert check_timeliness(rows) == []


def test_k_anonymity_returns_only_singleton_groups():
    rows = rows_of(
        row(),
        row(staff_id="S10002", email="a@example.edu"),
        row(staff_id="S10003", email="b@example.edu", job_title="Профессор"),
    )
    assert k_anonymity(rows) == [4]
