from __future__ import annotations
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch
from research_lab import core
from research_lab.ai import call_openai, extract_output, research_prompt
from research_lab.cli import main


class LabTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name) / "project"
        core.init_project(self.root, "sample-ois", "example-org/sample-ois")

    def register(self, **overrides):
        args = dict(
            exp_id="test-alpha",
            title="Test hypothesis",
            hypothesis="We can preserve context",
            falsifier="Context marker absent",
            baseline="Fixture A baseline",
            metrics="Marker counts",
            human_impact="No actual humans used",
            questions=["POSSIBILITY"],
            ois_requirements=["OIS5-03-003"],
            limitation_type="NOT_APPLICABLE",
        )
        args.update(overrides)
        return core.preregister(self.root, **args)

    def observe(self, **overrides):
        args = dict(
            phase="IMPLEMENTATION",
            result="PASS",
            evidence_basis="OBSERVED",
            evidence_ref="urn:synthetic:run:1",
            method_notes="Fictional unit test",
            synthetic=True,
        )
        args.update(overrides)
        return core.observe(self.root, "test-alpha", **args)

    def test_init_contract(self):
        cfg = core.project(self.root)
        self.assertEqual(cfg["repository"], "example-org/sample-ois")
        self.assertEqual(cfg["governing_standard"], "OIS v5.0")

    def test_no_manifest_overwrite(self):
        with self.assertRaises(FileExistsError):
            core.init_project(self.root, "sample-ois", "example-org/sample-ois")

    def test_invalid_slug_rejected(self):
        with self.assertRaises(core.ResearchError):
            core.init_project(Path(self.tmp.name) / "else", "../bad", "example-org/repo")

    def test_invalid_repo_rejected(self):
        with self.assertRaises(core.ResearchError):
            core.init_project(Path(self.tmp.name) / "else", "safe-project", "https://x.bad/a")

    def test_traversal_rejected(self):
        with self.assertRaises(core.ResearchError):
            core.preregister(
                self.root,
                exp_id="../evil",
                title="t",
                hypothesis="h",
                falsifier="f",
                baseline="b",
                metrics="m",
                human_impact="x",
                questions=["POSSIBILITY"],
                ois_requirements=["OIS5-03-003"],
                limitation_type="NOT_APPLICABLE",
            )

    def test_registration(self):
        path = self.register()
        self.assertEqual(json.loads(path.read_text(encoding="utf-8"))["status"], "PREREGISTERED")

    def test_no_registration_overwrite(self):
        self.register()
        with self.assertRaises(FileExistsError):
            self.register()

    def test_missing_registration(self):
        with self.assertRaises(core.ResearchError):
            self.observe()

    def test_invalid_question(self):
        with self.assertRaises(core.ResearchError):
            self.register(questions=["MYSTERY"])

    def test_duplicate_question(self):
        with self.assertRaises(core.ResearchError):
            self.register(questions=["POSSIBILITY", "POSSIBILITY"])

    def test_invalid_ois_reference(self):
        with self.assertRaises(core.ResearchError):
            self.register(ois_requirements=["OIS6-03-003"])

    def test_general_method_no_ois(self):
        other = Path(self.tmp.name) / "general"
        core.init_project(other, "other-project", "example-org/other-project", method="GENERAL_FOUR_QUESTIONS")
        with self.assertRaises(core.ResearchError):
            core.preregister(
                other,
                exp_id="other-test",
                title="t",
                hypothesis="h",
                falsifier="f",
                baseline="b",
                metrics="m",
                human_impact="x",
                questions=["POSSIBILITY"],
                ois_requirements=["OIS5-03-003"],
                limitation_type="NOT_APPLICABLE",
            )

    def test_general_method_accepts_empty(self):
        other = Path(self.tmp.name) / "general"
        core.init_project(other, "other-project", "example-org/other-project", method="GENERAL_FOUR_QUESTIONS")
        obj = core.preregister(
            other,
            exp_id="other-test",
            title="t",
            hypothesis="h",
            falsifier="f",
            baseline="b",
            metrics="m",
            human_impact="x",
            questions=["POSSIBILITY"],
            ois_requirements=[],
            limitation_type="NOT_APPLICABLE",
        )
        self.assertTrue(obj.exists())

    def test_impossibility_limitation(self):
        with self.assertRaises(core.ResearchError):
            self.register(questions=["IMPOSSIBILITY"])

    def test_emergence_needs_change(self):
        with self.assertRaises(core.ResearchError):
            self.register(questions=["EMERGENCE"])

    def test_preservation_needs_target(self):
        with self.assertRaises(core.ResearchError):
            self.register(questions=["PRESERVATION"])

    def test_observation_durable_and_bounded(self):
        self.register()
        a = self.observe()
        self.assertEqual(json.loads(a.read_text(encoding="utf-8"))["verification"], "UNVERIFIED_REPORT")
        self.assertEqual(len(core.observations(self.root, "test-alpha")), 1)

    def test_reject_real_data(self):
        self.register()
        with self.assertRaises(core.ResearchError):
            self.observe(synthetic=False)

    def test_reject_unknown_basis(self):
        self.register()
        with self.assertRaises(core.ResearchError):
            self.observe(evidence_basis="PROVEN")

    def test_empty_assessment(self):
        self.register()
        self.assertEqual(core.assess(self.root, "test-alpha")["signals"]["POSSIBILITY"], "UNRESOLVED")

    def test_possible_not_certified(self):
        self.register()
        self.observe()
        self.assertEqual(core.assess(self.root, "test-alpha")["signals"]["POSSIBILITY"], "REPORTED_IMPLEMENTATION_PASS")
        self.assertFalse(core.assess(self.root, "test-alpha")["publishable_claim"])

    def test_conditional_transition_not_novelty(self):
        self.register(
            questions=["POSSIBILITY", "IMPOSSIBILITY", "EMERGENCE", "PRESERVATION"],
            limitation_type="CONDITIONAL",
            prior_limitation="old condition",
            changed_condition="new condition",
            preservation_target="human context",
        )
        self.observe(phase="BASELINE", result="FAIL")
        self.observe(phase="IMPLEMENTATION", result="PASS")
        assess = core.assess(self.root, "test-alpha")
        self.assertEqual(assess["signals"]["EMERGENCE"], "REPORTED_CONDITIONAL_TRANSITION")
        self.assertEqual(assess["signals"]["PRESERVATION"], "HUMAN_FIDELITY_UNVERIFIED")
        self.assertEqual(assess["status"], "UNVERIFIED_RESEARCH_EVIDENCE")

    def test_negative_result_is_retained(self):
        self.register(questions=["IMPOSSIBILITY"], limitation_type="ARCHITECTURAL")
        self.observe(result="FAIL")
        self.assertEqual(core.assess(self.root, "test-alpha")["signals"]["IMPOSSIBILITY"], "REPORTED_BOUNDED_LIMITATION")

    def test_verification_has_hashes_not_signature(self):
        self.register()
        self.observe()
        v = core.verify(self.root, "test-alpha")
        self.assertEqual(len(v["file_sha256"]), 2)
        self.assertTrue(v["local_hashes_only"])

    def test_report_discloses_synthetic(self):
        self.register()
        self.observe()
        r = core.render(self.root, "test-alpha")
        self.assertIn("NOT PEER-REVIEWED", r)
        self.assertIn("NOT AUTHORIZED", r)

    def test_prompt_does_not_request_hidden_reasoning(self):
        self.register()
        p = research_prompt(self.root, "test-alpha")
        self.assertIn("not discoveries", p)
        self.assertIn("example-org/sample-ois", p)

    def test_missing_api_key_denied(self):
        with patch.dict("os.environ", {}, clear=True):
            with self.assertRaises(core.ResearchError):
                call_openai("hi", "test-model")

    def test_undone_response_denied(self):
        with self.assertRaises(core.ResearchError):
            extract_output({"status": "in_progress", "output": []})

    def test_completed_response_parsed(self):
        o = {"status": "completed", "output": [{"type": "message", "content": [{"type": "output_text", "text": "A trial draft"}]}]}
        self.assertEqual(extract_output(o), "A trial draft")

    def test_no_api_call_without_execute(self):
        self.register()
        args = ["ai-draft", "--project", str(self.root), "--experiment", "test-alpha", "--model", "x"]
        self.assertEqual(main(args), 2)

    def test_staging_remote_mismatch_denied(self):
        self.register()
        checkout = Path(self.tmp.name) / "checkout"
        checkout.mkdir()

        def git(*parts):
            return subprocess.run(["git", "-C", str(checkout), *parts], capture_output=True, check=True)

        git("init", "-b", "research/test")
        git("remote", "add", "origin", "https://github.com/other/repo.git")
        with self.assertRaises(core.ResearchError):
            core.stage(self.root, "test-alpha", checkout)

    def test_staging_on_main_denied(self):
        self.register()
        checkout = Path(self.tmp.name) / "checkout"
        checkout.mkdir()

        def git(*parts):
            return subprocess.run(["git", "-C", str(checkout), *parts], capture_output=True, check=True)

        git("init", "-b", "main")
        git("remote", "add", "origin", "https://github.com/example-org/sample-ois.git")
        with self.assertRaises(core.ResearchError):
            core.stage(self.root, "test-alpha", checkout)

    def test_staging_clean_branch(self):
        self.register()
        self.observe()
        checkout = Path(self.tmp.name) / "checkout"
        checkout.mkdir()

        def git(*parts):
            return subprocess.run(["git", "-C", str(checkout), *parts], capture_output=True, check=True)

        git("init", "-b", "research/demo")
        git("remote", "add", "origin", "https://github.com/example-org/sample-ois.git")
        target = core.stage(self.root, "test-alpha", checkout)
        self.assertTrue((target / "findings.md").exists())
        self.assertTrue((target / "integrity.json").exists())
        self.assertFalse((target / "drafts").exists())

    def test_staging_dirty_denied(self):
        self.register()
        checkout = Path(self.tmp.name) / "checkout"
        checkout.mkdir()

        def git(*parts):
            return subprocess.run(["git", "-C", str(checkout), *parts], capture_output=True, check=True)

        git("init", "-b", "research/demo")
        git("remote", "add", "origin", "https://github.com/example-org/sample-ois.git")
        (checkout / "unrelated.txt").write_text("no", encoding="utf-8")
        with self.assertRaises(core.ResearchError):
            core.stage(self.root, "test-alpha", checkout)


class RepoSample(unittest.TestCase):
    def test_sample_packet(self):
        root = Path(__file__).resolve().parents[1] / "examples" / "sample-project"
        self.assertEqual(core.assess(root, "sample-boundaries")["signals"]["EMERGENCE"], "REPORTED_CONDITIONAL_TRANSITION")

    def test_sample_report_is_not_real_finding(self):
        root = Path(__file__).resolve().parents[1] / "examples" / "sample-project"
        self.assertIn("SYNTHETIC", core.render(root, "sample-boundaries"))


if __name__ == "__main__":
    unittest.main()
