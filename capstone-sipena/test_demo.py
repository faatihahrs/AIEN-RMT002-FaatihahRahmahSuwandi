"""These checks never contact an external service."""
import json
from pathlib import Path
import unittest
from dataclasses import replace
from demo import Example, boxes, bronze, classify, demo, digest, examples, number, read_fixture, silver
from rules import DigitAttempts, Reading, Word, decode, decide, read_full_image, reconcile, report_counts


class Verification(unittest.TestCase):
    def setUp(self):
        self.first, eligible = bronze(examples())
        self.second = silver(eligible)
        self.gold = reconcile(self.first, self.second)

    def test_totals(self):
        self.assertEqual(self.gold, dict(total=12, verified=1, waiting_hr=2, needs_review=9))
        self.assertEqual(self.first["duplicate_nik"], 2)
        self.assertEqual(self.second["eligible"], 6)
        self.assertEqual(demo()["wf6_simulation"]["periksa"], 7)

    def test_malformed_values(self):
        for invalid in ["bad", "1"*15, "1"*17, "１"*16]:
            self.assertEqual(bronze([Example(invalid)])[0]["invalid_nik"], 1)

    def test_digit_row(self):
        row = boxes(number(1))
        self.assertEqual(decode(row[::-1]), number(1))
        self.assertIsNone(decode(row[1:]))
        self.assertIsNone(decode(row + row[-1:]))
        self.assertIsNone(decode(row[:15] + row[14:15]))

    def test_unreliable_ocr(self):
        label = Word("NIK", 99.0, (0, 0, 1, 1))
        digits = Word(number(1), 95.0, (2, 0, 10, 1))
        self.assertEqual(read_full_image([[label, digits]]), {number(1)})
        self.assertEqual(read_full_image([[label, digits._replace(confidence=60.0)]]), set())

    def test_retry(self):
        self.assertEqual(read_fixture("", number(2)[:-1], number(2)), (number(2), "fallback_v3"))
        self.assertFalse(DigitAttempts([(0, (0, 0, 80, 20)), (1, (0, 0, 80, 20))], [13, 15]).same_row())

    def test_conflict_cannot_be_recovered_by_guessing(self):
        self.assertEqual(read_fixture(number(1), number(2), number(1)), (None, "conflict"))
        self.assertEqual(decide(Reading(), Reading(number(1)), Reading(number(2))), (None, "conflict"))

    def test_approval_stays_bound_to_pair(self):
        approved = examples()[0]
        self.assertEqual(classify(approved), "matched_approved")
        self.assertEqual(classify(replace(approved, photo="changed")), "matched_pending")
        self.assertEqual(classify(replace(approved, nik=number(2))), "mismatch")
        self.assertEqual(classify(replace(approved, approval="")), "matched_pending")

    def test_reject_corrupt_counts(self):
        for bad in [dict(eligible=5, unreadable=1), dict(mismatch=-1),
                    dict(mismatch=True), dict(extra=0)]:
            with self.assertRaises(ValueError):
                reconcile(self.first, {**self.second, **bad})

    def test_receipt_required(self):
        with self.assertRaises(ValueError):
            digest(self.first, self.second, self.gold, False)
        row = {**self.first, **self.second, **self.gold}
        self.assertEqual(report_counts(dict(row, step="published")), {})
        self.assertEqual(report_counts(dict(row, step="confirmed", needs_review=1)), {})

    def test_n8n_example_matches_output(self):
        path = Path(__file__).parent / "orchestration" / "wf6-synthetic.json"
        flow = json.loads(path.read_text())
        self.assertFalse(flow["active"])
        self.assertEqual([x["type"].split(".")[-1] for x in flow["nodes"]], ["manualTrigger", "code", "code"])
        self.assertIn(json.dumps(self.gold), flow["nodes"][1]["parameters"]["jsCode"])

    def test_no_identity_in_summary(self):
        summary = json.dumps(demo())
        self.assertNotRegex(summary, r"[0-9]{16}")
        self.assertNotIn("approval", summary)
        self.assertNotIn("fixture", summary)


if __name__ == "__main__":
    unittest.main()
