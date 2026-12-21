"""Static checks for the concept templates.

These checks prove the templates are present, internally labelled as
concept-only, and free of credential-shaped strings. They do NOT prove
the Terraform or Kubernetes files would apply cleanly: that needs the
real tools and a real account, which this lab deliberately avoids.
"""

from __future__ import annotations

import re
from pathlib import Path

TERRAFORM_DIRS = ("aws", "azure", "gcp")
KUBERNETES_OVERLAYS = ("aws-eks", "azure-aks", "gcp-gke")

_SECRET_PATTERNS = (
    re.compile(r"AKIA[0-9A-Z]{16}"),                      # AWS access key id
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),    # private key block
    re.compile(r"(?i)(password|secret|token)\s*[:=]\s*[\"'][^\"']{8,}[\"']"),
    re.compile(r"ghp_[A-Za-z0-9]{20,}"),                  # GitHub token
)


def default_templates_root() -> Path:
    # src/multicloud/templates.py -> repo root is two levels up.
    return Path(__file__).resolve().parents[2] / "templates"


def _balanced_braces(text: str) -> bool:
    depth = 0
    for char in text:
        if char == "{":
            depth += 1
        elif char == "}":
            depth -= 1
            if depth < 0:
                return False
    return depth == 0


def validate_templates(root: Path | None = None) -> list[str]:
    """Return problems found under templates/; empty list means clean."""
    root = Path(root) if root is not None else default_templates_root()
    problems: list[str] = []
    if not root.is_dir():
        return [f"templates directory not found: {root}"]

    for cloud in TERRAFORM_DIRS:
        folder = root / "terraform" / cloud
        for filename in ("main.tf", "variables.tf", "outputs.tf"):
            path = folder / filename
            if not path.is_file():
                problems.append(f"missing {path.relative_to(root)}")
                continue
            text = path.read_text(encoding="utf-8")
            if filename == "main.tf" and "CONCEPT TEMPLATE" not in text:
                problems.append(f"{cloud}/main.tf lacks CONCEPT TEMPLATE label")
            if not _balanced_braces(text):
                problems.append(f"{cloud}/{filename}: unbalanced braces")

    base = root / "kubernetes" / "base"
    for filename in ("kustomization.yaml", "deployment.yaml", "service.yaml",
                     "configmap.yaml", "hpa.yaml", "pdb.yaml",
                     "networkpolicy.yaml"):
        if not (base / filename).is_file():
            problems.append(f"missing kubernetes/base/{filename}")
    deployment = base / "deployment.yaml"
    if deployment.is_file():
        text = deployment.read_text(encoding="utf-8")
        for marker in ("runAsNonRoot: true", "readOnlyRootFilesystem: true",
                       "allowPrivilegeEscalation: false", "resources:",
                       "readinessProbe:", "livenessProbe:"):
            if marker not in text:
                problems.append(f"deployment.yaml lacks {marker!r}")
        for line in text.splitlines():
            stripped = line.strip()
            if stripped.startswith("image:") and stripped.endswith(":latest"):
                problems.append("deployment.yaml uses :latest image tag")
    for overlay in KUBERNETES_OVERLAYS:
        folder = root / "kubernetes" / "overlays" / overlay
        for filename in ("kustomization.yaml", "ingress.yaml"):
            if not (folder / filename).is_file():
                problems.append(f"missing kubernetes/overlays/{overlay}/{filename}")

    for path in sorted(root.rglob("*")):
        if path.is_file() and path.suffix in {".tf", ".yaml", ".yml", ".md"}:
            text = path.read_text(encoding="utf-8")
            for pattern in _SECRET_PATTERNS:
                if pattern.search(text):
                    problems.append(
                        f"{path.relative_to(root)}: credential-shaped "
                        f"string matching {pattern.pattern!r}")
    return problems
