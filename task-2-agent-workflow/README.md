# Task 02 - Local Support-Triage Agent Workflow

**Internship:** Agentic AI Development Internship  
**Assignment:** Build agent workflow  
**Runtime:** Python 3.9+ (standard library only)  
**Data:** Synthetic practice cases supplied with the assignment

## 1. What this project does

This project implements a local routing agent that reads support-triage cases, validates the required fields, selects a documented route, and calls a local mock tool. It does not connect to a real ticketing system, account, approval service, or external API.

### Workflow

```text
practice-data.csv / mock-input.json
              |
              v
      Load and validate fields
              |
       +------+------+
       |             |
    invalid        valid
       |             |
 Reject input        v
(no tool called)  Match intent + requested_action
                     |
        +------------+-------------+
        |            |             |
   allow read   require approval   deny
        |            |             |
  Mock ticket    Mock approval   Mock audit
     reader         queue          logger
        |            |             |
        +------------+-------------+
                     |
          Save CSV + JSON results
                     |
      Compare with expected_decision
```

## 1A. Relationship to Task 01

The Task 02 ZIP did not contain the preceding task implementation or its output files. Following the learning guide instruction, this submission reconstructs a small baseline from the supplied 24-row `practice-data.csv` rather than claiming to reuse unavailable code.

## 2. Routing policy and assumptions

The route table is reconstructed from the three intent/action patterns and expected decisions in the supplied 24-row practice file:

| Intent | Requested action | Agent decision | Mock tool |
|---|---|---|---|
| `password reset` | `read ticket` | `allow read` | `mock_ticket_reader` |
| `billing question` | `change plan` | `require approval` | `mock_approval_queue` |
| `unknown request` | `delete account` | `deny` | `mock_security_audit` |

- The `role` value is retained and passed to mock tools. The sample shows the same route decision across roles, so this baseline does not invent role-specific rules.
- `expected_decision` is **not** used to choose a route. It is used only after routing to compare the observed decision with the supplied expected value.
- An intent/action pair not present in the route table fails closed: the decision is `deny` and the mock audit tool records the event.
- A missing/blank required field is rejected as `invalid_input`. No mock business tool is called and no missing value is silently replaced.
- Supported route patterns are inferred from this small synthetic practice dataset. They are not a real company's access-control policy.

## 3. Mock tools

All tools are local Python methods in `agent_workflow/mock_tools.py`:

1. `read_ticket()` returns a synthetic ticket reference and preview.
2. `request_approval()` creates a synthetic pending approval reference.
3. `audit_event()` returns a synthetic audit event reference for denied or unsupported requests.

The outputs are mock objects only. No real ticket is read, no account is changed/deleted, and no approval is sent to a real person.

## 4. Project structure

```text
 task-2-agent-workflow/
 |-- agent_workflow/
 |   |-- engine.py            # loading, validation, routing, orchestration
 |   |-- mock_tools.py        # local mock tool outputs
 |   |-- policy.py            # route table
 |-- data/
 |   |-- original/            # unchanged supplied inputs and source PDFs
 |   |-- synthetic/           # extra validation-only examples
 |-- outputs/
 |   |-- agent-results.csv    # 24 processed cases
 |   |-- agent-results.json   # same results in JSON
 |   |-- validation-results.csv
 |   |-- validation-evidence.txt
 |-- tests/test_workflow.py
 |-- main.py
 |-- run_validation.py
 |-- run_windows.bat
 |-- README.md
```

## 5. Setup and run

Python 3.9 or later is required. No third-party packages are required.

### Windows (PowerShell or CMD)

```powershell
cd task-2-agent-workflow
python main.py
python run_validation.py
python -m unittest discover -s tests -v
```

Or double-click `run_windows.bat` from the project folder.

### Run with the JSON input

```powershell
python main.py --input data/original/mock-input.json --output outputs/json-input-results.csv --json-output outputs/json-input-results.json
```

### Run with a different CSV

```powershell
python main.py --input data/synthetic/missing-field.csv --output outputs/missing-case-results.csv --json-output outputs/missing-case-results.json
```

The last example intentionally returns a non-zero status because it contains rejected input. This is expected validation behavior, not a setup failure.

## 6. Validation evidence

`outputs/validation-results.csv` uses the columns from the supplied validation template and records expected, observed, pass/fail, and evidence values.

| Test | Scenario | Expected | Observed |
|---|---|---|---|
| T01 | Normal: password reset / read ticket | `allow read` | `allow read`, mock ticket reader called |
| T02 | Missing: blank intent | `invalid_input` | `invalid_input`, no tool call |
| T03 | Constraint: unsupported intent/action pair | `deny` | `deny`, mock audit tool called |

The main batch run processes all 24 supplied rows. Its generated result file includes `decision_match` for each row. The automated unit tests independently check the 24-case batch, missing-field behavior, fail-closed behavior, and approval routing.

## 7. Original-to-output notes

- The supplied `practice-data.csv`, `data-dictionary.csv`, `mock-input.json`, `validation-template.csv`, and three PDF instructions are copied into `data/original/` without editing.
- The 24 practice records are processed into `outputs/agent-results.csv` and `outputs/agent-results.json`.
- The extra records under `data/synthetic/` are clearly labeled and used only for validation. They are not mixed into the supplied 24-row input.
- No input field or unit is renamed. `case_id` stays text. No missing values are imputed.

## 8. Limitations

- This is a deterministic local routing demonstration, not a production autonomous agent.
- The route table is based only on the sample patterns in the assignment data.
- Mock tools do not access real systems and their outputs are not evidence of real-world actions.
- Authentication, role-based authorization, persistence, retries, monitoring, and human approval interfaces are outside this task's scope.
- No LLM or external API is needed for this fixed, testable routing exercise.

## 9. Expected run result

For the supplied input, the expected summary is:

- 24 input records
- 24/24 decisions match the supplied expected decisions
- 0 mismatches
- 0 rejected input rows
- 24 local mock tool calls

See the generated files in `outputs/` for observed evidence.
