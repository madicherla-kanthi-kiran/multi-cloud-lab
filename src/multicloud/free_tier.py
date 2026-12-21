"""Free-tier planning notes: which categories can start at zero cost.

All three major clouds offer some form of free tier, but the details
change often and differ by account age and region. This module
therefore stays qualitative, like the rest of the project: no prices,
no quotas, no promises. It records, per catalog category, whether a
free starting point usually exists and what to verify on the
provider's own free-tier page before relying on it.

``free_tier_report`` takes planner ``Requirements`` and flags the
choices that usually take a design out of free territory entirely
(managed Kubernetes control planes, multi-region availability, large
scale), so a learner can reshape the plan before opening an account.
Nothing here contacts a cloud provider or needs credentials.
"""

from __future__ import annotations

from dataclasses import dataclass

from .catalog import CATEGORIES, PROVIDERS, get_service

# category -> (usually has a free starting point, what to verify)
_CATEGORY_NOTES = {
    "compute": (True, "Free VM offers are usually time-limited for new "
                      "accounts or restricted to small instance shapes; "
                      "check eligibility and what happens when it ends."),
    "storage": (True, "Object storage commonly has a small always-free "
                      "allowance; check request and data-transfer terms, "
                      "not just stored volume."),
    "database": (True, "Managed databases often have a new-account free "
                       "period rather than an always-free tier; check "
                       "whether backups and storage are included."),
    "kubernetes": (False, "Managed control planes are usually billed "
                          "even when worker nodes are small; a single "
                          "free VM running a lightweight cluster is the "
                          "usual zero-cost learning route."),
    "serverless": (True, "Function platforms commonly include a monthly "
                         "free request allowance; check duration, memory "
                         "and log-ingestion terms."),
    "monitoring": (True, "Basic metrics and a small log volume are "
                         "commonly free; check retention and custom "
                         "metric terms before adding dashboards."),
    "iam": (True, "Identity and access management itself is generally "
                  "not billed; the resources it protects are."),
    "secrets": (True, "Secret stores often have a small free allowance "
                      "or a new-account period; check per-secret and "
                      "per-request terms."),
}


@dataclass(frozen=True)
class FreeTierNote:
    provider: str
    category: str
    service: str
    free_starting_point: bool
    verify: str

    def to_dict(self) -> dict:
        return {
            "provider": self.provider,
            "category": self.category,
            "service": self.service,
            "free_starting_point": self.free_starting_point,
            "verify": self.verify,
        }


def note_for(provider: str, category: str) -> FreeTierNote:
    """Free-tier note for one catalog cell (validates provider/category)."""
    service = get_service(provider, category)  # raises on unknown values
    free, verify = _CATEGORY_NOTES[category]
    return FreeTierNote(provider=provider, category=category,
                        service=service.name,
                        free_starting_point=free, verify=verify)


def notes_for_provider(provider: str) -> tuple[FreeTierNote, ...]:
    return tuple(note_for(provider, category) for category in CATEGORIES)


def all_notes() -> tuple[FreeTierNote, ...]:
    return tuple(note_for(provider, category)
                 for provider in PROVIDERS for category in CATEGORIES)


def free_tier_report(requirements) -> dict:
    """Assess planner requirements against free-tier reality.

    Returns the per-category notes for the chosen providers plus
    plain-language blockers: design choices that usually cannot stay
    free no matter how small they start.
    """
    blockers: list[str] = []
    if getattr(requirements, "needs_containers", False):
        blockers.append(
            "Managed Kubernetes: control planes are usually billed; "
            "learn on a single small VM or a local cluster first.")
    if getattr(requirements, "availability", "") == "multi-region":
        blockers.append(
            "Multi-region availability duplicates compute, storage and "
            "data transfer; it is not a free-tier design.")
    if getattr(requirements, "scale", "") == "large":
        blockers.append(
            "Large scale exceeds free allowances by design; prototype "
            "at small scale and measure before scaling.")
    if len(getattr(requirements, "providers", ())) > 1:
        blockers.append(
            "Running the same workload on several clouds at once "
            "multiplies cost; compare on paper, deploy on one.")
    notes = [note.to_dict()
             for provider in requirements.providers
             for note in notes_for_provider(provider)]
    return {
        "name": requirements.name,
        "providers": list(requirements.providers),
        "free_friendly": not blockers,
        "blockers": blockers,
        "notes": notes,
        "disclaimer": "Qualitative guidance only. Free-tier terms "
                      "change; verify on each provider's official "
                      "free-tier page before relying on them.",
    }


def report_markdown(report: dict) -> str:
    lines = [f"# Free-tier report: {report['name']}", ""]
    lines.append("Free-friendly design: "
                 + ("yes" if report["free_friendly"] else "no"))
    if report["blockers"]:
        lines += ["", "## Blockers", ""]
        lines += [f"- {blocker}" for blocker in report["blockers"]]
    lines += ["", "## Category notes", "",
              "| Provider | Category | Service | Free starting point |",
              "|---|---|---|---|"]
    for note in report["notes"]:
        lines.append(
            f"| {note['provider']} | {note['category']} | "
            f"{note['service']} | "
            f"{'usually' if note['free_starting_point'] else 'usually not'} |")
    lines += ["", report["disclaimer"], ""]
    return "\n".join(lines)
