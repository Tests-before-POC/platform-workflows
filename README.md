# platform-workflows

The delivery standard of the platform team. Applications refer to it by major version.

| Version 2, for new applications | Purpose |
|---|---|
| `service-ci.yml` | Tests, CodeQL, dependency review, build once, image scan, signature, publishing |
| `service-promote.yml` | Verifies the signatures, moves the same images to the next stage, opens the pull request with the new version |
| `config-check.yml` | Rules for configuration repositories |
| `library-list.yml` | Full list of Java libraries for Dependabot |
| `chart/` | Standard Helm chart |

Version 1 (`java-maven.yml`, `promote.yml`) serves one Java service per repository and stays until its last user moves.

A team describes its application in `services.json`:

    { "images": "ideas-container", "config": "demo-ideas-config",
      "services": [{ "name": "ui", "path": "ui", "type": "node" }] }

All third-party actions are pinned by commit SHA.
