# Multi-Cloud Architecture Lab

A local lab for comparing AWS, Microsoft Azure and Google Cloud side
by side: a service catalog mapping the three clouds across eight
categories, an architecture planner that turns workload requirements
into a per-cloud plan with cost/risk notes, and Terraform + Kubernetes
concept templates for each cloud.

Everything runs locally with the Python standard library. There are
no cloud accounts, no credentials, no deployments and no prices in
this project — cost guidance is qualitative (drivers, not numbers),
because real pricing depends on region, usage and date.

## Problem

Cloud service names hide the shape of an architecture. "We use EKS,
RDS and S3" and "we use AKS, Azure Database for PostgreSQL and Blob
Storage" are the same architecture wearing different badges, but the
lock-in points (IAM, monitoring queries, secret rotation) and the
cost traps (egress, idle capacity, log volume) sit in different
places. This lab makes that mapping explicit and plans the same
workload on all three clouds so the differences are comparable.

## Service map

One primary equivalent per provider and category — a starting point,
not an exhaustive product list.

| Category | AWS | Microsoft Azure | Google Cloud |
| --- | --- | --- | --- |
| Compute (VMs) | Amazon EC2 | Azure Virtual Machines | Compute Engine |
| Object storage | Amazon S3 | Azure Blob Storage | Cloud Storage |
| Relational database | Amazon RDS for PostgreSQL | Azure Database for PostgreSQL | Cloud SQL for PostgreSQL |
| Managed Kubernetes | Amazon EKS | Azure Kubernetes Service (AKS) | Google Kubernetes Engine (GKE) |
| Serverless functions | AWS Lambda | Azure Functions | Cloud Run functions |
| Monitoring and logs | Amazon CloudWatch | Azure Monitor | Cloud Monitoring + Cloud Logging |
| Identity and access (IAM) | AWS IAM | Microsoft Entra ID + Azure RBAC | Cloud IAM |
| Secrets management | AWS Secrets Manager | Azure Key Vault | Secret Manager |

Each catalog entry also carries notes, a "watch out" cost/risk trap,
and a low/medium/high lock-in rating with its reason.

## Quickstart

Requires Python 3.10+. No dependencies to install.

```bash
make test        # 38 tests
make demo        # same web API planned on all three clouds
make validate    # catalog completeness + template checks
make catalog     # the 24-service map as a table
make plan        # plan from examples/web-api.json

PYTHONPATH=src python3 -m multicloud catalog --provider aws
PYTHONPATH=src python3 -m multicloud compare --category secrets
PYTHONPATH=src python3 -m multicloud catalog --search postgres --format json
PYTHONPATH=src python3 -m multicloud plan --input examples/event-worker.json
PYTHONPATH=src python3 -m multicloud plan --providers azure,gcp --format json
```

## The planner

Input is a small JSON requirements file (see `examples/`):

```json
{
  "name": "orders-web-api",
  "providers": ["aws", "azure", "gcp"],
  "workload": "web-api",
  "scale": "medium",
  "availability": "multi-zone",
  "data_sensitivity": "internal",
  "budget_posture": "balanced",
  "needs_containers": true,
  "needs_serverless": true,
  "needs_database": true,
  "needs_object_storage": true
}
```

Output is a Markdown (or JSON) plan per provider: components with the
reason each was chosen, a transparent lock-in count, warnings (for
example when Kubernetes is more platform than a small cost-sensitive
workload needs, or when multi-cloud duplication is not justified),
qualitative cost and risk notes, and next steps. Identity, monitoring
and secrets are included in every plan; they are not optional extras.

## Concept templates

```
templates/
  terraform/
    aws/    VPC + private subnets, S3, RDS PostgreSQL, EKS,
            Secrets Manager, CloudWatch log group
    azure/  Resource group + VNet, Blob Storage, PostgreSQL Flexible
            Server, AKS, Key Vault, Log Analytics
    gcp/    VPC + subnet, Cloud Storage, Cloud SQL PostgreSQL, GKE,
            Secret Manager, workload service account
  kubernetes/
    base/       Deployment, Service, ConfigMap, HPA, PDB, NetworkPolicy
    overlays/   aws-eks (IRSA + ALB), azure-aks (workload identity),
                gcp-gke (Workload Identity + GCE ingress)
```

These are **concept templates for learning, labelled "do not apply
unchanged"**. They contain no credentials; database passwords are
sensitive variables with no defaults, the data tier is private, and
pods authenticate through cloud workload identity instead of stored
keys. Deliberate gaps (NAT, private endpoints, TLS, real image names)
are listed in [docs/using-templates.md](docs/using-templates.md),
which is also the safety checklist to read before adapting anything
for a real account.

## Docs

- [docs/architecture.md](docs/architecture.md) — the shape being
  modelled and the design rules the planner encodes.
- [docs/cost-and-risk.md](docs/cost-and-risk.md) — cost drivers and
  risk themes, deliberately without prices.
- [docs/using-templates.md](docs/using-templates.md) — how to adapt
  the templates safely, and what local checks do not prove.
- [docs/decisions.md](docs/decisions.md) — why one service per cell,
  why no prices, why standard library only.

## Verified locally

Measured 21 December 2026, Python 3.12, single machine:

- Tests: **38 passed** (`make test`, standard-library `unittest`):
  catalog completeness (24 = 3 providers × 8 categories), planner
  shapes (containers / serverless-only / VMs / static site), warnings,
  validation errors, CLI output in table/Markdown/JSON, template
  presence and credential-shape scans, and a check that no prices
  appear in catalog or cost notes.
- `make validate`: catalog complete; concept templates present,
  labelled and credential-free.
- All 17 Kubernetes YAML files parsed clean with PyYAML (available in
  the environment; not a project dependency).
- Demo and all three example plans run end to end locally.

Not verified, and not claimed: nothing was deployed, and no cloud
account was used. No Terraform, `kubectl` or `kustomize` binary was
available in the environment, so `terraform validate/plan` and
`kubectl apply --dry-run` were not run; the templates are checked
statically only. CI (`.github/workflows/ci.yml`) runs the tests,
validation and CLI smoke checks on Python 3.10 and 3.12.

## Trade-offs

- One primary service per category keeps comparisons honest but hides
  real alternatives (other database engines, container services,
  queues, CDNs). The catalog is a map, not a directory.
- Qualitative cost notes cannot replace a pricing calculator; they
  exist to tell you which inputs matter before you open one.
- The planner is a transparent rule set, not an oracle. Every
  component states why it was chosen so a human can overrule it.
- Standard library only means no YAML/HCL parsing in the shipped
  checks; template validation is structural, not semantic.

## Layout

```
src/multicloud/   catalog.py  planner.py  cost_risk.py
                  render.py   cli.py      templates.py
tests/            catalog, planner, CLI + template tests
examples/         web-api, event-worker, small-vm-app requirements
templates/        terraform/{aws,azure,gcp}
                  kubernetes/base + overlays/{aws-eks,azure-aks,gcp-gke}
docs/             architecture, cost-and-risk, using-templates, decisions
scripts/          demo.py, validate_templates.py
```

## Free-tier planning

Qualitative free-tier notes per category and a report that flags
designs that cannot stay free — see
[docs/FREE_TIER.md](docs/FREE_TIER.md). No prices, as everywhere in
this project.
