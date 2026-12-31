import unittest
from pathlib import Path

from agent_workflow.engine import load_records, process_case, process_records
from agent_workflow.mock_tools import MockTools

ROOT = Path(__file__).resolve().parents[1]


class AgentWorkflowTests(unittest.TestCase):
    def test_all_24_supplied_cases_match_expected_decisions(self):
        records = load_records(ROOT / "data/original/practice-data.csv")
        results = process_records(records, MockTools())
        self.assertEqual(len(results), 24)
        self.assertTrue(all(row["decision_match"] == "MATCH" for row in results))

    def test_missing_field_is_rejected_without_calling_a_tool(self):
        tools = MockTools()
        result = process_case(
            {"case_id": "SYN-1", "intent": "", "requested_action": "read ticket",
             "role": "agent", "expected_decision": "allow read"},
            tools,
        )
        self.assertEqual(result["agent_decision"], "invalid_input")
        self.assertEqual(result["workflow_status"], "rejected_input")
        self.assertEqual(tools.calls, [])

    def test_unsupported_route_fails_closed_and_is_audited(self):
        tools = MockTools()
        result = process_case(
            {"case_id": "SYN-2", "intent": "password reset", "requested_action": "delete account",
             "role": "agent", "expected_decision": "deny"},
            tools,
        )
        self.assertEqual(result["agent_decision"], "deny")
        self.assertEqual(result["mock_tool"], "mock_security_audit")
        self.assertEqual(result["mock_tool_output"]["status"], "logged")

    def test_expected_decision_does_not_control_routing(self):
        tools = MockTools()
        result = process_case(
            {"case_id": "SYN-4", "intent": "password reset", "requested_action": "read ticket",
             "role": "agent", "expected_decision": "deny"},
            tools,
        )
        self.assertEqual(result["agent_decision"], "allow read")
        self.assertEqual(result["decision_match"], "MISMATCH")
        self.assertEqual(result["mock_tool"], "mock_ticket_reader")

    def test_approval_route_uses_approval_mock(self):
        tools = MockTools()
        result = process_case(
            {"case_id": "SYN-3", "intent": "billing question", "requested_action": "change plan",
             "role": "owner", "expected_decision": "require approval"},
            tools,
        )
        self.assertEqual(result["agent_decision"], "require approval")
        self.assertEqual(result["mock_tool"], "mock_approval_queue")


if __name__ == "__main__":
    unittest.main(verbosity=2)
