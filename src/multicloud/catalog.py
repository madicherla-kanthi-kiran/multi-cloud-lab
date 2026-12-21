"""Service catalog: one primary equivalent per provider and category.

This is a learning map, not an exhaustive product list. Every cloud has
several options per category (for example different database engines);
the catalog picks the most common starting point so architectures can be
compared like for like. Service names are the providers' public product
names. No pricing is recorded here: prices change by region and over
time, so cost guidance in this project stays qualitative.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass

PROVIDERS = ("aws", "azure", "gcp")
PROVIDER_LABELS = {"aws": "AWS", "azure": "Microsoft Azure", "gcp": "Google Cloud"}

CATEGORIES = (
    "compute",
    "storage",
    "database",
    "kubernetes",
    "serverless",
    "monitoring",
    "iam",
    "secrets",
)
CATEGORY_LABELS = {
    "compute": "Compute (VMs)",
    "storage": "Object storage",
    "database": "Relational database",
    "kubernetes": "Managed Kubernetes",
    "serverless": "Serverless functions",
    "monitoring": "Monitoring and logs",
    "iam": "Identity and access (IAM)",
    "secrets": "Secrets management",
}

LOCK_IN_LEVELS = ("low", "medium", "high")


@dataclass(frozen=True)
class Service:
    provider: str
    category: str
    name: str
    purpose: str
    notes: str
    watch_out: str
    lock_in: str  # one of LOCK_IN_LEVELS, judged by interface portability
    lock_in_reason: str

    def to_dict(self) -> dict:
        return asdict(self)


def _s(provider, category, name, purpose, notes, watch_out, lock_in, reason):
    return Service(provider, category, name, purpose, notes, watch_out,
                   lock_in, reason)


CATALOG = (
    # --- AWS -------------------------------------------------------------
    _s("aws", "compute", "Amazon EC2",
       "Virtual machines for workloads that need OS-level control.",
       "Choose instance family by CPU/memory shape; use Auto Scaling groups "
       "instead of single long-lived instances.",
       "Idle instances and unattached volumes keep billing; patching the OS "
       "is your job.",
       "medium", "VM images and instance metadata APIs differ per cloud."),
    _s("aws", "storage", "Amazon S3",
       "Object storage for files, backups, static assets and data lakes.",
       "Versioning, lifecycle rules and block-public-access are the three "
       "settings to turn on first.",
       "Data transfer out and per-request charges surprise people more "
       "than storage itself.",
       "low", "The S3 API is widely emulated, though not identically."),
    _s("aws", "database", "Amazon RDS for PostgreSQL",
       "Managed PostgreSQL with automated backups and failover options.",
       "Multi-AZ gives a synchronous standby; read replicas are separate "
       "and asynchronous.",
       "Storage, IOPS, backups and cross-region replicas each add cost; "
       "test restore, not just backup.",
       "low", "Plain PostgreSQL SQL and drivers port cleanly."),
    _s("aws", "kubernetes", "Amazon EKS",
       "Managed Kubernetes control plane; you still own the worker nodes.",
       "IRSA maps a Kubernetes service account to an IAM role, so pods "
       "need no stored AWS keys.",
       "Load balancers, NAT gateways and node groups around the cluster "
       "often cost more than the control plane.",
       "low", "Standard Kubernetes API; add-ons and IAM wiring are AWS-specific."),
    _s("aws", "serverless", "AWS Lambda",
       "Run short event-driven functions without managing servers.",
       "Best for spiky or event-shaped work; package size, timeout and "
       "concurrency limits shape the design.",
       "Chatty functions calling paid services per request can cost more "
       "than a small always-on service.",
       "medium", "Event formats and IAM integration are AWS-specific."),
    _s("aws", "monitoring", "Amazon CloudWatch",
       "Metrics, logs, alarms and dashboards for AWS resources and apps.",
       "Set log retention explicitly; default retention can be forever.",
       "Custom metrics, high-cardinality dimensions and long log retention "
       "grow the bill quietly.",
       "medium", "Query languages and alarm models do not port directly."),
    _s("aws", "iam", "AWS IAM",
       "Users, roles and policies controlling who can do what in an account.",
       "Prefer roles over long-lived access keys; scope policies to "
       "specific resources and actions.",
       "An over-broad policy (wildcard actions/resources) is the most "
       "common serious cloud mistake.",
       "high", "Policy language and permission model are unique to AWS."),
    _s("aws", "secrets", "AWS Secrets Manager",
       "Stores and rotates credentials, API keys and database passwords.",
       "Automatic rotation is built in for supported databases; apps fetch "
       "secrets at runtime via their IAM role.",
       "Per-secret and per-API-call charges add up if every request "
       "fetches a secret; cache with a short TTL.",
       "medium", "Rotation hooks and SDK calls are AWS-specific."),

    # --- Azure -----------------------------------------------------------
    _s("azure", "compute", "Azure Virtual Machines",
       "Virtual machines grouped in resource groups, scaled with VM scale sets.",
       "Availability zones and managed disks are the reliability basics; "
       "tag everything for cost reports.",
       "Stopped-but-not-deallocated VMs can still bill for compute; disks "
       "bill either way.",
       "medium", "Images, extensions and metadata endpoints are Azure-specific."),
    _s("azure", "storage", "Azure Blob Storage",
       "Object storage in storage accounts, with hot/cool/archive tiers.",
       "Access tier choice is the main cost lever; lifecycle policies move "
       "blobs between tiers automatically.",
       "Retrieval from archive tier is slow and charged; egress still "
       "applies on top.",
       "medium", "Blob API differs from S3; SDKs hide some but not all of it."),
    _s("azure", "database", "Azure Database for PostgreSQL",
       "Managed PostgreSQL (Flexible Server) with zone-redundant options.",
       "Flexible Server is the current default; check which extensions "
       "your app needs before committing.",
       "Compute tier, storage and backup redundancy are separate cost "
       "decisions.",
       "low", "Plain PostgreSQL SQL and drivers port cleanly."),
    _s("azure", "kubernetes", "Azure Kubernetes Service (AKS)",
       "Managed Kubernetes integrated with Azure networking and identity.",
       "Workload identity federates pod service accounts to Entra ID, so "
       "pods need no stored credentials.",
       "Node pools, load balancers and egress around the cluster dominate "
       "cost, not the control plane.",
       "low", "Standard Kubernetes API; identity and ingress wiring are Azure-specific."),
    _s("azure", "serverless", "Azure Functions",
       "Event-driven functions with consumption or dedicated hosting plans.",
       "Consumption plan scales to zero; cold starts are the trade-off to "
       "measure, not assume.",
       "Always-ready instances and premium plans remove the scale-to-zero "
       "saving; check which plan you are on.",
       "medium", "Bindings and triggers are Azure-specific concepts."),
    _s("azure", "monitoring", "Azure Monitor",
       "Metrics, logs (Log Analytics), alerts and Application Insights.",
       "Log Analytics charges by data ingested and retained; sample and "
       "filter at the source.",
       "Verbose application logs ingested at full fidelity are a classic "
       "runaway cost.",
       "medium", "KQL queries and alert rules do not port directly."),
    _s("azure", "iam", "Microsoft Entra ID + Azure RBAC",
       "Identity directory plus role-based access control on Azure resources.",
       "Managed identities let Azure resources authenticate without stored "
       "secrets; assign roles at the narrowest scope.",
       "Broad roles at subscription scope grant far more than most teams "
       "intend.",
       "high", "Directory, role definitions and scopes are unique to Azure."),
    _s("azure", "secrets", "Azure Key Vault",
       "Stores secrets, keys and certificates with RBAC or access policies.",
       "Soft-delete and purge protection prevent accidental permanent loss "
       "of secrets.",
       "Deleted vaults and secret versions linger; plan naming and cleanup "
       "before creating many vaults.",
       "medium", "SDK and identity integration are Azure-specific."),

    # --- GCP -------------------------------------------------------------
    _s("gcp", "compute", "Compute Engine",
       "Virtual machines with custom machine types and live migration.",
       "Custom CPU/memory shapes avoid paying for a fixed size you do not "
       "need; use instance groups for scaling.",
       "Idle instances, snapshots and external IPs each bill separately.",
       "medium", "Images and metadata server details are GCP-specific."),
    _s("gcp", "storage", "Cloud Storage",
       "Object storage with storage classes from Standard to Archive.",
       "Uniform bucket-level access simplifies permissions; lifecycle "
       "rules move objects to colder classes.",
       "Retrieval and egress charges apply, especially from colder classes.",
       "medium", "XML API is S3-like; the native JSON API and IAM model differ."),
    _s("gcp", "database", "Cloud SQL for PostgreSQL",
       "Managed PostgreSQL with high-availability and read replica options.",
       "Regional HA keeps a standby in another zone; point-in-time "
       "recovery needs backups plus logs.",
       "HA doubles the instance cost shape; storage auto-growth can mask "
       "a runaway table.",
       "low", "Plain PostgreSQL SQL and drivers port cleanly."),
    _s("gcp", "kubernetes", "Google Kubernetes Engine (GKE)",
       "Managed Kubernetes; Autopilot mode manages nodes for you.",
       "Workload Identity maps pod service accounts to Google service "
       "accounts without key files.",
       "Autopilot vs Standard changes what you pay for and control; "
       "egress and load balancers still add up.",
       "low", "Standard Kubernetes API; identity and ingress wiring are GCP-specific."),
    _s("gcp", "serverless", "Cloud Run functions",
       "Event-driven functions (formerly Cloud Functions) on Cloud Run.",
       "HTTP functions can also be deployed as full Cloud Run services "
       "when you need more control.",
       "Minimum instances remove scale-to-zero savings; outbound calls "
       "per request still cost.",
       "medium", "Event formats (Eventarc) and IAM integration are GCP-specific."),
    _s("gcp", "monitoring", "Cloud Monitoring + Cloud Logging",
       "Metrics, logs, uptime checks, alerting and dashboards.",
       "Log exclusion filters and metric cardinality control are the main "
       "cost levers.",
       "High-cardinality custom metrics and unfiltered debug logs grow "
       "costs quietly.",
       "medium", "Query language and alert model do not port directly."),
    _s("gcp", "iam", "Cloud IAM",
       "Roles and policies on projects, folders and individual resources.",
       "Predefined roles are safer than primitive Owner/Editor; service "
       "accounts are identities, not key files to download.",
       "Downloaded service-account keys are a frequent leak; prefer "
       "short-lived credentials.",
       "high", "Policy bindings and role hierarchy are unique to GCP."),
    _s("gcp", "secrets", "Secret Manager",
       "Stores versioned secrets with IAM-controlled access and replication.",
       "Pin or deliberately float secret versions; replication policy "
       "decides which regions hold copies.",
       "Per-version and per-access charges reward caching and cleaning up "
       "old versions.",
       "medium", "SDK calls and replication model are GCP-specific."),
)


def _check_provider(provider: str) -> str:
    provider = provider.strip().lower()
    if provider not in PROVIDERS:
        raise ValueError(
            f"unknown provider {provider!r}; expected one of {', '.join(PROVIDERS)}")
    return provider


def _check_category(category: str) -> str:
    category = category.strip().lower()
    if category not in CATEGORIES:
        raise ValueError(
            f"unknown category {category!r}; expected one of {', '.join(CATEGORIES)}")
    return category


def get_service(provider: str, category: str) -> Service:
    provider, category = _check_provider(provider), _check_category(category)
    for service in CATALOG:
        if service.provider == provider and service.category == category:
            return service
    raise KeyError(f"no catalog entry for {provider}/{category}")  # pragma: no cover


def services_for_provider(provider: str) -> tuple[Service, ...]:
    provider = _check_provider(provider)
    by_category = {s.category: s for s in CATALOG if s.provider == provider}
    return tuple(by_category[c] for c in CATEGORIES)


def services_for_category(category: str) -> tuple[Service, ...]:
    category = _check_category(category)
    by_provider = {s.provider: s for s in CATALOG if s.category == category}
    return tuple(by_provider[p] for p in PROVIDERS)


def search(query: str) -> tuple[Service, ...]:
    """Case-insensitive substring search over name, purpose and notes."""
    needle = query.strip().lower()
    if not needle:
        return ()
    return tuple(
        s for s in CATALOG
        if needle in " ".join(
            (s.name, s.purpose, s.notes, s.category, s.provider)).lower())


def validate_catalog(catalog=CATALOG) -> list[str]:
    """Return completeness/consistency problems; empty list means valid."""
    problems: list[str] = []
    seen: set[tuple[str, str]] = set()
    for service in catalog:
        key = (service.provider, service.category)
        if key in seen:
            problems.append(f"duplicate entry for {key[0]}/{key[1]}")
        seen.add(key)
        if service.provider not in PROVIDERS:
            problems.append(f"{service.name}: unknown provider {service.provider!r}")
        if service.category not in CATEGORIES:
            problems.append(f"{service.name}: unknown category {service.category!r}")
        if service.lock_in not in LOCK_IN_LEVELS:
            problems.append(f"{service.name}: bad lock-in level {service.lock_in!r}")
        for field in ("name", "purpose", "notes", "watch_out", "lock_in_reason"):
            if not getattr(service, field).strip():
                problems.append(f"{key[0]}/{key[1]}: empty {field}")
    for provider in PROVIDERS:
        for category in CATEGORIES:
            if (provider, category) not in seen:
                problems.append(f"missing entry for {provider}/{category}")
    return problems
