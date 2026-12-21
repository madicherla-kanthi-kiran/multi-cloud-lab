import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from multicloud.catalog import CATEGORIES, PROVIDERS
from multicloud.free_tier import (
    all_notes, free_tier_report, note_for, notes_for_provider,
    report_markdown,
)
from multicloud.planner import Requirements


class FreeTierNoteTests(unittest.TestCase):
    def test_every_catalog_cell_has_a_note(self):
        notes = all_notes()
        self.assertEqual(len(notes), len(PROVIDERS) * len(CATEGORIES))
        for note in notes:
            self.assertTrue(note.service)
            self.assertTrue(note.verify)

    def test_kubernetes_is_the_usual_paid_category(self):
        for provider in PROVIDERS:
            self.assertFalse(
                note_for(provider, "kubernetes").free_starting_point)
            self.assertTrue(note_for(provider, "iam").free_starting_point)
        self.assertEqual(len(notes_for_provider("aws")), len(CATEGORIES))

    def test_unknown_provider_or_category_raises(self):
        with self.assertRaises((KeyError, ValueError)):
            note_for("oracle", "compute")
        with self.assertRaises((KeyError, ValueError)):
            note_for("aws", "quantum")

    def test_notes_contain_no_prices(self):
        # Project rule: cost guidance stays qualitative.
        for note in all_notes():
            self.assertIsNone(re.search(r"[$€£]\s?\d", note.verify))


class FreeTierReportTests(unittest.TestCase):
    def test_small_single_cloud_plan_is_free_friendly(self):
        req = Requirements(name="learner", providers=("aws",),
                           scale="small", availability="single-zone",
                           needs_containers=False)
        report = free_tier_report(req)
        self.assertTrue(report["free_friendly"])
        self.assertEqual(report["blockers"], [])
        self.assertEqual(len(report["notes"]), len(CATEGORIES))
        self.assertIn("verify", report["disclaimer"].lower())

    def test_blockers_flagged(self):
        req = Requirements(name="big", providers=("aws", "gcp"),
                           scale="large", availability="multi-region",
                           needs_containers=True)
        report = free_tier_report(req)
        self.assertFalse(report["free_friendly"])
        text = " ".join(report["blockers"])
        self.assertIn("Kubernetes", text)
        self.assertIn("Multi-region", text)
        self.assertIn("Large scale", text)
        self.assertIn("several clouds", text)
        md = report_markdown(report)
        self.assertIn("# Free-tier report: big", md)
        self.assertIn("usually not", md)


if __name__ == "__main__":
    unittest.main()
