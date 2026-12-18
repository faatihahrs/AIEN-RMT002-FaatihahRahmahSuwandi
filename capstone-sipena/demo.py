"""Reproducible KTP demo. Every input is constructed in memory from a fictitious seed."""
import argparse
from collections import Counter
from dataclasses import dataclass, replace
from hashlib import sha256
import json
from pathlib import Path
import subprocess

from rules import (BRONZE, SILVER, DigitAttempts, NIK_VALUE, Reading, _compare, decide,
                   decode, read_full_image, read_lines, reconcile, report_counts)


def number(seed):
    # Six leading zeros deliberately preclude use as an actual Indonesian identity.
    return "000000" + f"{seed:010d}"


def boxes(text):
    """Simulate detector output, not an image or a trained model."""
    return [(i * 12, 0, i * 12 + 9, 18, 0.96, int(d)) for i, d in enumerate(text)]


@dataclass(frozen=True)
class Example:
    nik: str
    photo: str = "fixture"
    tesseract: str = ""
    v2: str = ""
    v3: str = ""
    approval: str = ""


def pair(row):
    digest = sha256(row.photo.encode()).hexdigest()
    return sha256((row.nik + ":" + digest).encode()).hexdigest()


def examples():
    approved = Example(number(1), tesseract=number(1), v2=number(1))
    return [
        replace(approved, approval=pair(approved)),                  # exact HR-approved pair
        Example(number(2), v2=number(2)[:-1], v3=number(2)),         # v3 rescue, no approval
        Example(number(3), tesseract=number(6), v2=number(6)),       # mismatch
        Example(number(4), tesseract=number(4), v2=number(6)),       # conflicting reads
        Example(number(5), v2=number(5)[:-2]),                      # still unreadable
        Example(number(7)), Example(number(7)),                     # both duplicates count
        Example("000"), Example(""), Example(number(9), photo=""),
        Example(number(10), photo="damaged"),
        Example(number(11), tesseract=number(11)),                  # waiting for HR
    ]


def bronze(rows):
    freq = Counter(row.nik.strip() for row in rows)
    totals = dict.fromkeys(sorted(BRONZE), 0)
    totals["total"] = len(rows)
    eligible = []
    for row in rows:
        nik = row.nik.strip()
        if not nik:
            reason = "missing_nik"
        elif not NIK_VALUE.fullmatch(nik):
            reason = "invalid_nik"
        elif freq[nik] > 1:
            reason = "duplicate_nik"
        elif not row.photo:
            reason = "missing_photo"
        elif row.photo == "damaged":
            reason = "invalid_photo"
        else:
            reason = "eligible"
            eligible.append(row)
        totals[reason] += 1
    return totals, eligible


def read_fixture(ocr, v2, v3):
    """No reference NIK enters this function. Simulate one locator and a single row."""
    detections = boxes(v2)
    attempts = DigitAttempts(rows=[(None, (0, 0, 192, 18))], counts=[len(detections)])
    value, reason = decide(Reading(ocr or None), Reading(decode(detections)), Reading())
    if reason == "no_read" and attempts.underread() and attempts.same_row() and v2:
        value = decode(boxes(v3))
        reason = "fallback_v3" if value else "fallback_no_read"
    return value, reason


def classify(row):
    value, _ = read_fixture(row.tesseract, row.v2, row.v3)
    result = _compare(value, row.nik.strip())
    if result == "matched":
        return "matched_approved" if row.nik == row.nik.strip() and row.approval == pair(row) else "matched_pending"
    return result


def silver(eligible):
    totals = dict.fromkeys(sorted(SILVER), 0)
    totals["eligible"] = len(eligible)
    for row in eligible:
        totals[classify(row)] += 1
    return totals


def digest(bronze_counts, silver_counts, gold, confirmed):
    # Only a simulated WF6 receipt can make this demonstration report visible.
    if not confirmed or gold != reconcile(bronze_counts, silver_counts):
        raise ValueError("Laporan belum dikonfirmasi atau tidak konsisten")
    row = {**bronze_counts, **silver_counts, **gold, "step": "confirmed"}
    counts = report_counts(row)
    if not counts:
        raise ValueError("Laporan tidak seimbang")
    return counts


def demo():
    first, eligible = bronze(examples())
    second = silver(eligible)
    gold = reconcile(first, second)
    return {"bronze": first, "silver": second, "gold": gold,
            "wf6_simulation": digest(first, second, gold, confirmed=True)}


def check_synthetic_png():
    """Optional local Tesseract run using only the explicitly approved sample."""
    image = (Path(__file__).resolve().parent / "fixtures" / "synthetic.png").read_bytes()
    if sha256(image).hexdigest() != "25fe5d4b2721cb17697ed368ccc6b327f82904807c4e1c0e4cc06cb535e9225d":
        raise ValueError("Gambar uji telah berubah")
    result = subprocess.run(["tesseract", "stdin", "stdout", "-l", "eng", "--psm", "6", "tsv"],
                            input=image, capture_output=True, check=True, timeout=15)
    values = read_full_image(read_lines(result.stdout.decode("utf-8")))
    value = next(iter(values)) if len(values) == 1 else None
    # The fixture is an OCR test label on a plain white canvas.
    return _compare(value, number(101000001))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Simulasi pemeriksaan pasangan NIK dan dokumen")
    parser.add_argument("--ocr", action="store_true", help="Baca gambar uji bawaan dengan Tesseract lokal")
    options = parser.parse_args()
    if options.ocr:
        print("Pemeriksaan gambar sintetis:", check_synthetic_png())
    else:
        print(json.dumps(demo(), indent=2))
