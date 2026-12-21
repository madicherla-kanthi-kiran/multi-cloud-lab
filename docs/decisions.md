# Decisions

Short records of the choices that shape this lab, so they can be
argued with later.

## 1. One primary service per provider/category

Each cloud offers several options per category. The catalog picks one
common starting point (for example RDS/Az PostgreSQL/Cloud SQL) so
comparisons stay like-for-like. It is a map, not a product directory.

## 2. No prices anywhere

Pricing varies by region, commitment and date. The planner outputs
cost drivers and points at official pricing calculators instead of
quoting numbers that would go stale or be invented.

## 3. Standard library only

The catalog, planner, renderer, CLI and tests use only Python's
standard library, so the lab runs anywhere Python 3.10+ does, with no
install step and no network. Tests use `unittest` for the same reason.

## 4. Templates are concepts, labelled and incomplete on purpose

Terraform and Kubernetes files show realistic shapes (private data
tier, workload identity, probes, resource limits) but carry
"CONCEPT TEMPLATE — do not apply unchanged" headers and deliberate
gaps. Nothing has been deployed; no credentials exist in this repo.

## 5. Lock-in is rated per service, counted transparently

Each catalog entry carries a low/medium/high lock-in rating with a
reason based on interface portability (standard Kubernetes API vs a
proprietary policy language). Plans report the count mix; there is no
hidden composite score.

## 6. The planner warns against multi-cloud by default

Duplicated IAM, monitoring and data layers are real costs. The
planner still plans for any providers requested, but says plainly
when one primary cloud with portable interfaces is the better default.
