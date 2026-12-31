"""Run the local support-triage agent workflow."""

import argparse
import sys
from pathlib import Path

from agent_workflow.engine import load_records, process_records, write_csv, write_json
from agent_workflow.mock_tools import MockTools


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Run a local support-triage routing agent with synthetic mock tools."
    )
    parser.add_argument(
        "--input",
        default="data/original/practice-data.csv",
        help="Input .csv or .json file (default: supplied practice CSV).",
    )
    parser.add_argument("--output", default="outputs/agent-results.csv", help="CSV output path.")
    parser.add_argument("--json-output", default="outputs/agent-results.json", help="JSON output path.")
    args = parser.parse_args()

    try:
        records = load_records(args.input)
        if not records:
            raise ValueError("Input contains no case records; no rows were silently invented.")
        tools = MockTools()
        results = process_records(records, tools)
        write_csv(results, args.output)
        write_json(results, args.json_output)
    except (OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    matched = sum(row["decision_match"] == "MATCH" for row in results)
    mismatched = sum(row["decision_match"] == "MISMATCH" for row in results)
    rejected = sum(row["workflow_status"] == "rejected_input" for row in results)
    print("\nLOCAL SUPPORT-TRIAGE AGENT RUN")
    print("-" * 34)
    print(f"Input records : {len(results)}")
    print(f"Decision match: {matched}/{len(results)}")
    print(f"Mismatches    : {mismatched}")
    print(f"Rejected input: {rejected}")
    print(f"Mock tool calls: {len(tools.calls)}")
    print(f"CSV output    : {Path(args.output).as_posix()}")
    print(f"JSON output   : {Path(args.json_output).as_posix()}")
    return 0 if mismatched == 0 and rejected == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
