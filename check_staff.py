#!/usr/bin/env python3
"""
Лаб 14, Ажил 5: өгөгдлийн чанарын дүрэмд суурилсан шалгалт.

Ажиллуулах:  python3 check_staff.py staff.csv units.csv
Спецификаци: DATA_DICTIONARY.md

Функц бүр [(мөрийн_дугаар, шалтгаан), ...] жагсаалт буцаана.
Шалтгаан нь богино дүрмийн код байна (жишээ: "U1" эсвэл "U1 яг ижил мөр").
Нэг мөр нэг хэмжүүрт хэд хэдэн шалтгаантай байж болно. ДҮГНЭЛТ хэсэгт мөрийг
нэг л удаа тоолно.

Зөвхөн Python стандарт сан хэрэглэхэд хангалттай (csv, re, datetime, collections).
"""
import csv
import re
import sys
from datetime import date

AS_OF = date(2026, 9, 1)


def load(path):
    """CSV-г [(мөрийн_дугаар, dict), ...] болгоно. Толгой = 1-р мөр."""
    with open(path, encoding="utf-8", newline="") as f:
        return [(n, r) for n, r in enumerate(csv.DictReader(f), start=2)]


REQUIRED = (
    "staff_id", "lastname", "firstname", "unit_id", "unit_name",
    "job_title", "education", "email", "hire_date", "updated_at",
)
OPTIONAL = ("ext_phone", "room")
JOB_TITLES = {
    "Профессор", "Дэд профессор", "Ахлах багш", "Багш", "Туслах багш",
    "Мэргэжилтэн", "Ахлах мэргэжилтэн", "Нягтлан бодогч", "Номын санч",
    "Инженер", "Менежер",
}
EDUCATION = {"Бакалавр", "Магистр", "Доктор"}
NAME_RE = re.compile(r"^[А-Яа-яЁёӨөҮү]+(?:-[А-Яа-яЁёӨөҮү]+)*$")
EMAIL_RE = re.compile(r"^[^@\s,;]+@[^@\s,;]+\.[^@\s,;.]+$")
STAFF_ID_RE = re.compile(r"^S\d{5}$")
PHONE_RE = re.compile(r"^\d{4}$")
ROOM_RE = re.compile(r"^\d{3}[а-яөүё]?$")
STALE_BEFORE = date(2024, 9, 1)


def _text(row, field):
    return (row.get(field) or "").strip()


def is_placeholder(value):
    """Хоосон, зай, '-', '0', 'мэдээлэл байхгүй' болон түүний буруу бичлэг."""
    text = (value or "").strip()
    if text == "" or text in {"-", "0"}:
        return True
    folded = text.casefold().replace(" ", "")
    return folded.startswith("мэдээлэлбайх")


# ------------------------------------------------------------------ Uniqueness
def check_uniqueness(rows):
    """U1: бүх талбараараа ижил доод мөр. U2: ижил ID, өөр овог/нэр."""
    found = []
    seen = set()
    first_person = {}
    for n, r in rows:
        key = tuple(r.values())
        if key in seen:
            found.append((n, "U1 яг ижил мөр"))
        else:
            seen.add(key)
        person = (r.get("lastname"), r.get("firstname"))
        sid = r.get("staff_id")
        if sid in first_person:
            if person != first_person[sid]:
                found.append((n, "U2 staff_id өөр хүнд давхардсан"))
        else:
            first_person[sid] = person
    return found


# ------------------------------------------------------------------ Completeness
def check_completeness(rows):
    """C1: заавал талбарын хоосон буюу орлуулагч. C2: нэмэлт талбарын орлуулагч."""
    found = []
    for n, r in rows:
        for field in REQUIRED:
            if is_placeholder(r.get(field)):
                found.append((n, f"C1 {field} утгагүй"))
        for field in OPTIONAL:
            raw = r.get(field) or ""
            # Хоосон нүд зөвшөөрөгдөнө. Зөвхөн зайтай нүд орлуулагч.
            if raw != "" and is_placeholder(raw):
                found.append((n, f"C2 {field} орлуулагч"))
    return found


# ------------------------------------------------------------------ Validity
def check_validity(rows):
    """Форматыг зөвхөн жинхэнэ утга дээр шалгана. Орлуулагчийг энд тоолохгүй."""
    found = []
    for n, r in rows:
        sid = r.get("staff_id")
        if not is_placeholder(sid) and not STAFF_ID_RE.match(sid.strip()):
            found.append((n, "V1 staff_id формат"))
        email = r.get("email")
        if not is_placeholder(email):
            address = email.strip()
            if not EMAIL_RE.match(address) or address.count("@") != 1:
                found.append((n, "V2 email формат"))
        hire = r.get("hire_date")
        if not is_placeholder(hire):
            parsed = _parse_date(hire.strip())
            if parsed is None:
                found.append((n, "V3 hire_date формат"))
            elif parsed > AS_OF:
                found.append((n, "V3 hire_date as-of-оос хойш"))
        updated = r.get("updated_at")
        if not is_placeholder(updated) and _parse_date(updated.strip()) is None:
            found.append((n, "V4 updated_at формат"))
        phone = r.get("ext_phone")
        if not is_placeholder(phone) and not PHONE_RE.match(phone.strip()):
            found.append((n, "V5 ext_phone формат"))
        room = r.get("room")
        if not is_placeholder(room) and not ROOM_RE.match(room.strip()):
            found.append((n, "V6 room формат"))
    return found


