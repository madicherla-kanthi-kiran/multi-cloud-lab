"""Architecture planner: requirements in, per-provider plan out.

The planner is a transparent rule set, not an oracle. Every component
carries the reason it was chosen so a human can disagree with it.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field

from . import cost_risk
from .catalog import CATEGORIES, PROVIDERS, get_service

WORKLOADS = ("web-api", "batch", "event-driven", "static-site")
SCALES = ("small", "medium", "large")
AVAILABILITY = ("single-zone", "multi-zone", "multi-region")
SENSITIVITY = ("public", "internal", "confidential")
BUDGET_POSTURES = ("minimise", "balanced", "performance")

# Starting replica counts for container workloads. A starting point to
# load-test from, not a sizing claim.
_STARTING_REPLICAS = {"small": 2, "medium": 3, "large": 5}


@dataclass(frozen=True)
class Requirements:
    name: str
    providers: tuple[str, ...] = ("aws",)
    workload: str = "web-api"
    scale: str = "small"
    availability: str = "multi-zone"
    data_sensitivity: str = "internal"
    budget_posture: str = "balanced"
    needs_containers: bool = True
    needs_serverless: bool = False
    needs_database: bool = True
    needs_object_storage: bool = True

    @classmethod
    def from_dict(cls, data: dict) -> "Requirements":
        if not isinstance(data, dict):
            raise ValueError("requirements must be a JSON object")
        allowed = set(cls.__dataclass_fields__)
        unknown = sorted(set(data) - allowed)
        if unknown:
            raise ValueError(f"unknown requirement fields: {', '.join(unknown)}")
        kwargs = dict(data)
        if "providers" in kwargs:
            if not isinstance(kwargs["providers"], list):
                raise ValueError("providers must be a list")
            kwargs["providers"] = tuple(kwargs["providers"])
        req = cls(**kwargs)
        req.validate()
        return req

    def validate(self) -> None:
        if not self.name or not str(self.name).strip():
            raise ValueError("name must not be empty")
        if not self.providers:
            raise ValueError("providers must list at least one provider")
        lowered = [str(p).strip().lower() for p in self.providers]
        bad = [p for p in lowered if p not in PROVIDERS]
        if bad:
            raise ValueError(
                f"unknown providers: {', '.join(bad)} "
                f"(expected any of {', '.join(PROVIDERS)})")
        if len(set(lowered)) != len(lowered):
            raise ValueError("providers must not contain duplicates")
        for field_name, value, options in (
            ("workload", self.workload, WORKLOADS),
            ("scale", self.scale, SCALES),
            ("availability", self.availability, AVAILABILITY),
            ("data_sensitivity", self.data_sensitivity, SENSITIVITY),
            ("budget_posture", self.budget_posture, BUDGET_POSTURES),
        ):
            if value not in options:
                raise ValueError(
                    f"{field_name} must be one of {', '.join(options)}; "
                    f"got {value!r}")
        for flag in ("needs_containers", "needs_serverless",
                     "needs_database", "needs_object_storage"):
            if not isinstance(getattr(self, flag), bool):
                raise ValueError(f"{flag} must be true or false")

    @property
    def normalised_providers(self) -> tuple[str, ...]:
        return tuple(str(p).strip().lower() for p in self.providers)


@dataclass(frozen=True)
class Component:
    category: str
    service: str
    role: str
    why: str
    lock_in: str
    lock_in_reason: str


@dataclass
class ProviderPlan:
    provider: str
    components: list[Component]

    @property
    def categories(self) -> list[str]:
        return [c.category for c in self.components]

    def lock_in_counts(self) -> dict[str, int]:
        counts = {"low": 0, "medium": 0, "high": 0}
        for component in self.components:
            counts[component.lock_in] += 1
        return counts


@dataclass
class Plan:
    requirements: Requirements
    provider_plans: list[ProviderPlan]
    warnings: list[str] = field(default_factory=list)
    cost_notes: list[str] = field(default_factory=list)
    risk_notes: list[str] = field(default_factory=list)
    next_steps: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        data = asdict(self)
        data["requirements"]["providers"] = list(
            self.requirements.normalised_providers)
        for provider_plan, rendered in zip(self.provider_plans,
                                           data["provider_plans"]):
            rendered["lock_in_counts"] = provider_plan.lock_in_counts()
        return data


def _selected_categories(req: Requirements) -> list[tuple[str, str, str]]:
    """Return (category, role, why) triples in catalog order."""
    chosen: dict[str, tuple[str, str]] = {}

    if req.needs_containers:
        replicas = _STARTING_REPLICAS[req.scale]
        chosen["kubernetes"] = (
            f"Runs the {req.workload} containers "
            f"(start at {replicas} replicas, then load-test)",
            "Containers were requested; managed Kubernetes keeps the "
            "workload portable across clouds.")
        chosen["compute"] = (
            "Worker node capacity for the cluster",
            "Managed Kubernetes still needs nodes unless a serverless "
            "node mode is chosen; size nodes to the replica count.")
    if req.needs_serverless:
        chosen["serverless"] = (
            "Event handlers and glue code",
            "Serverless was requested; it suits spiky, short, "
            "event-shaped work with no idle capacity.")
    if not req.needs_containers and not req.needs_serverless:
        chosen["compute"] = (
            f"Hosts the {req.workload} workload directly",
            "Neither containers nor serverless were requested, so plain "
            "VMs are the honest default; you own patching and scaling.")
    if req.workload == "static-site" and not req.needs_containers \
            and not req.needs_serverless:
        chosen.pop("compute", None)
        chosen["storage"] = (
            "Hosts the static site files",
            "A static site needs object storage plus a CDN in front, "
            "not a running server.")
    elif req.needs_object_storage:
        chosen["storage"] = (
            "Files, uploads, backups and static assets",
            "Object storage was requested; keep blobs out of the "
            "database and off VM disks.")
    if req.needs_database:
        chosen["database"] = (
            "Relational data (PostgreSQL)",
            "A relational database was requested; PostgreSQL keeps the "
            "data layer portable across all three clouds.")
    chosen["monitoring"] = (
        "Metrics, logs, alarms and dashboards",
        "Always included: an architecture without observability cannot "
        "be operated or debugged.")
    chosen["iam"] = (
        "Least-privilege roles for people and workloads",
        "Always included: identity is the perimeter in cloud systems.")
    chosen["secrets"] = (
        "Runtime delivery of credentials and API keys",
        "Always included: secrets belong in a vault fetched at runtime, "
        "never in git or images.")
    return [(category, *chosen[category])
            for category in CATEGORIES if category in chosen]


def _warnings(req: Requirements) -> list[str]:
    warnings = []
    providers = req.normalised_providers
    if len(providers) > 1:
        warnings.append(
            "Multi-cloud duplicates IAM, monitoring and data layers. "
            "Prefer one primary cloud with portable interfaces "
            "(Kubernetes, PostgreSQL, object storage) unless a concrete "
            "requirement forces a second cloud.")
    if req.needs_containers and req.scale == "small" \
            and req.budget_posture == "minimise":
        warnings.append(
            "Kubernetes for a small, cost-sensitive workload is often "
            "more platform than the workload needs; compare a single "
            "managed container service or serverless first.")
    if req.needs_serverless and req.workload == "web-api" \
            and req.scale == "large":
        warnings.append(
            "Large steady web traffic on per-request serverless can "
            "cost more and hit concurrency limits; benchmark against "
            "containers before committing.")
    if req.availability == "multi-region":
        warnings.append(
            "Multi-region needs a data replication and failover design, "
            "not just a second copy of the compute; decide the recovery "
            "time/point objectives first.")
    if req.availability == "single-zone" and req.scale != "small":
        warnings.append(
            "Single-zone availability at medium/large scale means one "
            "zone failure is a full outage for many users.")
    if req.data_sensitivity == "confidential" and not req.needs_database \
            and not req.needs_object_storage:
        warnings.append(
            "Confidential data with no database or object storage "
            "selected: confirm where the data actually lives so it can "
            "be encrypted and audited.")
    return warnings


def build_plan(req: Requirements) -> Plan:
    req.validate()
    selected = _selected_categories(req)
    categories = [category for category, _, _ in selected]
    provider_plans = []
    for provider in req.normalised_providers:
        components = []
        for category, role, why in selected:
            service = get_service(provider, category)
            components.append(Component(
                category=category,
                service=service.name,
                role=role,
                why=why,
                lock_in=service.lock_in,
                lock_in_reason=service.lock_in_reason,
            ))
        provider_plans.append(ProviderPlan(provider=provider,
                                           components=components))
    multi = len(req.normalised_providers) > 1
    return Plan(
        requirements=req,
        provider_plans=provider_plans,
        warnings=_warnings(req),
        cost_notes=cost_risk.cost_notes(
            categories, multi_provider=multi,
            availability=req.availability,
            budget_posture=req.budget_posture),
        risk_notes=cost_risk.risk_notes(
            categories, multi_provider=multi,
            availability=req.availability,
            data_sensitivity=req.data_sensitivity,
            workload=req.workload),
        next_steps=[
            "Price the chosen shape in the provider's official pricing "
            "calculator using your region and expected usage.",
            "Set a budget alert and resource tags before creating "
            "anything in a real account.",
            "Review the concept templates under templates/ and adapt "
            "them; do not apply them unchanged.",
            "Write down backup restore and rollback steps, then test "
            "the restore before launch.",
        ],
    )
