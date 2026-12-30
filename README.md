# ![Research Lab — Experiment preregistration CLI by ORGXDATA](docs/assets/research-lab.svg)

**Define what would prove you wrong before you run the test.** Research Lab lets you preregister a hypothesis, log synthetic observations, and compare the results with your original prediction in a Markdown report.

**Python 3.10+** · Zero runtime dependencies · Alpha · [MIT](LICENSE)

[Quick start](#quick-start) · [Four questions](#four-questions) · [New experiment](#new-experiment) · [Commands](#commands) · [Documentation](#documentation) · [Contributing](#contributing)

## Quick start

Activate a virtual environment and run these commands from the repository root. Once installed, the [sample experiment](examples/sample-project/research/sample-boundaries) runs offline without an API key.

```bash
python -m pip install -e .
research-lab assess --project examples/sample-project --experiment sample-boundaries
```

In the sample, **input A** fails a check because a marker is missing. **Input B** includes the marker and passes. Research Lab reads both recorded outcomes. Here are four fields from its assessment.

```json
{
  "independent_review": "NOT_PERFORMED",
  "observation_count": 2,
  "publishable_claim": false,
  "status": "UNVERIFIED_RESEARCH_EVIDENCE"
}
```

Why is `publishable_claim` still `false`? Both observations are synthetic, and no one has independently verified them. Print the full report to see the evidence behind each conclusion.

```bash
research-lab report --project examples/sample-project --experiment sample-boundaries
```

## Four questions

Choose one or more questions when you register an experiment. Each one changes how Research Lab interprets the same observations.

| Question | What to ask | What the sample tells us |
| --- | --- | --- |
| **Possibility** | What worked under these conditions? | B passed the marker check. |
| **Impossibility** | Where did the approach fail, and why might that limit apply? | A failed without the marker. Other approaches remain untested. |
| **Emergence** | What changed between the failed baseline and the passing implementation? | The marker was added. The comparison alone cannot establish causation. |
| **Preservation** | Whose context, meaning, or authority must survive the change? | Keeping a source reference cannot establish that a person’s meaning survived. |

Read the [four-question protocol](docs/METHODOLOGY.md) for the registration rules and review checklist.

## New experiment

Suppose an export drops source IDs. Before testing a fix, specify exactly how many IDs must survive and what would count as failure.

<details>
<summary><strong>1. Create the project and register the test</strong></summary>

Use Bash and a fresh directory. Replace `your-org/your-repo` with the intended GitHub destination. The command records the name locally without contacting GitHub.

```bash
research-lab init --project ./demo --id demo \
  --repo your-org/your-repo --method GENERAL_FOUR_QUESTIONS

research-lab register --project ./demo --experiment source-ids \
  --title "Keep source IDs during export" \
  --question POSSIBILITY \
  --hypothesis "The new exporter preserves all three source IDs." \
  --falsifier "Any source ID is missing or changed." \
  --baseline "The old exporter preserves two of three IDs." \
  --metrics "Count exact ID matches across three synthetic rows." \
  --human-impact "Reviewers need to trace each row to its source."
```

The CLI refuses to overwrite a project manifest or preregistration. For a revised hypothesis, use a new experiment ID.

If you omit `--method`, the CLI defaults to `OIS_FOUR_QUESTIONS`. Supply an ID such as `--ois-id OIS5-03-003` at registration. The CLI checks the format only. The general method above needs no external standard.

</details>

<details>
<summary><strong>2. Record a result and read the report</strong></summary>

Run your own check outside the CLI. This fictional result shows how to record a failed attempt so a reviewer can see which row lost its ID.

```bash
research-lab observe --project ./demo --experiment source-ids \
  --phase IMPLEMENTATION --result FAIL \
  --basis DESIGN-HYPOTHESIS --ref urn:synthetic:export-01 \
  --notes "Two of three IDs matched. Row 3 lost its source ID."

research-lab report --project ./demo --experiment source-ids
```

Each observation gets a separate JSON file under `demo/research/source-ids/observations/`. The report includes the failed attempt. The possibility assessment stays `UNRESOLVED`.

</details>

## Commands

Use `research-lab <command> --help` for flags and allowed values.

| Command | What it does |
| --- | --- |
| `init` | Set the project ID, research method, and destination repository. |
| `register` | Record the hypothesis, falsifier, baseline, metrics, and human impact. |
| `observe` | Append one synthetic `PASS`, `FAIL`, or `INCONCLUSIVE` observation. |
| `assess` | Print a JSON assessment for the questions you selected. |
| `report` | Print a Markdown report, including failed and inconclusive observations. |
| `verify` | Compute local SHA-256 hashes of the preregistration and observations. |
| `prompt` | Print a planning prompt locally for review. |
| `ai-draft` | Send the prompt to OpenAI with explicit authorization and save an unverified draft. |
| `stage` | Copy the research files into a separate local Git checkout for review. |

## Review boundaries

**Synthetic data only.** Keep personal, regulated, and confidential information out of the records. The CLI labels observations as unverified. Local files can be edited outside the CLI, and their hashes cannot authenticate the original results.

<details>
<summary><strong>What leaves my machine?</strong></summary>

Only `ai-draft` makes an external API request. Review the output of `prompt` first. It includes project identifiers, the destination repository name, the method, and the preregistration.

A request requires `--execute`, `--model`, and an `OPENAI_API_KEY` environment variable. API charges may apply. Research Lab stores the response separately under `drafts/` and excludes it from staging unless you pass `--include-ai-drafts`.

</details>

<details>
<summary><strong>Does <code>stage</code> run <code>git add</code> or publish anything?</strong></summary>

No. It checks the configured `origin`, requires a clean checkout on a named branch other than `main` or `master`, and refuses to overwrite an existing experiment directory.

It copies the preregistration and any observations into `research/<experiment>/` and writes `findings.md` and `integrity.json`. Review the files before you add, commit, push, or open a pull request.

</details>

## Documentation

[Methodology](docs/METHODOLOGY.md) · [Project format](docs/PROJECT_CONTRACT.md) · [GitHub workflow](docs/OPERATIONS.md) · [Security](docs/SECURITY.md) · [Research request template](docs/CHATGPT_RESEARCH_REQUEST.md)

Run the [test suite](tests/test_core.py) locally with Git installed. [CI](.github/workflows/ci.yml) covers Python 3.10 and 3.12 on Linux and Windows.

```bash
python -m unittest discover -s tests -v
```

## Contributing

**Fork it and make it your own.** Try the protocol in your own field, build a new report format, or explore a question the sample leaves open. You’re welcome to take the project in a different direction, whether or not you send changes back.

**Looking for a first contribution?** Write a synthetic experiment with an inconclusive outcome and show how you would explain that result to a reviewer.

If you’d like to share your work, [open an issue](https://github.com/orgxdata/prereg-research-cli/issues) or send a pull request. Documentation fixes, questions, and examples are welcome too.

[Fork this repository](https://github.com/orgxdata/prereg-research-cli/fork) · [Contribution guide](CONTRIBUTING.md) · [Pull requests](https://github.com/orgxdata/prereg-research-cli/pulls)

[MIT License](LICENSE) © 2026 Nickolas Susco II
