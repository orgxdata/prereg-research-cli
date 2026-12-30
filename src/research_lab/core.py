"""Dependency-free, offline and fail-closed research record primitives.

No claim of cryptographic trust in local files. People, evidence and consent are
never authenticated by this module; external review is required.
"""
from __future__ import annotations

from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import re
from typing import Any
from uuid import uuid4

QUESTIONS = ("POSSIBILITY", "IMPOSSIBILITY", "EMERGENCE", "PRESERVATION")
PHASES = ("BASELINE", "IMPLEMENTATION", "COUNTEREXAMPLE", "REPLICATION")
RESULTS = ("PASS", "FAIL", "INCONCLUSIVE")
EVIDENCE_BASES = ("OBSERVED", "HUMAN-REPORTED", "SYSTEM-ASSESSMENT", "MIGRATION-INFERRED", "DESIGN-HYPOTHESIS")
LIMITATIONS = ("FUNDAMENTAL_HYPOTHESIS", "ARCHITECTURAL", "OPERATIONAL", "GOVERNANCE", "CONDITIONAL", "NOT_APPLICABLE")
SLUG = re.compile(r"^[a-z][a-z0-9-]{1,49}$")
REPO = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
REQ = re.compile(r"^OIS5-\d{2}-\d{3}$")
MAX_TEXT = 12000


class ResearchError(ValueError):
    """Invalid input, scope, or integrity check."""


def utc() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def json_bytes(obj: Any) -> bytes:
    return (json.dumps(obj, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False) + "\n").encode("utf-8")


def digest(data: bytes) -> str:
    return sha256(data).hexdigest()


def text(value: str, label: str) -> str:
    if not isinstance(value, str) or not value.strip() or len(value) > MAX_TEXT:
        raise ResearchError(f"{label}: provide 1–{MAX_TEXT} characters")
    return value.strip()


def slug(value: str, label: str = "id") -> str:
    if not isinstance(value, str) or not SLUG.fullmatch(value):
        raise ResearchError(f"{label} must match {SLUG.pattern}")
    return value


def select(items: list[str], allowed: tuple[str, ...], label: str) -> list[str]:
    if not isinstance(items, list) or not items or len(items) != len(set(items)) or any(x not in allowed for x in items):
        raise ResearchError(f"{label} must contain distinct values from {', '.join(allowed)}")
    return sorted(items)


