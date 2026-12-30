"""One command-line entrypoint: python -m research_lab."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import sys
from . import __version__
from . import core
from .ai import draft, research_prompt


def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="research-lab", description="Reproducible cross-project research, without autonomous publishing")
    p.add_argument("--version", action="version", version=__version__)
    sub = p.add_subparsers(dest="command", required=True)
    init = sub.add_parser("init", help="register exact intended GitHub destination in a local project")
    init.add_argument("--project", type=Path, required=True)
    init.add_argument("--id", required=True)
    init.add_argument("--repo", required=True)
    init.add_argument("--method", choices=("OIS_FOUR_QUESTIONS", "GENERAL_FOUR_QUESTIONS"), default="OIS_FOUR_QUESTIONS")
    def common(q):
        q.add_argument("--project", type=Path, required=True)
        q.add_argument("--experiment", required=True)
    reg = sub.add_parser("register", help="freeze a falsifiable preregistration before observations")
    common(reg)
    for name in ("title", "hypothesis", "falsifier", "baseline", "metrics", "human-impact"):
        reg.add_argument("--"+name, required=True)
    reg.add_argument("--question", action="append", choices=core.QUESTIONS, required=True)
    reg.add_argument("--ois-id", action="append", default=[])
    reg.add_argument("--limitation-type", choices=core.LIMITATIONS, default="NOT_APPLICABLE")
    reg.add_argument("--changed-condition", default="NOT_APPLICABLE")
    reg.add_argument("--prior-limitation", default="NOT_APPLICABLE")
    reg.add_argument("--preservation-target", default="NOT_APPLICABLE")
    obs = sub.add_parser("observe", help="append a synthetic, explicitly UNVERIFIED trial observation")
    common(obs)
    obs.add_argument("--phase", required=True, choices=core.PHASES)
    obs.add_argument("--result", required=True, choices=core.RESULTS)
    obs.add_argument("--basis", required=True, choices=core.EVIDENCE_BASES)
    obs.add_argument("--ref", required=True)
    obs.add_argument("--notes", required=True)
    for command in ("assess", "report", "verify", "prompt", "ai-draft", "stage"):
        q = sub.add_parser(command)
        common(q)
        if command == "stage":
            q.add_argument("--checkout", type=Path, required=True)
            q.add_argument("--include-ai-drafts", action="store_true")
        if command == "ai-draft":
            q.add_argument("--model", required=True, help="exact model ID from your API access")
            q.add_argument("--execute", action="store_true", help="explicitly enable paid external API call")
    return p


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    try:
        root = args.project
        if args.command == "init":
            out = core.init_project(root, args.id, args.repo, method=args.method)
        elif args.command == "register":
            out = core.preregister(root, exp_id=args.experiment, title=args.title, hypothesis=args.hypothesis,
                      falsifier=args.falsifier, baseline=args.baseline, metrics=args.metrics,
                      human_impact=args.human_impact, questions=args.question, ois_requirements=args.ois_id,
                      limitation_type=args.limitation_type, changed_condition=args.changed_condition,
                      prior_limitation=args.prior_limitation, preservation_target=args.preservation_target)
        elif args.command == "observe":
            out = core.observe(root, args.experiment, phase=args.phase, result=args.result,
                        evidence_basis=args.basis, evidence_ref=args.ref, method_notes=args.notes)
        elif args.command == "assess":
            out = core.assess(root, args.experiment)
        elif args.command == "report":
            out = core.render(root, args.experiment)
        elif args.command == "verify":
            out = core.verify(root, args.experiment)
        elif args.command == "prompt":
            out = research_prompt(root, args.experiment)
        elif args.command == "stage":
            out = core.stage(root, args.experiment, args.checkout, include_ai=args.include_ai_drafts)
        else:
            if not args.execute:
                raise core.ResearchError("External API invocation requires --execute; no call was made")
            out = draft(root, args.experiment, args.model)
        if isinstance(out, Path):
            print(str(out))
        elif isinstance(out, dict):
            print(json.dumps(out, indent=2, ensure_ascii=False, sort_keys=True))
        else:
            print(out)
        return 0
    except (core.ResearchError, FileExistsError, PermissionError) as exc:
        print(f"research-lab: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
