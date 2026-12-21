"""Qualitative cost and risk notes.

Deliberately no prices: cloud pricing varies by region, commitment and
date, and invented numbers would be worse than none. These notes name
the cost *drivers* and failure modes to check in the provider's own
pricing calculator and documentation before deploying anything.
"""

from __future__ import annotations

# Per-category drivers, applied whenever a plan includes that category.
CATEGORY_COST_NOTES = {
    "compute": "VMs bill while running whether busy or idle; right-size, "
               "schedule non-production off, and delete unattached disks.",
    "storage": "Storage itself is usually the small part; requests, "
               "retrieval from cold tiers and data transfer out dominate.",
    "database": "Instance size, storage/IOPS, backup retention and any "
                "standby or read replicas are separate charges.",
    "kubernetes": "Budget for worker nodes, load balancers, NAT/egress "
                  "and persistent volumes, not only the control plane.",
    "serverless": "Pay-per-request suits spiky traffic; steady high "
                  "volume can cost more than an always-on service.",
    "monitoring": "Log ingestion, retention and custom-metric cardinality "
                  "are the usual runaway costs; filter at the source.",
    "iam": "IAM itself is typically not billed per policy; the cost is "
           "the damage from an over-broad grant. Audit unused permissions.",
    "secrets": "Per-secret and per-access charges reward caching secrets "
               "briefly in memory instead of fetching per request.",
}

CATEGORY_RISK_NOTES = {
    "compute": "You own OS patching, image hardening and capacity; a "
               "single VM is a single point of failure.",
    "storage": "A public bucket or overly broad policy is a data breach; "
                "block public access and test with an unauthenticated request.",
    "database": "Backups that were never restored are a hope, not a plan; "
                "run a restore drill and note how long it took.",
    "kubernetes": "Cluster upgrades, add-on compatibility and node "
                  "capacity are ongoing work, not one-time setup.",
    "serverless": "Timeouts, cold starts and downstream rate limits shape "
                  "behaviour under load; test with realistic events.",
    "monitoring": "Alerts nobody reads are noise; every alert needs an "
                  "owner and a first action.",
    "iam": "Long-lived keys leak; prefer short-lived role credentials and "
           "least-privilege policies scoped to specific resources.",
    "secrets": "Secrets in git, images or logs stay compromised even after "
               "deletion; rotate first, then clean up.",
}


def cost_notes(categories, *, multi_provider: bool, availability: str,
               budget_posture: str) -> list[str]:
    notes = [CATEGORY_COST_NOTES[c] for c in categories
             if c in CATEGORY_COST_NOTES]
    if multi_provider:
        notes.append(
            "Running the same workload on more than one cloud duplicates "
            "fixed costs (clusters, databases, monitoring, support) and "
            "adds cross-cloud data-transfer charges; multi-cloud needs a "
            "reason stronger than preference.")
    if availability == "multi-region":
        notes.append(
            "Multi-region multiplies database, storage replication and "
            "cross-region transfer costs; confirm the recovery objective "
            "really requires it.")
    elif availability == "multi-zone":
        notes.append(
            "Multi-zone redundancy typically means paying for standby "
            "capacity that sits idle until a zone fails.")
    if budget_posture == "minimise":
        notes.append(
            "Minimise posture: set a budget alert before creating "
            "anything, tag every resource with an owner, and review the "
            "bill weekly until usage is predictable.")
    elif budget_posture == "performance":
        notes.append(
            "Performance posture: measure where time actually goes before "
            "buying bigger instances; the bottleneck is often a query or "
            "a downstream call, not CPU.")
    notes.append(
        "Use each provider's official pricing calculator with your real "
        "region and usage shape; this lab intentionally quotes no prices.")
    return notes


def risk_notes(categories, *, multi_provider: bool, availability: str,
               data_sensitivity: str, workload: str) -> list[str]:
    notes = [CATEGORY_RISK_NOTES[c] for c in categories
             if c in CATEGORY_RISK_NOTES]
    if multi_provider:
        notes.append(
            "Each extra cloud is another IAM model, audit log and patch "
            "cadence to operate correctly; inconsistency between them is "
            "where incidents hide.")
    if availability == "single-zone":
        notes.append(
            "Single-zone placement means one zone failure takes the "
            "workload down; acceptable only if downtime is genuinely OK.")
    if data_sensitivity == "confidential":
        notes.append(
            "Confidential data: encrypt in transit and at rest with "
            "managed keys, keep data services off public endpoints, "
            "enable audit logging, and check data-residency rules for "
            "the chosen regions.")
    if workload == "batch":
        notes.append(
            "Batch jobs should be idempotent and checkpointed so a "
            "retried run does not double-write results.")
    if workload == "event-driven":
        notes.append(
            "Event-driven flows need dead-letter handling and duplicate-"
            "event tolerance; assume at-least-once delivery.")
    return notes
