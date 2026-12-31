"""Unit tests for branch/path/variable conditions."""
import unittest

from scripts.plan import select


class PlanTests(unittest.TestCase):
    def test_master_application_change(self):
        plan = select("push", "refs/heads/master", "", ["app/main.py"])
        self.assertTrue(plan.build and plan.trusted and plan.stub)
        self.assertFalse(plan.tests or plan.docs)

    def test_docs_only_master(self):
        plan = select("push", "refs/heads/master", "", ["docs/docs/intro.md"])
        self.assertTrue(plan.docs and plan.pages)
        self.assertFalse(plan.build or plan.stub or plan.tests)

    def test_feature_branch(self):
        plan = select("push", "refs/heads/feature/demo", "", ["app/main.py"])
        self.assertTrue(plan.build and plan.tests)
        self.assertFalse(plan.stub or plan.trusted)

    def test_deploy_branch(self):
        plan = select("push", "refs/heads/deploy/demo", "", ["app/main.py"])
        self.assertTrue(plan.stub and plan.tests)
        self.assertFalse(plan.trusted)

    def test_pull_request(self):
        plan = select("pull_request", "refs/pull/3/merge", "feature/demo", ["app/main.py"])
        self.assertTrue(plan.build and plan.tests)
        self.assertFalse(plan.stub or plan.trusted or plan.pages)

    def test_manual_stub(self):
        plan = select("workflow_dispatch", "refs/heads/feature/demo", "", [], mode="stub")
        self.assertTrue(plan.build and plan.stub and plan.tests)

    def test_variable_disables_stub(self):
        plan = select(
            "workflow_dispatch", "refs/heads/master", "", [],
            force_build=True, mode="stub", stubs_enabled=False,
        )
        self.assertTrue(plan.build and plan.trusted)
        self.assertFalse(plan.stub)

    def test_schedule(self):
        plan = select("schedule", "refs/heads/master", "", None)
        self.assertFalse(any(vars(plan).values()))

    def test_release(self):
        plan = select("push", "refs/tags/v1.0.0", "", None)
        self.assertTrue(plan.release and plan.build and plan.stub and plan.tests)
        self.assertFalse(plan.pages)

    def test_invalid_release(self):
        plan = select("push", "refs/tags/v1.0.0", "", None, tag_on_master=False)
        self.assertFalse(plan.release or plan.build or plan.trusted)

    def test_initial_push(self):
        plan = select("push", "refs/heads/master", "", None)
        self.assertTrue(plan.build and plan.docs and plan.pages)
