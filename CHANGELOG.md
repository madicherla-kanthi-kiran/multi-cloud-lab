# Changelog

## 0.1.0 — 2026-12-21

- Service catalog: 24 entries (AWS/Azure/GCP × compute, storage,
  database, Kubernetes, serverless, monitoring, IAM, secrets), each
  with notes, a watch-out and a lock-in rating.
- Architecture planner: requirements JSON to per-provider Markdown/JSON
  plan with warnings and qualitative cost/risk notes (no prices).
- CLI: `catalog`, `compare`, `plan`, `demo`, `validate`.
- Terraform concept templates for AWS, Azure and GCP; Kubernetes base
  plus EKS/AKS/GKE overlays. Concept only, no credentials, nothing
  deployed.
- 32 standard-library tests; CI prepared for Python 3.10/3.12.
