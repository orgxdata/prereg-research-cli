# Contributing to Research Lab

You can start with a question, a correction, or an experiment. If you’re building something for your own use, feel free to keep developing it in your fork.

## Where to start

Read the [four-question protocol](docs/METHODOLOGY.md) and try writing a small example. An improved falsifier, a clearer explanation of an inconclusive result, or a report that makes failed trials easier to find can be a useful contribution.

For small fixes, feel free to send a pull request directly. For a larger change, [open an issue](https://github.com/orgxdata/prereg-research-cli/issues) if you’d like feedback before you invest time in it.

## Send a change

1. [Fork the repository](https://github.com/orgxdata/prereg-research-cli/fork) and create a branch for your change.
2. Keep the change focused. If it changes behavior, add a small example or test that shows what should happen.
3. Check the result locally. For documentation edits, preview the Markdown and check the links or commands you changed.
4. [Open a pull request](https://github.com/orgxdata/prereg-research-cli/compare) from your branch to `orgxdata/prereg-research-cli` on `main`. Describe what changed, why it helps, and what you checked. Mention anything you couldn’t run.

## Local checks

Start at the repository root in Bash. Use the Python version listed in the [README](README.md).

```bash
python -m pip install -e .
python -m unittest discover -s tests -v
research-lab report --project examples/sample-project --experiment sample-boundaries
```

Git is needed for the staging tests. The sample and test suite run without a live model call. For report changes, include a short before-and-after excerpt.

## Report a problem

For ordinary bugs, include the smallest example that reproduces the problem, what you expected, and what happened. Include the operating system and Python version when relevant.

Use synthetic observations only. Keep personal information, confidential research, model credentials, and unrelated drafts out of examples. Explain how a report change distinguishes a prediction, a recorded observation, and a conclusion.

Keep sensitive security reports out of public issues and pull requests. Use GitHub’s private vulnerability reporting option if the repository has it enabled.

[Back to the README](README.md) · [MIT License](LICENSE)
