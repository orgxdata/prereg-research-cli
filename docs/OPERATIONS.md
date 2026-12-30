# Operating modes

## Mode A — Assistant with connected GitHub

Ask an assistant with GitHub access: "Use Research Lab's four-question protocol for [topic] against **<owner>/<target-repo>**. Inspect the current code at a pinned commit. Preregister falsifiable hypotheses, identify prior art, run reproducible tests, capture source-linked observations and counterexamples, then save the report and test evidence to a research branch and create a PR for review. Do not merge, publish, or modify governing specifications." In a conversation, an assistant can use authorized GitHub connector write actions if available. Do not claim the CLI automatically runs the chat or that the model has executed tests without actual test outputs.

## Mode B — Offline reusable lab (implemented)

`init`, `register`, `observe`, `assess`, `report`, `verify`, and `prompt` manage JSON research records inside each specific project. `stage` copies a bounded packet into an exact configured separate GitHub checkout. A researcher commits and opens a PR after human review. The library does not modify governing specifications or merge code.

## Mode C — Opt-in OpenAI API draft (implemented, requires caller key)

`ai-draft --model <approved-model> --execute` makes one external Responses API request with **only the preregistration and methodological instructions**. It does not have web tools, repository context, or external evidence-verification abilities. The caller must supply `OPENAI_API_KEY` securely. No default model, secret value, billing setup, or API calls are provisioned. Review service usage and fees independently.

## Mode D — Direct automatic cross-repository PR generation (not active)

Would require separate scoped credentials for each target, an approval gate, model sandbox, untrusted-data containment, branch-only writes, and security review. **Do not configure a generic write-all GitHub token.** `GITHUB_TOKEN` in this repository's CI intentionally has `contents: read`, cannot write to other repositories, and uses no user secrets. No `pull_request_target` or untrusted shell interpolation is used. No write-back automation is implied by a successful CI test.

## Versioned exports

Use `research-lab verify` to list current local file SHA-256 hashes and the content inspected. These hashes do not prevent administrator rewrites, do not provide third-party timestamps, and should not be confused with cryptographic signatures or independent third-party attestation. Exact Git commit history supplies a useful change trail within its trust boundary.
