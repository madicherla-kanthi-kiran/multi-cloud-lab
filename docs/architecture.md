# Architecture notes

The lab models one workload shape on three clouds so the differences
are visible in the same places every time: identity, ingress, data
services and observability. The application tier is deliberately the
portable part (containers or functions); the managed services around
it are where clouds differ.

```
                         users
                           |
                    ingress / load balancer        <- cloud-specific
                           |
              +------------+-------------+
              |                          |
     Kubernetes pods (EKS/AKS/GKE)   serverless functions
     or plain VMs                    (event handlers, glue)
              |                          |
       +------+-------+-----------+
       |              |           |
  PostgreSQL     object      secrets manager
  (managed)      storage     (fetched at runtime
                              via workload identity)

  Cross-cutting, always present:
  IAM / Entra ID + RBAC / Cloud IAM  - who may do what
  Monitoring + logs + alarms         - how you know it works
```

## Design rules the planner encodes

1. **Identity, monitoring and secrets are not optional extras.** Every
   plan includes them, because an architecture without them cannot be
   operated safely.
2. **Portable core, managed edges.** Kubernetes, PostgreSQL and object
   storage keep the workload movable; IAM policy language, monitoring
   queries and secret-rotation hooks are the lock-in points, and the
   catalog rates them as such.
3. **No stored cloud keys in workloads.** Pods authenticate through
   IRSA (AWS), workload identity (Azure) or Workload Identity (GCP);
   the Kubernetes overlays show the three bindings side by side.
4. **Data services stay private.** The Terraform concepts put the
   database on private networking, block public object access, and
   encrypt storage; opening anything up is an explicit later decision.
5. **Multi-cloud is a cost, not a badge.** Running on two or three
   clouds duplicates IAM, monitoring, data replication and on-call
   knowledge. The planner warns about this instead of celebrating it;
   one primary cloud with portable interfaces is the default advice.

## What is intentionally not modelled

CDNs, queues/streaming, caches, data warehouses, ML services and
service meshes are real parts of production architectures, but adding
them here would dilute the eight categories this lab compares. The
catalog structure (one primary equivalent per provider/category) is
the extension point if a category is added later.