def write_new(path: Path, obj: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as f:
        f.write(json_bytes(obj))


def load(path: Path) -> dict:
    try:
        obj = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise ResearchError(f"Cannot read JSON: {path}") from exc
    if not isinstance(obj, dict):
        raise ResearchError("Expected a JSON object")
    return obj


def project(root: Path) -> dict:
    cfg = load(root / ".research-lab" / "project.json")
    slug(cfg.get("id"), "project id")
    if not REPO.fullmatch(cfg.get("repository", "")):
        raise ResearchError("project repository must be owner/name")
    if cfg.get("method") not in {"OIS_FOUR_QUESTIONS", "GENERAL_FOUR_QUESTIONS"}:
        raise ResearchError("unknown research method")
    return cfg


def init_project(root: Path, project_id: str, repository: str, *, method: str = "OIS_FOUR_QUESTIONS") -> Path:
    slug(project_id, "project id")
    if not isinstance(repository, str) or not REPO.fullmatch(repository) or ".." in repository:
        raise ResearchError("repository must be an exact GitHub owner/name")
    if method not in {"OIS_FOUR_QUESTIONS", "GENERAL_FOUR_QUESTIONS"}:
        raise ResearchError("unsupported method")
    target = root / ".research-lab" / "project.json"
    cfg = {"schema": "research-lab.project/v1", "id": project_id, "repository": repository,
           "method": method, "governing_standard": "OIS v5.0" if method == "OIS_FOUR_QUESTIONS" else None,
           "created_at": utc(), "classification": "EXPERIMENTAL", "publication": "HUMAN_APPROVAL_REQUIRED"}
    write_new(target, cfg)
    return target


def preregister(root: Path, *, exp_id: str, title: str, hypothesis: str, falsifier: str,
                baseline: str, metrics: str, human_impact: str, questions: list[str],
                ois_requirements: list[str], limitation_type: str,
                prior_limitation: str = "NOT_APPLICABLE", changed_condition: str = "NOT_APPLICABLE",
                preservation_target: str = "NOT_APPLICABLE") -> Path:
    cfg = project(root)
    slug(exp_id, "experiment id")
    q = select(questions, QUESTIONS, "questions")
    if limitation_type not in LIMITATIONS:
        raise ResearchError("invalid limitation_type")
    if "IMPOSSIBILITY" in q and limitation_type == "NOT_APPLICABLE":
        raise ResearchError("impossibility requires a limitation category")
    if "EMERGENCE" in q and (prior_limitation == "NOT_APPLICABLE" or changed_condition == "NOT_APPLICABLE"):
        raise ResearchError("emergence requires a prior limitation and changed condition")
    if "PRESERVATION" in q and preservation_target == "NOT_APPLICABLE":
        raise ResearchError("preservation requires a human preservation target")
    if not isinstance(ois_requirements, list) or len(ois_requirements) != len(set(ois_requirements)):
        raise ResearchError("requirements must be a list without duplicates")
    if cfg["method"] == "OIS_FOUR_QUESTIONS":
        if not ois_requirements or any(not isinstance(s, str) or not REQ.fullmatch(s) for s in ois_requirements):
            raise ResearchError("OIS method requires OIS5-XX-XXX requirement references")
    elif ois_requirements:
        raise ResearchError("general method cannot claim OIS requirement coverage")
    record = {"schema": "research-lab.preregistration/v1", "id": exp_id, "project": cfg["id"],
              "title": text(title, "title"), "hypothesis": text(hypothesis, "hypothesis"),
              "falsifier": text(falsifier, "falsifier"), "baseline": text(baseline, "baseline"),
              "metrics": text(metrics, "metrics"), "human_impact": text(human_impact, "human impact"),
              "questions": q, "ois_requirements": sorted(ois_requirements), "limitation_type": limitation_type,
              "prior_limitation": text(prior_limitation, "prior limitation"),
              "changed_condition": text(changed_condition, "changed condition"),
              "preservation_target": text(preservation_target, "preservation target"),
              "registered_at": utc(), "status": "PREREGISTERED", "claims": "NOT_ESTABLISHED"}
    target = root / "research" / exp_id / "preregistration.json"
    write_new(target, record)
    return target


def experiment(root: Path, exp_id: str) -> dict:
    cfg = project(root)
    slug(exp_id, "experiment id")
    reg = load(root / "research" / exp_id / "preregistration.json")
    if reg.get("id") != exp_id or reg.get("project") != cfg["id"]:
        raise ResearchError("preregistration/project mismatch")
    return reg


def observe(root: Path, exp_id: str, *, phase: str, result: str, evidence_basis: str,
            evidence_ref: str, method_notes: str, synthetic: bool = True) -> Path:
    experiment(root, exp_id)
    if phase not in PHASES or result not in RESULTS or evidence_basis not in EVIDENCE_BASES:
        raise ResearchError("invalid observation classification")
    if not isinstance(synthetic, bool):
        raise ResearchError("synthetic must be a boolean")
    if not synthetic:
        raise ResearchError("real data collection requires an independently approved protected study; not supported here")
    record = {"schema": "research-lab.observation/v1", "id": str(uuid4()), "experiment": exp_id,
              "phase": phase, "result": result, "evidence_basis": evidence_basis,
              "evidence_ref": text(evidence_ref, "evidence reference"),
              "method_notes": text(method_notes, "method notes"),
              "synthetic": synthetic, "verification": "UNVERIFIED_REPORT", "recorded_at": utc()}
    target = root / "research" / exp_id / "observations" / f"{record['id']}.json"
    write_new(target, record)
    return target


def observations(root: Path, exp_id: str) -> list[dict]:
    experiment(root, exp_id)
    path = root / "research" / exp_id / "observations"
    records = [load(p) for p in sorted(path.glob("*.json"))] if path.exists() else []
    for x in records:
        if x.get("experiment") != exp_id or x.get("synthetic") is not True or x.get("verification") != "UNVERIFIED_REPORT":
            raise ResearchError("unrecognized or unsafe observation")
        if x.get("phase") not in PHASES or x.get("result") not in RESULTS:
            raise ResearchError("corrupted observation classification")
    return records


def assess(root: Path, exp_id: str) -> dict:
    reg = experiment(root, exp_id)
    records = observations(root, exp_id)
    failures = {o["phase"] for o in records if o["result"] == "FAIL"}
    passes = {o["phase"] for o in records if o["result"] == "PASS"}
    signals = {}
    for question in reg["questions"]:
        if question == "POSSIBILITY":
            signals[question] = "REPORTED_IMPLEMENTATION_PASS" if "IMPLEMENTATION" in passes else "UNRESOLVED"
        elif question == "IMPOSSIBILITY":
            signals[question] = "REPORTED_BOUNDED_LIMITATION" if failures else "UNRESOLVED"
        elif question == "EMERGENCE":
            signals[question] = "REPORTED_CONDITIONAL_TRANSITION" if "BASELINE" in failures and "IMPLEMENTATION" in passes else "UNRESOLVED"
        else:
            signals[question] = "HUMAN_FIDELITY_UNVERIFIED"
    return {"schema": "research-lab.assessment/v1", "project": reg["project"], "experiment": exp_id,
            "status": "UNVERIFIED_RESEARCH_EVIDENCE", "questions": reg["questions"],
            "signals": signals, "observation_count": len(records),
            "limitations": ["All observations are caller-reported synthetic fixtures, not verified empirical findings.",
                            "Failed baselines never prove fundamental or historical impossibility.",
                            "A passing comparison does not establish scientific novelty, effectiveness or OIS conformance.",
                            "Human meaning, dignity, consent and authority cannot be validated by synthetic scores."],
            "independent_review": "NOT_PERFORMED", "publishable_claim": False}


def render(root: Path, exp_id: str) -> str:
    reg, result, obs = experiment(root, exp_id), assess(root, exp_id), observations(root, exp_id)
    lines = [f"# {reg['title']}", "", f"**Experiment:** `{exp_id}` | **Project:** `{reg['project']}`",
             "**Research state:** UNVERIFIED / SYNTHETIC / NOT PEER-REVIEWED", "", "## Preregistration",
             f"- Questions: {', '.join(reg['questions'])}", f"- OIS references (syntax only): {', '.join(reg['ois_requirements']) or 'Not applicable'}",
             f"- Hypothesis: {reg['hypothesis']}", f"- Falsifier: {reg['falsifier']}",
             f"- Baseline: {reg['baseline']}", f"- Metrics: {reg['metrics']}",
             f"- Human impact: {reg['human_impact']}", f"- Limitation type: {reg['limitation_type']}",
             f"- Prior limitation: {reg['prior_limitation']}",
             f"- Changed condition: {reg['changed_condition']}",
             f"- Preservation target: {reg['preservation_target']}", "", "## Recorded observations (claims not verified)"]
    if not obs:
        lines.append("No observations recorded.")
    for o in obs:
        lines.extend([f"- `{o['phase']}` / `{o['result']}` / `{o['evidence_basis']}` — {o['evidence_ref']}",
                      f"  - Method: {o['method_notes']}"])
    lines.extend(["", "## Bounded assessment"])
    for q, state in result["signals"].items():
        lines.append(f"- {q}: `{state}`")
    lines += ["", "## Limitations and verification gates"] + [f"- {x}" for x in result["limitations"]]
    lines += ["", "**Independent review:** NOT PERFORMED. **Publication:** NOT AUTHORIZED.",
              "", "## Reproduction", f"Run `research-lab report --project . --experiment {exp_id}` and `research-lab verify --project . --experiment {exp_id}` with the pinned source revision.", ""]
    return "\n".join(lines)


def verify(root: Path, exp_id: str) -> dict:
    reg = experiment(root, exp_id)
    obs = observations(root, exp_id)
    path = root / "research" / exp_id
    files = [path / "preregistration.json"] + sorted((path / "observations").glob("*.json")) if (path / "observations").exists() else [path / "preregistration.json"]
    hashes = {f.relative_to(root).as_posix(): digest(f.read_bytes()) for f in files}
    return {"project": reg["project"], "experiment": exp_id, "file_sha256": hashes,
            "observation_count": len(obs), "local_hashes_only": True,
            "warning": "This is not an externally witnessed signature or tamper-proof audit."}


def stage(root: Path, exp_id: str, checkout: Path, *, include_ai: bool = False) -> Path:
    """Stage one research packet in a *separately checked out* exact target repo.

    Does NOT commit, push, open PR or auto-accept any finding.
    Only trusted local workspace, never untrusted paths or public workflows.
    """
    import subprocess
    import shutil
    cfg, reg = project(root), experiment(root, exp_id)
    checkout = checkout.resolve(strict=True)
    def git(*args: str) -> str:
        result = subprocess.run(["git", "-C", str(checkout), *args], capture_output=True, text=True, check=False)
        if result.returncode != 0:
            raise ResearchError("target checkout is not a usable Git repository")
        return result.stdout.strip()
    actual = git("remote", "get-url", "origin")
    repo = cfg["repository"]
    if actual not in (f"https://github.com/{repo}.git", f"https://github.com/{repo}", f"git@github.com:{repo}.git"):
        raise ResearchError("checkout remote does not match the exact configured destination repository")
    current = git("branch", "--show-current")
    if not current or current.lower() in {"main", "master"}:
        raise ResearchError("refuse staging on main/master or detached HEAD; use a research branch")
    if git("status", "--porcelain"):
        raise ResearchError("target working tree must be clean before staging")
    destination = checkout / "research" / exp_id
    if destination.exists() or destination.is_symlink():
        raise ResearchError("refuse to overwrite existing target research packet")
    source = root / "research" / exp_id
    destination.mkdir(parents=True)
    shutil.copyfile(source / "preregistration.json", destination / "preregistration.json")
    if (source / "observations").is_dir():
        shutil.copytree(source / "observations", destination / "observations")
    (destination / "findings.md").write_text(render(root, exp_id), encoding="utf-8")
    (destination / "integrity.json").write_bytes(json_bytes(verify(root, exp_id)))
    if include_ai and (source / "drafts").is_dir():
        shutil.copytree(source / "drafts", destination / "drafts")
    return destination
