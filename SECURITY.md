# Security

This is a local learning lab. It contains no credentials, connects to
no cloud account, and deploys nothing.

- Never commit cloud keys, tokens, tfvars with secrets, Terraform
  state, or Kubernetes Secret manifests. `.gitignore` blocks the
  common shapes, but it is a backstop, not a guarantee.
- The template validator scans for credential-shaped strings; treat a
  hit as a real leak: rotate the credential first, then clean history.
- Before adapting any concept template for a real account, read
  `docs/using-templates.md` (budget alerts, MFA, remote state,
  least-privilege IAM, private data tier).

Found a security issue in this repository? Open an issue describing
the problem without including any real credential.
