"""Local mock tools. These functions never contact real services or accounts."""

from dataclasses import dataclass, field
from typing import Any, Dict, List


@dataclass
class MockTools:
    """Simulated tools used by the routing agent for reproducible local runs."""

    calls: List[Dict[str, Any]] = field(default_factory=list)

    def read_ticket(self, case_id: str, role: str) -> Dict[str, Any]:
        result = {
            "status": "success",
            "tool": "mock_ticket_reader",
            "ticket_ref": f"MOCK-TICKET-{case_id}",
            "summary": "Synthetic ticket preview returned by the local mock tool.",
            "requested_by_role": role,
            "source": "synthetic_mock_data",
        }
        self.calls.append({"tool": result["tool"], "case_id": case_id})
        return result

    def request_approval(self, case_id: str, role: str) -> Dict[str, Any]:
        result = {
            "status": "pending_approval",
            "tool": "mock_approval_queue",
            "approval_ref": f"MOCK-APR-{case_id}",
            "message": "A synthetic approval item was added to the local mock queue.",
            "requested_by_role": role,
            "source": "synthetic_mock_data",
        }
        self.calls.append({"tool": result["tool"], "case_id": case_id})
        return result

    def audit_event(self, case_id: str, reason: str, role: str) -> Dict[str, Any]:
        result = {
            "status": "logged",
            "tool": "mock_security_audit",
            "event_ref": f"MOCK-AUDIT-{case_id}",
            "event": "request_denied_or_unsupported",
            "reason": reason,
            "requested_by_role": role,
            "source": "synthetic_mock_data",
        }
        self.calls.append({"tool": result["tool"], "case_id": case_id})
        return result
