# Ask an AI assistant to run Research Lab against a named project

Copy and adapt the request below; the project and target repository must be explicit:

> Run the Research Lab four-question protocol against **<owner>/<target-repo>**, studying [RESEARCH OBJECTIVE]. First inspect the project at a pinned commit, its applicable governance or specification docs (if any), and the Research Lab methodology. Preregister testable hypotheses with baseline, falsifiers, and human-impact considerations. Explore possibility, impossibility with stated assumptions, conditional emergence, and preservation. Where tools permit, run genuinely reproducible tests. Collect exact evidence references, investigate existing approaches and counterexamples, and separate the assistant's hypotheses from verified results. Save the experiment documents and any test code **only to a new research branch in <owner>/<target-repo>**. Open a pull request; do not merge or change repository visibility. Do not claim novelty, proof of impossibility, standard certification, or real human fidelity from synthetic tests.

If the target project is **not** governed by an external standard (such as OIS v5.0), use `GENERAL_FOUR_QUESTIONS` and do not insert fictitious requirement IDs. Every research project has its own repository and evidence namespace. The shared methodology lives in `research-lab`; it should not become the repository of every project's raw artifacts.

## Honest completion standards

- A methodology prompt is not a completed research run.
- A Python test pass is not external empirical validation.
- A model API response is an unverified draft, not a verified observation.
- A GitHub branch/PR counts as published only after the GitHub connection confirms that exact destination and revision.
- No API key or general cross-repository writer is provisioned by these files.
