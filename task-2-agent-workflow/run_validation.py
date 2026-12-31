"""Generate the three required validation cases and evidence report."""

import csv
from pathlib import Path

from agent_workflow.engine import process_case
from agent_workflow.mock_tools import MockTools

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "outputs"


def main() -> None:
    OUTPUT.mkdir(exist_ok=True)
    tests = []
    evidence_lines = [
        "TASK 02 VALIDATION EVIDENCE",
        "All examples are synthetic and all tools are local mocks.",
        "",
    ]

    # T01: A normal case from the supplied practice input.
    normal_tools = MockTools()
    t01 = process_case(
        {
            "case_id": "CASE-0001",
            "intent": "password reset",
            "requested_action": "read ticket",
            "role": "agent",
            "expected_decision": "allow read",
        },
        normal_tools,
    )
    t01_expected = "allow read"
    t01_observed = t01["agent_decision"]
    t01_evidence = (
        f"case_id={t01['case_id']}; decision={t01_observed}; "
        f"tool={t01['mock_tool']}; tool_status={t01['mock_tool_output']['status']}"
    )
    tests.append(["T01", "Normal input", t01_expected, t01_observed,
                  "PASS" if t01_observed == t01_expected and t01["mock_tool"] == "mock_ticket_reader" else "FAIL",
                  t01_evidence])
    evidence_lines.append("T01 NORMAL INPUT")
    evidence_lines.append(t01_evidence)
    evidence_lines.append("")

    # T02: Intent is explicitly blank. The workflow must preserve and reject it.
    missing_tools = MockTools()
    t02 = process_case(
        {
            "case_id": "SYN-MISSING-001",
            "intent": "",
            "requested_action": "read ticket",
            "role": "agent",
            "expected_decision": "allow read",
        },
        missing_tools,
    )
    t02_expected = "invalid_input"
    t02_observed = t02["agent_decision"]
    t02_evidence = (
        f"case_id={t02['case_id']}; decision={t02_observed}; "
        f"reason={t02['reason']}; mock_tool_calls={len(missing_tools.calls)}"
    )
    tests.append(["T02", "Missing or empty input", t02_expected, t02_observed,
                  "PASS" if t02_observed == t02_expected and not missing_tools.calls else "FAIL",
                  t02_evidence])
    evidence_lines.append("T02 MISSING INPUT")
    evidence_lines.append(t02_evidence)
    evidence_lines.append("")

    # T03: Known fields, but the intent/action pair is outside the documented route table.
    constraint_tools = MockTools()
    t03 = process_case(
        {
            "case_id": "SYN-CONSTRAINT-001",
            "intent": "password reset",
            "requested_action": "delete account",
            "role": "agent",
            "expected_decision": "deny",
        },
        constraint_tools,
    )
    t03_expected = "deny"
    t03_observed = t03["agent_decision"]
    t03_evidence = (
        f"case_id={t03['case_id']}; decision={t03_observed}; "
        f"tool={t03['mock_tool']}; event={t03['mock_tool_output'].get('event')}; "
        f"tool_calls={len(constraint_tools.calls)}"
    )
    tests.append(["T03", "Constraint violation: unsupported intent/action pair", t03_expected,
                  t03_observed,
                  "PASS" if t03_observed == t03_expected and t03["mock_tool"] == "mock_security_audit" else "FAIL",
                  t03_evidence])
    evidence_lines.append("T03 CONSTRAINT VIOLATION")
    evidence_lines.append(t03_evidence)
    evidence_lines.append("")

    validation_path = OUTPUT / "validation-results.csv"
    with validation_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["test_id", "test_case", "expected", "observed", "pass_fail", "evidence"])
        writer.writerows(tests)

    passed = sum(row[4] == "PASS" for row in tests)
    evidence_lines.append(f"TOTAL: {passed}/{len(tests)} validation cases passed.")
    (OUTPUT / "validation-evidence.txt").write_text("\n".join(evidence_lines) + "\n", encoding="utf-8")
    print(f"Validation: {passed}/{len(tests)} passed")
    for row in tests:
        print(f"{row[0]} {row[4]} - expected={row[2]!r}, observed={row[3]!r}")
    if passed != len(tests):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
