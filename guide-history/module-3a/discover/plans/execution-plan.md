# Execution Plan: Module 3a - Expense Claims Tool

## Files to Change

### 1. `finnacle_mcp_server/server.py` (modify)
Add the `get_my_expense_claims` tool after the existing `search_handbook` tool. This is the only application file that changes.

**What I'll add:**
- An empty Pydantic input model `GetMyExpenseClaimsInput` with no fields
- A helper function `_load_my_expense_claims(asker_id: str) -> list[dict]` that reads the CSV, filters by employee, sorts by expense_date descending, and returns claim dictionaries
- The `@mcp.tool()` decorated function `get_my_expense_claims(ctx: Context) -> str` that reads the asker from meta, calls the helper, and returns JSON

**Why this structure:**
- Separating the data loading logic into a helper function makes the tool function clean and focused on MCP concerns (reading meta, handling errors, returning JSON)
- The empty Pydantic model enforces no inputs at the type level
- Following the exact pattern of `search_handbook` keeps the codebase consistent

## Tests to Run

### 1. `uv run pytest tests/test_module3a.py`
Runs all 7 locked tests:
- Tool exists and is registered
- E017 sees only their claim (EXP-0033)
- E012 sees only their claims in correct order (EXP-0031, EXP-0027)
- Each claim has all required fields with correct format
- Tool takes no inputs
- Call without asker fails properly
- Unknown employee gets empty list

### 2. `uv run tools_check.py --as E017`
Manual verification that E017 sees only EXP-0033.

### 3. `uv run tools_check.py --as E012`
Manual verification that E012 sees only EXP-0031 and EXP-0027 in that order.

### 4. `uv run check.py`
Project-wide checks (linting, formatting, etc.) to ensure code quality.

## What I Will NOT Do

- **Not changing** `mcp_runtime.py`, `handler.py`, or any other existing files. The MCP infrastructure already works.
- **Not adding** new dependencies. Using only Python's built-in `csv`, `json`, `pathlib`, and `logging`.
- **Not modifying** the locked test file `tests/test_module3a.py`.
- **Not building** any UI or agent logic. Part 3b will add the agent that decides when to call this tool.
- **Not adding** data validation beyond what's needed. The CSV is synthetic course data with a known stable structure.
- **Not implementing** CSV caching or optimization. Reading the file on each call is acceptable for this demo scale.

## Order of Work

1. Write the helper function `_load_my_expense_claims()` that handles CSV reading, filtering, and sorting
2. Write the empty Pydantic model `GetMyExpenseClaimsInput`
3. Write the tool function `get_my_expense_claims()` that integrates the pieces
4. Run all tests and verify success criteria
