# Free-tier planning

All three major clouds offer some form of free tier, but details
change often and differ by account age and region. Following this
project's rule, `multicloud.free_tier` stays qualitative: no prices,
no quotas, no promises.

- **`note_for` / `notes_for_provider` / `all_notes`** — per catalog
  category, whether a free starting point usually exists and what to
  verify on the provider's official free-tier page. Managed
  Kubernetes is the usual paid category; IAM itself is generally not
  billed.
- **`free_tier_report(requirements)`** — flags design choices that
  usually cannot stay free (managed Kubernetes control planes,
  multi-region availability, large scale, running on several clouds
  at once) alongside the category notes.
- **`report_markdown(report)`** — the same report as Markdown.

```python
from multicloud import Requirements, free_tier_report, report_markdown

req = Requirements(name="learner", providers=("aws",),
                   scale="small", availability="single-zone",
                   needs_containers=False)
print(report_markdown(free_tier_report(req)))
```

Nothing here contacts a cloud provider or needs credentials. Verify
current free-tier terms with each provider before relying on them.
