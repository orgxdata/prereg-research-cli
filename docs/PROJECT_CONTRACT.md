# Project contract v1

`<project>/.research-lab/project.json` declares:

- `schema`: `research-lab.project/v1`
- `id`: lowercase safe slug, used in research reports
- `repository`: exact `owner/name` GitHub repo receiving the research *after explicit staging and review*
- `method`: `GENERAL_FOUR_QUESTIONS` or `OIS_FOUR_QUESTIONS`
- `governing_standard`: `"OIS v5.0"` only for the governed method, otherwise `null`
- `classification`: `EXPERIMENTAL`
- `publication`: `HUMAN_APPROVAL_REQUIRED`

Records live in `<project>/research/<experiment>/preregistration.json`, immutable-by-default observation JSON files, and optional AI draft JSONs. `research-lab init` refuses to overwrite an existing project manifest; `register` refuses to overwrite a prior experiment; observations are written with unique UUIDs. Changes to historical records by a file administrator are not detectable unless witnessed by independent storage or commit history.

Do not use one `project.json` to point to arbitrarily user-supplied repos within a privileged CI workflow. Connect GitHub to the **named target repository** and use least-privilege authentication to stage a branch/PR. This lab is intentionally project-neutral and does not force specific sectors, AI vendors, or product directions.
