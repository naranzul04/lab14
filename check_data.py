#!/usr/bin/env python3
"""Зохиомол users.csv-ийн чанарыг шалгана. Ажил 4, гараар бичсэн.

Мөрийн дугаар: толгой = 1, эхний өгөгдөл = 2.
"""
import csv
import re
import sys
from collections import defaultdict

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
FIELDS = ["name", "email", "age", "country", "role"]
EXPECTED_ROWS = 20


def main():
    path = sys.argv[1]
    with open(path, encoding="utf-8", newline="") as f:
        rows = [(n, r) for n, r in enumerate(csv.DictReader(f), start=2)]

    problems = []
    if len(rows) != EXPECTED_ROWS:
        problems.append(f"Мөрийн тоо: {len(rows)} (хүлээгдэж буй {EXPECTED_ROWS} биш)")

    emails = defaultdict(list)
    for n, row in rows:
        for field in FIELDS:
            if (row.get(field) or "").strip() == "":
                problems.append(f"Мөр {n}: {field} хоосон")
        email = (row.get("email") or "").strip()
        if email and not EMAIL_RE.match(email):
            problems.append(f"Мөр {n}: email={email} — формат буруу")
        if email:
            emails[email].append(n)
        age_text = (row.get("age") or "").strip()
        if age_text:
            try:
                age = int(age_text)
            except ValueError:
                problems.append(f"Мөр {n}: age={age_text} — мужаас гадуур")
            else:
                if not 0 < age < 120:
                    problems.append(f"Мөр {n}: age={age} — мужаас гадуур")

    for email, lines in emails.items():
        if len(lines) > 1:
            listed = ", ".join(str(n) for n in lines)
            problems.append(f"Мөр {listed}: {email} давхардсан")

    if problems:
        print("\n".join(problems))
    else:
        print(f"Мөрийн тоо: {len(rows)}")
        print("Асуудал олдсонгүй")


if __name__ == "__main__":
    main()