def _parse_date(text):
    try:
        return date.fromisoformat(text)
    except ValueError:
        return None


# ------------------------------------------------------------------ Consistency
def check_consistency(rows):
    """K1 зай, K2 латин үсэг, K3 албан тушаал, K4 боловсрол."""
    found = []
    for n, r in rows:
        for field in ("lastname", "firstname"):
            raw = r.get(field) or ""
            if is_placeholder(raw):
                continue
            if raw != raw.strip() or "  " in raw:
                found.append((n, f"K1 {field} илүү зай"))
            letters = raw.strip()
            if re.search(r"[A-Za-z]", letters):
                found.append((n, f"K2 {field} латин үсэг"))
            elif letters and not NAME_RE.match(letters):
                found.append((n, f"K2 {field} кирилл биш"))
        title = r.get("job_title")
        if not is_placeholder(title) and title.strip() not in JOB_TITLES:
            found.append((n, "K3 job_title жагсаалтад байхгүй"))
        education = r.get("education")
        if not is_placeholder(education):
            if education != education.strip():
                found.append((n, "K1 education илүү зай"))
            if education.strip() not in EDUCATION:
                found.append((n, "K4 education жагсаалтад байхгүй"))
    return found


# ------------------------------------------------------------------ Accuracy
def check_accuracy(rows, units):
    """A1: unit_id лавлахад байхгүй. A2: unit_name яг таарахгүй."""
    found = []
    for n, r in rows:
        uid = r.get("unit_id")
        uname = r.get("unit_name")
        if is_placeholder(uid) or is_placeholder(uname):
            continue
        if uid.strip() not in units:
            found.append((n, "A1 unit_id лавлахад байхгүй"))
        elif uname != units[uid.strip()]:
            found.append((n, "A2 unit_name лавлахтай таарахгүй"))
    return found


# ------------------------------------------------------------------ Timeliness
def check_timeliness(rows):
    """T1: updated_at < 2024-09-01. Яг 2024-09-01 хуучирсан биш."""
    found = []
    for n, r in rows:
        updated = r.get("updated_at")
        if is_placeholder(updated):
            continue
        parsed = _parse_date(updated.strip())
        if parsed is not None and parsed < STALE_BEFORE:
            found.append((n, "T1 updated_at хуучирсан"))
    return found


# ------------------------------------------------------------------ De-identification
def k_anonymity(rows, qi=("unit_id", "job_title", "education")):
    """Хагас таниулагч (qi) хослол нь ГАНЦХАН мөрт таарч буй (k=1) мөрийн дугаарууд."""
    groups = {}
    for n, r in rows:
        key = tuple(r.get(field, "") for field in qi)
        groups.setdefault(key, []).append(n)
    return sorted(n for nums in groups.values() if len(nums) == 1 for n in nums)


# ======================================================== өөрчлөх шаардлагагүй
DIMENSIONS = [
    ("Uniqueness", check_uniqueness), ("Completeness", check_completeness),
    ("Validity", check_validity), ("Consistency", check_consistency),
    ("Accuracy", check_accuracy), ("Timeliness", check_timeliness),
]


def run(staff_path, units_path):
    rows = load(staff_path)
    units = {r["unit_id"]: r["unit_name"] for _, r in load(units_path)}
    total, summary = len(rows), {}
    for dim, fn in DIMENSIONS:
        found = fn(rows, units) if dim == "Accuracy" else fn(rows)
        print(f"\n== {dim} ==")
        for n, why in found:
            print(f"  Мөр {n}: {why}")
        summary[dim] = len({n for n, _ in found})
    print(f"\nДҮГНЭЛТ (нийт {total} мөр)")
    print(f"{'Хэмжүүр':<14}{'Зөрчилтэй мөр':>15}{'Оноо':>9}")
    for dim, _ in DIMENSIONS:
        b = summary[dim]
        print(f"{dim:<14}{b:>15}{100 * (total - b) / total:>8.1f}%")
    print(f"\nk-anonymity (unit_id, job_title, education): ганц таарах (k=1) мөр — {len(k_anonymity(rows))}")
    return summary


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Хэрэглээ: python3 check_staff.py staff.csv units.csv")
    run(sys.argv[1], sys.argv[2])
