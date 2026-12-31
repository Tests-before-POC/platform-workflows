# platform-workflows

The delivery standard of the platform team. Applications refer to it by major version.

| Version 3, for new applications | Purpose |
|---|---|
| `service-ci.yml` | Tests, CodeQL, dependency review, build once, image scan, signature, publishing |
| `service-promote.yml` | Verifies the signatures, moves the same images to the next stage, opens the pull request with the new version |
| `config-check.yml` | Rules for configuration repositories |
| `library-list.yml` | Full list of Java libraries for Dependabot |
| `chart/` | Standard Helm chart |

Version 1 (`java-maven.yml`, `promote.yml`) serves one Java service per repository and stays until its last user moves. Version 2 expects a configuration repository per application, version 3 one per team.

A team describes its application in `services.json`:

    { "images": "notes-container", "config": "team-c-config", "folder": "notes",
      "services": [{ "name": "web", "path": "web", "type": "node" }] }

All third-party actions are pinned by commit SHA.
