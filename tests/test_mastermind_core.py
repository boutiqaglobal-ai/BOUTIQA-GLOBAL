import unittest

from mastermind_core import (
    AgentRegistry, AgentSpec, AuditLog, DecisionStatus, Mastermind,
    PolicyEngine, TaskRequest, TaskStatus, default_registry,
)


class MastermindCoreTests(unittest.TestCase):
    def setUp(self):
        self.audit = AuditLog(":memory:")
        self.mastermind = Mastermind(default_registry(), self.audit)

    def tearDown(self):
        self.mastermind.close()

    def test_default_agents_are_registered(self):
        ids = {agent.agent_id for agent in self.mastermind.registry.list_agents()}
        self.assertIn("mastermind", ids)
        self.assertIn("growth-marketing", ids)
        self.assertIn("supplier-intelligence", ids)

    def test_safe_analysis_is_dry_run_only(self):
        task = TaskRequest("growth-marketing", "analyze", "Review weekly traffic")
        result = self.mastermind.submit(task)
        self.assertEqual(result["status"], TaskStatus.DRY_RUN.value)
        self.assertFalse(result["executed"])

    def test_high_impact_actions_require_approval(self):
        task = TaskRequest("growth-marketing", "launch_campaign", "Launch paid ads")
        result = self.mastermind.submit(task)
        self.assertEqual(result["status"], TaskStatus.APPROVAL_REQUIRED.value)
        self.assertFalse(result["executed"])

    def test_unknown_external_action_is_denied(self):
        task = TaskRequest("growth-marketing", "transfer_funds", "Move seller proceeds")
        result = self.mastermind.submit(task)
        self.assertEqual(result["status"], TaskStatus.DENIED.value)

    def test_agent_cannot_use_ungranted_action(self):
        task = TaskRequest("customer-support", "reversible_internal", "Modify account record")
        result = self.mastermind.submit(task)
        self.assertEqual(result["status"], TaskStatus.DENIED.value)

    def test_country_scope_is_enforced(self):
        task = TaskRequest("mastermind", "analyze", "Research another market", country="AE")
        result = self.mastermind.submit(task)
        self.assertEqual(result["status"], TaskStatus.DENIED.value)

    def test_kill_switch_blocks_even_safe_tasks(self):
        self.mastermind.set_kill_switch(True)
        task = TaskRequest("mastermind", "analyze", "Summarize system status")
        result = self.mastermind.submit(task)
        self.assertEqual(result["status"], TaskStatus.DENIED.value)
        self.assertEqual(result["reason"], "global_kill_switch_enabled")

    def test_duplicate_idempotency_key_is_rejected(self):
        task = TaskRequest("mastermind", "analyze", "First request",
                           idempotency_key="same-key")
        self.assertEqual(self.mastermind.submit(task)["status"], TaskStatus.DRY_RUN.value)
        duplicate = TaskRequest("mastermind", "analyze", "Retry request",
                                idempotency_key="same-key")
        self.assertEqual(self.mastermind.submit(duplicate)["status"], TaskStatus.DENIED.value)

    def test_audit_log_redacts_sensitive_metadata_keys(self):
        task = TaskRequest(
            "mastermind", "analyze", "Audit redaction test",
            metadata={"source": "dashboard", "api_token": "do-not-store"},
        )
        self.mastermind.submit(task)
        events = self.audit.events_for_task(task.task_id)
        self.assertEqual(len(events), 1)
        self.assertNotIn("api_token", events[0]["metadata_json"])
        self.assertIn("source", events[0]["metadata_json"])

    def test_registry_rejects_duplicate_agent_ids(self):
        registry = AgentRegistry()
        agent = AgentSpec("test-agent", "Test", "Test agent", ("analyze",))
        registry.register(agent)
        with self.assertRaises(ValueError):
            registry.register(agent)


if __name__ == "__main__":
    unittest.main()
