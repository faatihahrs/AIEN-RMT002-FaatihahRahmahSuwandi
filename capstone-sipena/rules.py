"""Decision functions extracted from the experimental OCR, batch and reporting modules.

External services and model weights are excluded. The demo supplies synthetic boxes
and a synthetic OCR result before applying the original agreement and count rules.
"""
from __future__ import annotations

import csv
import hmac
import io
import re
from collections import defaultdict
from dataclasses import dataclass, field
from statistics import median
from typing import NamedTuple

NIK_LABEL = re.compile(r"\bNIK\b[\s:]*", re.IGNORECASE)
NIK_VALUE = re.compile(r"[0-9]{16}")


class Word(NamedTuple):
    text: str
    confidence: float
    box: tuple[int, int, int, int]


def read_lines(tsv):
    lines = defaultdict(list)
    for row in csv.DictReader(io.StringIO(tsv), delimiter="\t", quoting=csv.QUOTE_NONE):
        if row["level"] == "5" and row["text"].strip():
            key = tuple(row[column] for column in ("page_num", "block_num", "par_num", "line_num"))
            left, top, width, height = (
                int(row[column]) for column in ("left", "top", "width", "height")
            )
            lines[key].append(Word(
                row["text"], float(row["conf"]), (left, top, left + width, top + height)
            ))
    return list(lines.values())


def read_full_image(lines):
    candidates = set()
    for line in lines:
        text = " ".join(word.text for word in line)
        label = NIK_LABEL.search(text)
        if label and min(word.confidence for word in line) >= 70:
            digits = "".join(text[label.end():].split())
            if NIK_VALUE.fullmatch(digits):
                candidates.add(digits)
    return candidates


class Reading(NamedTuple):
    value: str | None = None
    conflict: bool = False


@dataclass
class DigitAttempts:
    """Request-local geometry and counts only, including every deskewed attempt."""
    rows: list[tuple[int | None, tuple[int, int, int, int]]] = field(default_factory=list)
    counts: list[int] = field(default_factory=list)

    def underread(self):
        # A 16-box row with bad geometry or an extra digit is not a short row.
        return bool(self.rows and self.counts and max(self.counts) < 16)

    def same_row(self):
        # A retry must not choose between two cards or different orientations.
        rotation, (x1, y1, x2, y2) = self.rows[0]
        for other, (a, b, c, d) in self.rows[1:]:
            overlap = max(0, min(c, x2) - max(x1, a)) * max(0, min(d, y2) - max(y1, b))
            if other != rotation or overlap < 0.60 * min((c-a)*(d-b), (x2-x1)*(y2-y1)):
                return False
        return True


def decode(boxes):
    """Accept a complete single row. No substitutions, padding or inferred digits."""
    if len(boxes) != 16:
        return None
    ordered = sorted(boxes, key=lambda b: b[0] + b[2])
    centers = [(b[0] + b[2]) / 2 for b in ordered]
    gaps = [b-a for a, b in zip(centers, centers[1:])]
    pitch = median(gaps)
    if pitch <= 0 or min(gaps) < 0.45 * pitch or max(gaps) > 1.75 * pitch:
        return None
    ys = [(b[1]+b[3])/2 for b in ordered]
    heights = [b[3]-b[1] for b in ordered]
    if min(heights) <= 0 or max(ys) - min(ys) > median(heights) * 0.75:
        return None
    return "".join(str(int(b[5])) for b in ordered)


def decide(ocr, v2, yolo26):
    """Resolve readings before comparing with any user or database input."""
    readings = (ocr, v2, yolo26)
    values = {r.value for r in readings if r.value}
    if any(r.conflict for r in readings) or len(values) > 1:
        return None, "conflict"
    if not values:
        return None, "no_read"
    if ocr.value:
        return ocr.value, "agreement" if v2.value or yolo26.value else "tesseract"
    if v2.value and yolo26.value:
        return v2.value, "both_locators"
    return (yolo26.value, "yolo26") if yolo26.value else (v2.value, "yolo11")


def _compare(value, expected):
    if not value or not NIK_VALUE.fullmatch(value):
        return "unreadable"
    return "matched" if hmac.compare_digest(value, expected) else "mismatch"


BRONZE = {"total", "missing_nik", "invalid_nik", "duplicate_nik", "missing_photo", "invalid_photo", "eligible"}
SILVER = {"eligible", "mismatch", "unreadable", "matched_pending", "matched_approved"}


def validate(phase, values):
    fields, size = (BRONZE, "total") if phase == "bronze" else (SILVER, "eligible")
    if (not values or values.keys() != fields
            or any(type(v) is not int or not 0 <= v <= 1_000_000 for v in values.values())
            or sum(values.values()) != 2 * values[size]
            or (phase == "bronze" and values["total"] == 0)):
        raise ValueError("ktp_invalid_counts")


def reconcile(bronze, silver):
    validate("bronze", bronze)
    validate("silver", silver)
    if bronze["eligible"] != silver["eligible"]:
        raise ValueError("ktp_inventory_changed")
    return {"total": bronze["total"], "verified": silver["matched_approved"],
            "waiting_hr": silver["matched_pending"],
            "needs_review": bronze["total"] - bronze["eligible"] + silver["mismatch"] + silver["unreadable"]}


def report_counts(row):
    if not row or row.get("step") != "confirmed":
        return {}
    keys = ("total", "verified", "waiting_hr", "needs_review", "missing_nik", "missing_photo",
            "invalid_nik", "duplicate_nik", "invalid_photo", "mismatch", "unreadable")
    if not all(type(row.get(k)) is int and 0 <= row[k] <= 1_000_000 for k in keys):
        return {}
    missing = row["missing_nik"] + row["missing_photo"]
    invalid = row["invalid_nik"] + row["duplicate_nik"] + row["invalid_photo"]
    recheck = invalid + row["mismatch"] + row["unreadable"]
    if (not row["total"] or missing + recheck != row["needs_review"]
            or row["total"] != row["verified"] + row["waiting_hr"] + row["needs_review"]):
        return {}
    return {"verified": row["verified"], "hr": row["waiting_hr"], "lengkapi": missing,
            "periksa": recheck, "invalid": invalid, "missing_nik": row["missing_nik"],
            "missing_photo": row["missing_photo"], "mismatch": row["mismatch"], "unreadable": row["unreadable"]}
