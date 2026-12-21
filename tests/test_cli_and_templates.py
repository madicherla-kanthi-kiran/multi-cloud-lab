import contextlib
import io
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from multicloud.cli import main
from multicloud.templates import validate_templates

ROOT = Path(__file__).resolve().parents[1]


def run_cli(argv):
    stdout, stderr = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(stdout), \
            contextlib.redirect_stderr(stderr):
        code = main(argv)
    return code, stdout.getvalue(), stderr.getvalue()


class CliTests(unittest.TestCase):
    def test_catalog_table_and_json(self):
        code, out, _ = run_cli(["catalog", "--provider", "aws"])
        self.assertEqual(code, 0)
        self.assertIn("Amazon EKS", out)
        code, out, _ = run_cli(["catalog", "--format", "json"])
        self.assertEqual(code, 0)
        self.assertEqual(len(json.loads(out)), 24)

    def test_catalog_search(self):
        code, out, _ = run_cli(["catalog", "--search", "postgres",
                                "--format", "json"])
        self.assertEqual(code, 0)
        providers = {row["provider"] for row in json.loads(out)}
        self.assertEqual(providers, {"aws", "azure", "gcp"})

    def test_compare_category(self):
        code, out, _ = run_cli(["compare", "--category", "secrets"])
        self.assertEqual(code, 0)
        for name in ("AWS Secrets Manager", "Azure Key Vault",
                     "Secret Manager"):
            self.assertIn(name, out)

    def test_plan_from_example_file(self):
        code, out, _ = run_cli(
            ["plan", "--input", str(ROOT / "examples" / "web-api.json")])
        self.assertEqual(code, 0)
        self.assertIn("# Architecture plan: orders-web-api", out)
        self.assertIn("Amazon EKS", out)
        self.assertIn("qualitative, no prices", out)

    def test_plan_json_format(self):
        code, out, _ = run_cli(["plan", "--providers", "azure",
                                "--format", "json"])
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertEqual(data["provider_plans"][0]["provider"], "azure")

    def test_demo_and_validate(self):
        code, out, _ = run_cli(["demo"])
        self.assertEqual(code, 0)
        self.assertIn("no account, no credentials, no prices", out)
        code, out, _ = run_cli(["validate"])
        self.assertEqual(code, 0)
        self.assertIn("24 services", out)

    def test_bad_input_returns_2_not_traceback(self):
        code, _, err = run_cli(["plan", "--input",
                                str(ROOT / "examples" / "missing.json")])
        self.assertEqual(code, 2)
        self.assertIn("error:", err)
        code, _, err = run_cli(["plan", "--providers", "oracle"])
        self.assertEqual(code, 2)
        self.assertIn("unknown providers", err)


class TemplateTests(unittest.TestCase):
    def test_templates_validate_clean(self):
        self.assertEqual(validate_templates(), [])

    def test_terraform_template_per_cloud(self):
        for cloud in ("aws", "azure", "gcp"):
            folder = ROOT / "templates" / "terraform" / cloud
            main_tf = (folder / "main.tf").read_text(encoding="utf-8")
            self.assertIn("CONCEPT TEMPLATE", main_tf)
            self.assertIn("Do not apply unchanged", main_tf)
            variables = (folder / "variables.tf").read_text(encoding="utf-8")
            self.assertIn('variable "db_password"', variables)
            self.assertIn("sensitive   = true", variables)

    def test_kubernetes_overlays_bind_cloud_identity(self):
        overlays = ROOT / "templates" / "kubernetes" / "overlays"
        aws = (overlays / "aws-eks" / "patch-serviceaccount.yaml") \
            .read_text(encoding="utf-8")
        azure = (overlays / "azure-aks" / "patch-serviceaccount.yaml") \
            .read_text(encoding="utf-8")
        gcp = (overlays / "gcp-gke" / "patch-serviceaccount.yaml") \
            .read_text(encoding="utf-8")
        self.assertIn("eks.amazonaws.com/role-arn", aws)
        self.assertIn("azure.workload.identity/client-id", azure)
        self.assertIn("iam.gke.io/gcp-service-account", gcp)

    def test_no_credential_shaped_strings_in_repo_text(self):
        # validate_templates scans templates/; this extends the same
        # idea to docs and examples.
        import re
        pattern = re.compile(
            r"AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----|ghp_[A-Za-z0-9]{20,}")
        for folder in ("docs", "examples"):
            for path in (ROOT / folder).rglob("*"):
                if path.is_file():
                    self.assertIsNone(
                        pattern.search(path.read_text(encoding="utf-8")),
                        str(path))


if __name__ == "__main__":
    unittest.main()
