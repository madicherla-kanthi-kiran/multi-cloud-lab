import json
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from multicloud.planner import Requirements, build_plan

ROOT = Path(__file__).resolve().parents[1]


def plan(**overrides):
    data = {"name": "test-app"}
    data.update(overrides)
    return build_plan(Requirements.from_dict(data))


class PlannerTests(unittest.TestCase):
    def test_default_container_plan_includes_core_categories(self):
        result = plan()
        categories = result.provider_plans[0].categories
        for expected in ("compute", "storage", "database", "kubernetes",
                         "monitoring", "iam", "secrets"):
            self.assertIn(expected, categories)
        self.assertNotIn("serverless", categories)

    def test_always_on_categories_present_in_every_shape(self):
        for overrides in (
            {"needs_containers": False, "needs_serverless": True},
            {"needs_containers": False, "needs_serverless": False},
            {"workload": "static-site", "needs_containers": False},
        ):
            categories = plan(**overrides).provider_plans[0].categories
            for expected in ("monitoring", "iam", "secrets"):
                self.assertIn(expected, categories, overrides)

    def test_serverless_only_plan_has_no_kubernetes_or_vms(self):
        categories = plan(needs_containers=False,
                          needs_serverless=True).provider_plans[0].categories
        self.assertIn("serverless", categories)
        self.assertNotIn("kubernetes", categories)
        self.assertNotIn("compute", categories)

    def test_vm_plan_when_no_containers_or_serverless(self):
        result = plan(needs_containers=False, needs_serverless=False)
        categories = result.provider_plans[0].categories
        self.assertIn("compute", categories)
        self.assertNotIn("kubernetes", categories)

    def test_static_site_needs_no_server(self):
        result = plan(workload="static-site", needs_containers=False,
                      needs_database=False)
        categories = result.provider_plans[0].categories
        self.assertIn("storage", categories)
        self.assertNotIn("compute", categories)
        self.assertNotIn("database", categories)

    def test_three_cloud_plan_maps_equivalent_services(self):
        result = plan(providers=["aws", "azure", "gcp"])
        self.assertEqual([p.provider for p in result.provider_plans],
                         ["aws", "azure", "gcp"])
        k8s = {p.provider: next(c.service for c in p.components
                                if c.category == "kubernetes")
               for p in result.provider_plans}
        self.assertEqual(k8s["aws"], "Amazon EKS")
        self.assertIn("AKS", k8s["azure"])
        self.assertIn("GKE", k8s["gcp"])
        # Same categories on every cloud: like-for-like comparison.
        category_lists = [p.categories for p in result.provider_plans]
        self.assertEqual(category_lists[0], category_lists[1])
        self.assertEqual(category_lists[1], category_lists[2])

    def test_multi_cloud_and_cost_warnings(self):
        result = plan(providers=["aws", "gcp"], scale="small",
                      budget_posture="minimise")
        joined = " ".join(result.warnings)
        self.assertIn("Multi-cloud duplicates", joined)
        self.assertIn("more platform than the workload needs", joined)

    def test_confidential_and_single_zone_risk_notes(self):
        result = plan(data_sensitivity="confidential",
                      availability="single-zone", scale="large")
        self.assertTrue(any("Confidential data" in n
                            for n in result.risk_notes))
        self.assertTrue(any("Single-zone" in n for n in result.risk_notes))
        self.assertTrue(any("zone failure is a full outage" in w
                            for w in result.warnings))

    def test_cost_notes_have_no_prices_but_name_drivers(self):
        result = plan(providers=["aws", "azure", "gcp"],
                      availability="multi-region")
        text = " ".join(result.cost_notes)
        self.assertIsNone(re.search(r"[$₹€£]\s?\d|\d+\s?(USD|INR)", text))
        self.assertIn("data-transfer", text)
        self.assertIn("pricing calculator", text)

    def test_lock_in_counts_sum_to_components(self):
        provider_plan = plan().provider_plans[0]
        counts = provider_plan.lock_in_counts()
        self.assertEqual(sum(counts.values()), len(provider_plan.components))
        self.assertGreaterEqual(counts["high"], 1)  # IAM is always high

    def test_plan_is_json_serialisable(self):
        data = plan(providers=["aws", "gcp"]).to_dict()
        encoded = json.dumps(data)
        self.assertIn("lock_in_counts", encoded)
        self.assertEqual(data["requirements"]["providers"], ["aws", "gcp"])

    def test_validation_errors(self):
        bad_inputs = [
            {"name": ""},
            {"name": "x", "providers": []},
            {"name": "x", "providers": ["aws", "aws"]},
            {"name": "x", "providers": ["oracle"]},
            {"name": "x", "workload": "mainframe"},
            {"name": "x", "scale": "huge"},
            {"name": "x", "needs_database": "yes"},
            {"name": "x", "surprise_field": True},
        ]
        for data in bad_inputs:
            with self.assertRaises(ValueError, msg=str(data)):
                Requirements.from_dict(data)

    def test_example_files_all_plan_successfully(self):
        examples = sorted((ROOT / "examples").glob("*.json"))
        self.assertEqual(len(examples), 3)
        for path in examples:
            req = Requirements.from_dict(
                json.loads(path.read_text(encoding="utf-8")))
            result = build_plan(req)
            self.assertTrue(result.provider_plans, path.name)
            self.assertTrue(result.next_steps, path.name)


if __name__ == "__main__":
    unittest.main()
