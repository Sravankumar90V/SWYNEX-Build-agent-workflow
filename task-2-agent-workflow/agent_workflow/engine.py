"""Input loading, validation, routing, and mock-tool orchestration."""

import csv
import json
from pathlib import Path
from typing import Any, Dict, Iterable, List, Mapping, Optional

from .mock_tools import MockTools
from .policy import ROUTES, UNSUPPORTED_ROUTE_DECISION

REQUIRED_FIELDS = [
    "case_id",
    "intent",
    "requested_action",
    "role",
    "expected_decision",
]

OUTPUT_FIELDS = [
    "case_id",
    "intent",
    "requested_action",
    "role",
    "input_expected_decision",
    "agent_decision",
    "reason",
    "workflow_status",
    "mock_tool",
    "mock_tool_output",
    "decision_match",
]


def _text(value: Any) -> str:
    """Return a trimmed string without inventing replacement values."""
    return "" if value is None else str(value).strip()


def validate_record(record: Mapping[str, Any]) -> Optional[str]:
    """Return a validation error, or None when all required fields are present."""
    missing = [field for field in REQUIRED_FIELDS if not _text(record.get(field))]
    if missing:
        return "Missing required value(s): " + ", ".join(missing)
    return None


def process_case(record: Mapping[str, Any], tools: Optional[MockTools] = None) -> Dict[str, Any]:
    """Route one case. expected_decision is used only for comparison, never routing."""
    tools = tools or MockTools()
    error = validate_record(record)

    raw = {field: _text(record.get(field)) for field in REQUIRED_FIELDS}
    if error:
        return {
            "case_id": raw["case_id"],
            "intent": raw["intent"],
            "requested_action": raw["requested_action"],
            "role": raw["role"],
            "input_expected_decision": raw["expected_decision"],
            "agent_decision": "invalid_input",
            "reason": error,
            "workflow_status": "rejected_input",
            "mock_tool": "none",
            "mock_tool_output": {"status": "not_called", "reason": error},
            "decision_match": "NOT_EVALUATED",
        }

    intent_key = raw["intent"].casefold()
    action_key = raw["requested_action"].casefold()
    route = ROUTES.get((intent_key, action_key))

    if route is None:
        decision = UNSUPPORTED_ROUTE_DECISION
        reason = (
            "Unsupported intent/action combination. Fail-closed rule applied; "
            "no business tool was called."
        )
        tool_output = tools.audit_event(raw["case_id"], reason, raw["role"])
    else:
        decision = route["decision"]
        reason = route["reason"]
        if decision == "allow read":
            tool_output = tools.read_ticket(raw["case_id"], raw["role"])
        elif decision == "require approval":
            tool_output = tools.request_approval(raw["case_id"], raw["role"])
        else:
            tool_output = tools.audit_event(raw["case_id"], reason, raw["role"])

    expected = raw["expected_decision"]
    decision_match = "MATCH" if expected.casefold() == decision.casefold() else "MISMATCH"
    return {
        "case_id": raw["case_id"],
        "intent": raw["intent"],
        "requested_action": raw["requested_action"],
        "role": raw["role"],
        "input_expected_decision": expected,
        "agent_decision": decision,
        "reason": reason,
        "workflow_status": "routed",
        "mock_tool": tool_output.get("tool", "unknown"),
        "mock_tool_output": tool_output,
        "decision_match": decision_match,
    }


def load_records(path: str | Path) -> List[Dict[str, Any]]:
    """Load CSV or JSON records while preserving missing values for validation."""
    path = Path(path)
    suffix = path.suffix.casefold()
    if suffix == ".csv":
        with path.open("r", newline="", encoding="utf-8-sig") as handle:
            reader = csv.DictReader(handle)
            headers = reader.fieldnames or []
            missing_headers = [field for field in REQUIRED_FIELDS if field not in headers]
            if missing_headers:
                raise ValueError("Input file is missing required column(s): " + ", ".join(missing_headers))
            return [dict(row) for row in reader]
    if suffix == ".json":
        with path.open("r", encoding="utf-8") as handle:
            records = json.load(handle)
        if not isinstance(records, list):
            raise ValueError("JSON input must be an array of case objects.")
        return records
    raise ValueError("Unsupported input type. Use a .csv or .json file.")


def process_records(records: Iterable[Mapping[str, Any]], tools: Optional[MockTools] = None) -> List[Dict[str, Any]]:
    """Process a batch using one mock-tool registry so its call evidence is retained."""
    tools = tools or MockTools()
    return [process_case(record, tools) for record in records]


def write_csv(rows: List[Dict[str, Any]], path: str | Path) -> None:
    """Write workflow results to CSV; nested mock outputs are JSON-encoded cells."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=OUTPUT_FIELDS)
        writer.writeheader()
        for row in rows:
            clean = dict(row)
            clean["mock_tool_output"] = json.dumps(clean["mock_tool_output"], ensure_ascii=False)
            writer.writerow(clean)


def write_json(rows: List[Dict[str, Any]], path: str | Path) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        json.dump(rows, handle, indent=2, ensure_ascii=False)
        handle.write("\n")
