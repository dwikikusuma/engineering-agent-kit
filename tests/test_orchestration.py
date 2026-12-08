from graphlib import TopologicalSorter
from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = ROOT / "examples/orchestration-workflows.md"
STANDARD = ROOT / "standards/agent-orchestration.md"


class WorkflowExamplesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.workflows = WORKFLOWS.read_text(encoding="utf-8")

    def test_published_workflow_graphs_are_acyclic_and_have_required_gates(self):
        graphs = re.findall(r"```mermaid\nflowchart TD\n(.*?)\n```", self.workflows, re.S)
        expected = [
            {
                "candidate": {"backend", "frontend", "migration"},
                "qa": {"candidate"},
                "review": {"candidate"},
                "release": {"candidate", "qa", "review", "other_checks"},
            },
            {
                "remediation": {"old_candidate", "rejected"},
                "new_candidate": {"remediation"},
                "new_review": {"new_candidate"},
                "new_release": {"new_candidate", "new_review"},
            },
            {
                "test_auth": {"candidate"},
                "test_run": {"candidate", "test_auth"},
                "test_evidence": {"test_run"},
                "db_review": {"candidate", "test_evidence", "qa", "security"},
                "target_auth": {"candidate", "test_evidence", "db_review"},
                "target_run": {"target_auth"},
                "verification": {"target_run"},
            },
            {
                "candidate": {"fix"},
                "review": {"candidate"},
                "qa": {"candidate", "review"},
                "release": {"candidate", "review", "qa"},
            },
        ]
        self.assertEqual(len(graphs), len(expected))
        node = r'([a-z_]+)(?:\["[^"]+"\])?'
        for diagram, gates in zip(graphs, expected, strict=True):
            with self.subTest(diagram=diagram.splitlines()[0].strip()):
                prerequisites = {}
                for edge in diagram.splitlines():
                    endpoints = re.fullmatch(rf"\s*{node} --> {node}", edge)
                    self.assertIsNotNone(endpoints, edge)
                    source, target = endpoints.groups()
                    prerequisites.setdefault(source, set())
                    prerequisites.setdefault(target, set()).add(source)
                tuple(TopologicalSorter(prerequisites).static_order())
                for gate, inputs in gates.items():
                    self.assertEqual(prerequisites[gate], inputs, gate)

    def test_published_release_examples_reject_stale_or_mismatched_evidence(self):
        rows = re.findall(r"^\| (C\d[^\n]+) \|$", self.workflows, re.M)
        self.assertGreaterEqual(len(rows), 7)
        for row in rows:
            candidate, review, approval, artifact, result = row.split(" | ")
            reviewed_candidate, verdict = review.rsplit(" ", 1)
            approved_candidate, decision = approval.rsplit(" ", 1)
            with self.subTest(row=row):
                eligible = (
                    candidate == reviewed_candidate == approved_candidate == artifact
                    and verdict == "APPROVE"
                    and decision == "authorized"
                )
                self.assertEqual(eligible, result == "Eligible")

    def test_lifecycle_supports_human_only_gates_and_candidate_withdrawal(self):
        rows = re.findall(r"^\| `([A-Z_]+)` \| [^|]+ \| ([^|]+) \|$", STANDARD.read_text(), re.M)
        exits = {state: set(re.findall(r"`([A-Z_]+)`", rules)) for state, rules in rows}
        paths = (
            ("DRAFT", "READY", "IN_REVIEW", "APPROVED", "DONE"),
            ("IN_PROGRESS", "SUBMITTED", "DONE"),
            ("IN_PROGRESS", "SUBMITTED", "CANCELLED"),
        )
        for path in paths:
            with self.subTest(path=path):
                for current, next_state in zip(path, path[1:]):
                    self.assertIn(next_state, exits[current])


if __name__ == "__main__":
    unittest.main()
