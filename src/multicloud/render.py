"""Render catalog entries and plans as Markdown or plain text tables."""

from __future__ import annotations

from .catalog import CATEGORY_LABELS, PROVIDER_LABELS
from .planner import Plan


def catalog_table(services) -> str:
    rows = [f"{'Provider':<16} {'Category':<28} Service",
            f"{'-' * 16} {'-' * 28} {'-' * 40}"]
    for s in services:
        rows.append(f"{PROVIDER_LABELS[s.provider]:<16} "
                    f"{CATEGORY_LABELS[s.category]:<28} {s.name}")
    return "\n".join(rows)


def catalog_markdown(services) -> str:
    lines = ["| Provider | Category | Service | Lock-in | Watch out |",
             "| --- | --- | --- | --- | --- |"]
    for s in services:
        lines.append(
            f"| {PROVIDER_LABELS[s.provider]} | {CATEGORY_LABELS[s.category]} "
            f"| {s.name} | {s.lock_in} | {s.watch_out} |")
    return "\n".join(lines)


def compare_markdown(category: str, services) -> str:
    lines = [f"## {CATEGORY_LABELS[category]} across clouds", ""]
    for s in services:
        lines += [
            f"### {PROVIDER_LABELS[s.provider]} — {s.name}",
            "",
            f"- Purpose: {s.purpose}",
            f"- Notes: {s.notes}",
            f"- Watch out: {s.watch_out}",
            f"- Lock-in: {s.lock_in} ({s.lock_in_reason})",
            "",
        ]
    return "\n".join(lines).rstrip() + "\n"


def plan_markdown(plan: Plan) -> str:
    req = plan.requirements
    lines = [
        f"# Architecture plan: {req.name}",
        "",
        f"- Workload: {req.workload} | Scale: {req.scale} | "
        f"Availability: {req.availability}",
        f"- Data sensitivity: {req.data_sensitivity} | "
        f"Budget posture: {req.budget_posture}",
        f"- Providers: {', '.join(PROVIDER_LABELS[p] for p in req.normalised_providers)}",
        "",
    ]
    for provider_plan in plan.provider_plans:
        lines += [f"## {PROVIDER_LABELS[provider_plan.provider]}", "",
                  "| Category | Service | Role | Lock-in |",
                  "| --- | --- | --- | --- |"]
        for c in provider_plan.components:
            lines.append(f"| {CATEGORY_LABELS[c.category]} | {c.service} "
                         f"| {c.role} | {c.lock_in} |")
        counts = provider_plan.lock_in_counts()
        lines += ["",
                  f"Lock-in mix: {counts['low']} low, {counts['medium']} "
                  f"medium, {counts['high']} high "
                  "(counted from the catalog's per-service ratings).",
                  "", "Why each piece is here:", ""]
        for c in provider_plan.components:
            lines.append(f"- **{c.service}** — {c.why} "
                         f"Lock-in {c.lock_in}: {c.lock_in_reason}")
        lines.append("")
    if plan.warnings:
        lines += ["## Warnings", ""]
        lines += [f"- {w}" for w in plan.warnings]
        lines.append("")
    lines += ["## Cost notes (qualitative, no prices)", ""]
    lines += [f"- {n}" for n in plan.cost_notes]
    lines += ["", "## Risk notes", ""]
    lines += [f"- {n}" for n in plan.risk_notes]
    lines += ["", "## Next steps", ""]
    lines += [f"{i}. {s}" for i, s in enumerate(plan.next_steps, 1)]
    lines.append("")
    return "\n".join(lines)
