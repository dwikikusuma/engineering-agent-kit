from graphlib import TopologicalSorter
from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = ROOT / "examples/orchestration-workflows.md"
STANDARD = ROOT / "standards/agent-orchestration.md"


def workflow_prerequisites(diagram):
    node = r'([a-z_]+)(?:\["[^"]+"\])?'
    prerequisites = {}
    for edge in diagram.splitlines():
        endpoints = re.fullmatch(rf"\s*{node} -->(?:\|([^|]+)\|)? {node}", edge)
        if endpoints is None:
            raise ValueError(f"Unrecognized workflow edge: {edge}")
        source, trigger, target = endpoints.groups()
        prerequisites.setdefault(source, {})
        inputs = prerequisites.setdefault(target, {})
        if source in inputs:
            raise ValueError(f"Duplicate prerequisite: {edge}")
        inputs[source] = trigger
    return prerequisites


def pending_inputs(prerequisites, gate, revision, verified_decisions, accepted_inputs):
    pending = set()
    for source, trigger in prerequisites[gate].items():
        if trigger is not None:
            decision = verified_decisions.get(trigger)
            if decision == ("NOT_APPLICABLE", revision):
                continue
            if decision != ("APPLICABLE", revision):
                pending.add(source)
                continue
        if accepted_inputs.get(source) != revision:
            pending.add(source)
    return pending


class WorkflowExamplesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.workflows = WORKFLOWS.read_text(encoding="utf-8")
        diagrams = re.findall(r"```mermaid\nflowchart TD\n(.*?)\n```", cls.workflows, re.S)
        cls.graphs = [workflow_prerequisites(diagram) for diagram in diagrams]

    def test_published_workflow_graphs_are_acyclic_and_have_required_gates(self):
        expected = [
            {
                "backend": {"architecture_approval"},
                "schema": set(),
                "schema_approval": set(),
                "migration": set(),
                "migration_checks": set(),
                "candidate": {"backend", "frontend"},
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
                "qa": set(),
                "security": set(),
                "db_review": {"candidate", "test_evidence"},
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
            {
                "approval": set(),
                "first": {"approval"},
                "initial_review": {"first"},
                "initial_qa": {"first"},
                "correction": {"initial_review", "initial_qa"},
                "docs": {"correction"},
                "final_review": {"docs"},
                "final_qa": {"docs"},
                "handoff": {"docs", "final_review", "final_qa"},
            },
        ]
        conditional_edges = [
            {
                ("architecture_approval", "schema", "schema change"),
                ("schema", "schema_approval", "schema change"),
                ("schema_approval", "migration", "schema change"),
                ("architecture_approval", "migration", "migration required"),
                ("migration", "backend", "migration required"),
                ("migration", "candidate", "migration required"),
                ("candidate", "migration_checks", "migration required"),
                ("migration_checks", "release", "migration required"),
            },
            set(),
            {
                ("test_evidence", "qa", "independent QA required"),
                ("qa", "db_review", "independent QA required"),
                ("test_evidence", "security", "independent Security required"),
                ("security", "db_review", "independent Security required"),
            },
            set(),
            set(),
        ]
        self.assertEqual(len(self.graphs), len(expected))
        for index, (prerequisites, gates, conditional) in enumerate(
            zip(self.graphs, expected, conditional_edges, strict=True)
        ):
            with self.subTest(diagram=index):
                tuple(TopologicalSorter(prerequisites).static_order())
                for gate, inputs in gates.items():
                    mandatory = {source for source, trigger in prerequisites[gate].items() if trigger is None}
                    self.assertEqual(mandatory, inputs, gate)
                self.assertEqual(
                    {
                        (source, target, trigger)
                        for target, inputs in prerequisites.items()
                        for source, trigger in inputs.items()
                        if trigger is not None
                    },
                    conditional,
                )

    def test_feature_fan_in_requires_migration_only_when_applicable(self):
        graph = self.graphs[0]
        revision = "C1 / digest-1"
        for gate, inputs, migration_input in (
            ("backend", ("architecture_approval",), "migration"),
            ("candidate", ("backend", "frontend"), "migration"),
            ("release", ("candidate", "qa", "review", "other_checks"), "migration_checks"),
        ):
            evidence = dict.fromkeys(inputs, revision)
            for status, decision_revision, pending in (
                ("NOT_APPLICABLE", revision, set()),
                ("APPLICABLE", revision, {migration_input}),
                ("UNRESOLVED", revision, {migration_input}),
                ("NOT_APPLICABLE", "older candidate", {migration_input}),
                ("NOT_APPLICABLE", None, {migration_input}),
            ):
                with self.subTest(gate=gate, status=status, decision_revision=decision_revision):
                    decisions = {"migration required": (status, decision_revision)} if decision_revision else {}
                    self.assertEqual(pending_inputs(graph, gate, revision, decisions, evidence), pending)

            decisions = {"migration required": ("APPLICABLE", revision)}
            self.assertEqual(
                pending_inputs(graph, gate, revision, decisions, {**evidence, migration_input: revision}),
                set(),
            )

    def test_data_only_migration_retains_mandatory_review(self):
        graph = self.graphs[0]
        revision = "C1 / digest-1"
        decisions = {
            "migration required": ("APPLICABLE", revision),
            "schema change": ("NOT_APPLICABLE", revision),
        }
        self.assertEqual(
            pending_inputs(graph, "migration", revision, decisions, {"architecture_approval": revision}),
            set(),
        )
        release_inputs = dict.fromkeys(("candidate", "qa", "review", "other_checks"), revision)
        self.assertEqual(
            pending_inputs(graph, "release", revision, decisions, release_inputs),
            {"migration_checks"},
        )
        decisions["schema change"] = ("APPLICABLE", revision)
        self.assertEqual(
            pending_inputs(graph, "migration", revision, decisions, {"architecture_approval": revision}),
            {"schema_approval"},
        )

    def test_migration_fan_in_resolves_qa_and_security_independently(self):
        graph = self.graphs[2]
        revision = "M1 / digest-1"
        evidence = dict.fromkeys(("candidate", "test_evidence"), revision)
        for qa_status, security_status, pending in (
            ("NOT_APPLICABLE", "NOT_APPLICABLE", set()),
            ("APPLICABLE", "NOT_APPLICABLE", {"qa"}),
            ("NOT_APPLICABLE", "APPLICABLE", {"security"}),
            ("APPLICABLE", "APPLICABLE", {"qa", "security"}),
            ("UNRESOLVED", "NOT_APPLICABLE", {"qa"}),
            ("NOT_APPLICABLE", "UNRESOLVED", {"security"}),
        ):
            with self.subTest(qa=qa_status, security=security_status):
                decisions = {
                    "independent QA required": (qa_status, revision),
                    "independent Security required": (security_status, revision),
                }
                self.assertEqual(pending_inputs(graph, "db_review", revision, decisions, evidence), pending)

        decisions = {
            "independent QA required": ("APPLICABLE", revision),
            "independent Security required": ("APPLICABLE", revision),
        }
        evidence.update(qa=revision, security="M0 / digest-0")
        self.assertEqual(pending_inputs(graph, "db_review", revision, decisions, evidence), {"security"})
        evidence["security"] = revision
        self.assertEqual(pending_inputs(graph, "db_review", revision, decisions, evidence), set())

    def test_inapplicability_preserves_mandatory_reviews_and_approvals(self):
        graph = self.graphs[2]
        revision = "M1 / digest-1"
        decisions = {
            "independent QA required": ("NOT_APPLICABLE", revision),
            "independent Security required": ("NOT_APPLICABLE", revision),
        }
        for gate, inputs, mandatory in (
            ("test_run", ("candidate",), "test_auth"),
            ("target_auth", ("candidate", "test_evidence"), "db_review"),
            ("target_run", (), "target_auth"),
            ("verification", (), "target_run"),
        ):
            with self.subTest(gate=gate):
                evidence = dict.fromkeys(inputs, revision)
                self.assertEqual(pending_inputs(graph, gate, revision, decisions, evidence), {mandatory})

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

    def test_pilot_handoff_requires_review_and_qa_on_the_final_revision(self):
        graph = self.graphs[4]
        first_revision = "a" * 40
        final_revision = "b" * 40
        evidence = {"docs": final_revision, "final_review": first_revision}
        self.assertEqual(pending_inputs(graph, "handoff", final_revision, {}, evidence),
                         {"final_review", "final_qa"})
        evidence.update(final_review=final_revision, final_qa=first_revision)
        self.assertEqual(pending_inputs(graph, "handoff", final_revision, {}, evidence),
                         {"final_qa"})
        evidence["final_qa"] = final_revision
        self.assertEqual(pending_inputs(graph, "handoff", final_revision, {}, evidence), set())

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
