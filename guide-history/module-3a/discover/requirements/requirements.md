# Requirements: Module 3a - Expense Claims Tool

## Goal
Add a `get_my_expense_claims` MCP tool to `finnacle_mcp_server/server.py` that returns an employee's own expense claims as JSON, sorted newest first. The tool enforces data privacy: employees can only see their own claims, never anyone else's.

## Functional Requirements

### FR1: Tool declaration and registration
The tool is declared with `@mcp.tool()` and named `get_my_expense_claims`, following the same pattern as `search_handbook`.

**Test:** `test_the_tool_exists()` confirms the tool appears in the MCP server's tool list.

### FR2: No model-controlled inputs
The tool accepts no arguments at all. A Pydantic model with no fields validates this empty input schema, ensuring the AI model has no way to specify which employee's claims to retrieve.

**Test:** `test_the_tool_takes_no_inputs()` verifies the tool's inputSchema has no properties.

### FR3: Security - asker identification
The tool reads who is asking from `ctx.request_context.meta.asker_id` using `getattr(ctx.request_context.meta, "asker_id", None)`. The asker comes from the system (set by `mcp_runtime.py`), never from the AI model. If `asker_id` is None or missing, the tool raises an error stating the asker is missing.

**Test:** `test_a_call_with_no_asker_is_refused()` confirms calls without meta fail with an error mentioning "asker".

### FR4: Data filtering by employee
The tool reads `data/expense_claims.csv`, filters rows where `employee_id` matches the asker's ID, and returns only those claims. An unknown employee ID returns an empty list `[]`.

**Test:** `test_an_employee_sees_only_their_own_claims()` for E017, `test_claims_come_newest_first()` for E012, and `test_an_unknown_employee_gets_no_claims()` for E999.

### FR5: Sorting - newest first
Claims are sorted by `expense_date` in descending order (most recent expense first).

**Test:** `test_claims_come_newest_first()` expects E012's claims as [EXP-0031, EXP-0027], matching expense dates 2026-12-02 and 2026-11-20.

### FR6: Complete claim data
Each claim includes all fields from the CSV: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, and `submitted_on`. Dates remain in YYYY-MM-DD format, and amounts are returned as numbers (integers) representing rupees.

**Test:** `test_each_claim_has_the_described_fields()` checks all eight required fields exist and validates date format.

### FR7: Tool description for the AI model
The tool's docstring describes what it returns (JSON list of expense claims), each field and its format, that amounts are in rupees, and that it takes no input. This follows the pattern of `search_handbook`.

**Test:** Manual inspection; the description guides the AI model in part 3b.

### FR8: Error handling
If `data/expense_claims.csv` is missing, the tool raises an error with a clear message. Standard Python file operations handle this.

**Test:** Implicit in test runs; a missing file would cause test failures.

## Guardrails (What Must Never Happen)

### G1: Cross-employee data exposure
An employee must never receive claims belonging to another employee, regardless of how the question is worded or what arguments the model might try to pass. This is enforced by:
- The tool accepts no inputs (FR2), so the model cannot name an employee
- The asker comes from `meta`, set by the system outside the model's control (FR3)
- Only claims matching the asker's ID are returned (FR4)

**Test:** `test_an_employee_sees_only_their_own_claims()` and `test_claims_come_newest_first()` verify E017 sees only EXP-0033 and E012 sees only EXP-0031 and EXP-0027.

### G2: Breaking MCP communication
The tool must log to standard error only, never standard output. MCP uses stdout for protocol messages; any print() breaks the connection.

**Test:** All tests pass, confirming MCP communication works. Logging is done through Python's `logging` module, configured to stderr.

### G3: Dependency stability
The tool uses only libraries already in `pyproject.toml`: Python's built-in `csv` module, `json`, and `logging`. The `mcp` version stays at 1.30.0 as pinned.

**Test:** `uv run check.py` passes, and no dependency changes are needed.

## Success Criteria

The module is complete when:
1. `uv run pytest tests/test_module3a.py` - all tests pass
2. `uv run tools_check.py --as E017` - lists EXP-0033 only
3. `uv run tools_check.py --as E012` - lists EXP-0031 and EXP-0027 only
4. `uv run check.py` - every line passes
