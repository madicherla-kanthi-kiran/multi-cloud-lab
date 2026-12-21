"""Command line interface. Standard library only, no network, no accounts."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import render
from .catalog import (CATALOG, CATEGORIES, PROVIDERS, search,
                      services_for_category, services_for_provider,
                      validate_catalog)
from .planner import Requirements, build_plan
from .templates import validate_templates

DEMO_REQUIREMENTS = {
    "name": "demo-web-api",
    "providers": ["aws", "azure", "gcp"],
    "workload": "web-api",
    "scale": "medium",
    "availability": "multi-zone",
    "data_sensitivity": "internal",
    "budget_posture": "balanced",
    "needs_containers": True,
    "needs_serverless": True,
    "needs_database": True,
    "needs_object_storage": True,
}


def _emit(text: str) -> None:
    sys.stdout.write(text if text.endswith("\n") else text + "\n")


def _cmd_catalog(args) -> int:
    if args.search:
        services = search(args.search)
    elif args.provider:
        services = services_for_provider(args.provider)
    elif args.category:
        services = services_for_category(args.category)
    else:
        services = CATALOG
    if args.format == "json":
        _emit(json.dumps([s.to_dict() for s in services], indent=2))
    elif args.format == "markdown":
        _emit(render.catalog_markdown(services))
    else:
        _emit(render.catalog_table(services))
    return 0


def _cmd_compare(args) -> int:
    services = services_for_category(args.category)
    if args.format == "json":
        _emit(json.dumps([s.to_dict() for s in services], indent=2))
    else:
        _emit(render.compare_markdown(args.category, services))
    return 0


def _plan_from(args) -> object:
    if args.input:
        data = json.loads(Path(args.input).read_text(encoding="utf-8"))
    else:
        data = dict(DEMO_REQUIREMENTS)
        if args.providers:
            data["providers"] = [p.strip() for p in args.providers.split(",")]
        if args.name:
            data["name"] = args.name
    return build_plan(Requirements.from_dict(data))


def _cmd_plan(args) -> int:
    plan = _plan_from(args)
    if args.format == "json":
        _emit(json.dumps(plan.to_dict(), indent=2))
    else:
        _emit(render.plan_markdown(plan))
    return 0


def _cmd_demo(args) -> int:
    plan = build_plan(Requirements.from_dict(dict(DEMO_REQUIREMENTS)))
    _emit("Multi-cloud lab demo — same web API planned on all three clouds.\n"
          "Local only: no account, no credentials, no prices.\n")
    _emit(render.plan_markdown(plan))
    return 0


def _cmd_validate(args) -> int:
    problems = [f"catalog: {p}" for p in validate_catalog()]
    problems += [f"templates: {p}" for p in validate_templates()]
    if problems:
        for problem in problems:
            print(problem, file=sys.stderr)
        return 1
    _emit(f"OK: catalog complete ({len(CATALOG)} services = "
          f"{len(PROVIDERS)} providers x {len(CATEGORIES)} categories); "
          "concept templates present, labelled and credential-free.")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="multicloud",
        description="Map AWS/Azure/GCP services and plan architectures "
                    "locally. No cloud accounts or credentials needed.")
    sub = parser.add_subparsers(dest="command", required=True)

    catalog = sub.add_parser("catalog", help="list catalog services")
    catalog.add_argument("--provider", choices=PROVIDERS)
    catalog.add_argument("--category", choices=CATEGORIES)
    catalog.add_argument("--search", metavar="TEXT")
    catalog.add_argument("--format", choices=("table", "markdown", "json"),
                         default="table")
    catalog.set_defaults(func=_cmd_catalog)

    compare = sub.add_parser("compare",
                             help="compare one category across clouds")
    compare.add_argument("--category", choices=CATEGORIES, required=True)
    compare.add_argument("--format", choices=("markdown", "json"),
                         default="markdown")
    compare.set_defaults(func=_cmd_compare)

    plan = sub.add_parser("plan", help="plan an architecture from JSON")
    plan.add_argument("--input", metavar="FILE",
                      help="requirements JSON (see examples/)")
    plan.add_argument("--providers", metavar="aws,azure,gcp",
                      help="override providers when no --input is given")
    plan.add_argument("--name", help="override plan name (no --input)")
    plan.add_argument("--format", choices=("markdown", "json"),
                      default="markdown")
    plan.set_defaults(func=_cmd_plan)

    demo = sub.add_parser("demo", help="print a sample three-cloud plan")
    demo.set_defaults(func=_cmd_demo)

    validate = sub.add_parser(
        "validate", help="check catalog completeness and templates")
    validate.set_defaults(func=_cmd_validate)
    return parser


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return args.func(args)
    except (ValueError, KeyError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    except (OSError, json.JSONDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
