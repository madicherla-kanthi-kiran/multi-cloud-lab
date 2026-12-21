# Using the concept templates safely

The files under `templates/` are **concept templates for learning**.
They are not deployed anywhere, contain no credentials, and must not
be applied unchanged. This lab has no cloud accounts; nothing here
has been run against AWS, Azure or GCP.

## Before adapting any template for a real account

1. **Budget first.** Create a budget alert and confirm who pays. Set
   resource tags/labels (owner, environment) from the first resource.
2. **Identity.** Use your own account/subscription/project with MFA.
   Never paste access keys into code, tfvars committed to git, or
   chat. Database passwords in these templates are sensitive variables
   with no defaults: supply them through environment variables or a
   vault at run time.
3. **State.** Configure a remote Terraform backend with locking and
   encryption before real use; local state files contain sensitive
   values and must never be committed (see `.gitignore`).
4. **Review the plan.** Read every resource Terraform proposes to
   create, especially anything public, and price the shape in the
   provider's official calculator.
5. **Names and regions.** Bucket/storage names are globally unique;
   region defaults in the templates are examples near India — choose
   based on your users and any data-residency requirements.
6. **Finish the exercises.** The templates deliberately leave gaps
   noted in comments: NAT/endpoints and node groups (AWS), private
   endpoints and DB network rules (Azure), private service access for
   Cloud SQL (GCP), TLS on ingress and real image names (Kubernetes).
   A template with gaps you understand is safer than a complete one
   you do not.
7. **Destroy plan.** Know how you will tear everything down and what
   deletion protection (for example on Cloud SQL/GKE) you must lift
   first. Check the bill after teardown; orphaned disks, IPs and load
   balancers keep charging.

## What the local checks do and do not prove

`python -m multicloud validate` (via the CLI) checks that the catalog
is complete, the template files exist, are labelled as concept-only,
have balanced braces, keep the Kubernetes security settings, and
contain no credential-shaped strings. It does **not** run
`terraform validate`, `kubectl` or `kustomize`, and it does not prove
the templates would apply cleanly in a real account. Run those tools
yourself, in your own account, before any real deployment.
