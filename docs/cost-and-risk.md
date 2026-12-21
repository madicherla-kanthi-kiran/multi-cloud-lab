# Cost and risk notes (qualitative)

This project quotes **no prices**. Cloud pricing depends on region,
commitment discounts, usage shape and the date you look; invented or
stale numbers would mislead. Instead, the planner names the cost
*drivers* for the shape you chose, and the final step is always the
provider's official pricing calculator with your real inputs.

## Cost drivers that surprise people

- **Data transfer out (egress)** and cross-region/cross-cloud traffic,
  often larger than the storage or compute that produced the data.
- **Idle capacity**: running VMs, unattached disks, stopped-but-not-
  deallocated instances, minimum serverless instances.
- **The ring around Kubernetes**: worker nodes, load balancers, NAT
  gateways and persistent volumes usually outweigh the control plane.
- **Observability volume**: log ingestion and retention, custom-metric
  cardinality, verbose debug logs shipped at full fidelity.
- **Database add-ons**: standby/replica instances, storage IOPS,
  backup retention and cross-region copies are separate charges.
- **Duplication**: a second cloud duplicates fixed costs (clusters,
  databases, monitoring, support plans) before it adds any benefit.

## Habits that keep costs honest

1. Budget alert before creating anything; tag every resource with an
   owner and environment.
2. Review the bill weekly until usage is predictable; look at the top
   five line items, not the total.
3. Set log retention explicitly; default retention can be forever.
4. Right-size from measured usage, not from fear; load-test the
   starting replica counts the planner suggests.
5. Delete is a feature: lifecycle rules for old objects, snapshots and
   secret versions.

## Risk themes the planner flags

- Over-broad IAM (wildcard actions/resources, subscription- or
  project-wide owner roles) is the most common serious cloud mistake.
- Public storage buckets and publicly reachable databases turn a
  config slip into a breach; block public access by default and test
  from outside.
- Backups that were never restored are a hope. Run a restore drill
  and record how long it took.
- Long-lived keys leak (git history, images, logs). Prefer short-lived
  role credentials; if a secret leaks, rotate first, clean up second.
- Single-zone placement is a full outage when the zone fails; accept
  it only when downtime is genuinely acceptable.
- Event-driven flows should assume at-least-once delivery: idempotent
  handlers and a dead-letter path are part of the design, not polish.
