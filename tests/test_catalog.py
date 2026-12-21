import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from multicloud.catalog import (CATALOG, CATEGORIES, PROVIDERS, get_service,
                                search, services_for_category,
                                services_for_provider, validate_catalog)


class CatalogTests(unittest.TestCase):
    def test_catalog_is_complete_grid(self):
        self.assertEqual(validate_catalog(), [])
        self.assertEqual(len(CATALOG), len(PROVIDERS) * len(CATEGORIES))
        self.assertEqual(len(CATALOG), 24)

    def test_every_cell_has_exactly_one_service(self):
        for provider in PROVIDERS:
            names = [s.category for s in services_for_provider(provider)]
            self.assertEqual(names, list(CATEGORIES))
        for category in CATEGORIES:
            providers = [s.provider for s in services_for_category(category)]
            self.assertEqual(providers, list(PROVIDERS))

    def test_known_mappings(self):
        self.assertEqual(get_service("aws", "kubernetes").name, "Amazon EKS")
        self.assertIn("AKS", get_service("azure", "kubernetes").name)
        self.assertIn("GKE", get_service("gcp", "kubernetes").name)
        self.assertEqual(get_service("aws", "storage").name, "Amazon S3")
        self.assertIn("PostgreSQL", get_service("gcp", "database").name)

    def test_case_insensitive_lookup(self):
        self.assertEqual(get_service(" AWS ", " IAM ").name, "AWS IAM")

    def test_unknown_provider_and_category_raise(self):
        with self.assertRaises(ValueError):
            get_service("oracle", "compute")
        with self.assertRaises(ValueError):
            get_service("aws", "quantum")

    def test_search(self):
        hits = search("kubernetes")
        self.assertEqual({s.provider for s in hits}, set(PROVIDERS))
        self.assertEqual(search(""), ())
        self.assertEqual(search("no-such-thing-xyz"), ())

    def test_no_prices_anywhere_in_catalog(self):
        price = re.compile(r"[$₹€£]\s?\d|\d+\s?(USD|INR|/month|per month)")
        for service in CATALOG:
            text = " ".join((service.purpose, service.notes,
                             service.watch_out, service.lock_in_reason))
            self.assertIsNone(price.search(text), service.name)

    def test_lock_in_ratings_are_valid(self):
        for service in CATALOG:
            self.assertIn(service.lock_in, ("low", "medium", "high"))
            self.assertTrue(service.lock_in_reason.strip())


if __name__ == "__main__":
    unittest.main()
