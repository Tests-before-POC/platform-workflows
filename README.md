# platform-workflows

Reusable GitHub Actions workflows, referenced by major version (`@v1`).

| File | Purpose |
|---|---|
| `java-maven.yml` | Check, build once, SBOM, scan, attest, publish to `-dev` |
| `promote.yml` | Verify provenance, copy the same digest to the next stage, open the GitOps PR |
| `actions/registry-login` | Cloudsmith through OIDC, or GHCR when no Cloudsmith organisation is configured |

All third-party actions are pinned by commit SHA.
