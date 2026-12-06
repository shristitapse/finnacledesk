# Code Generation Plan: Module 3a - Expense Claims Tool

## Steps

### Step 1: Add imports
- [x] Add `import csv` at the top of `finnacle_mcp_server/server.py`
- [x] Add `from pathlib import Path` for file path handling

**Why:** We need csv to read the data file, and Path for clean cross-platform path handling. These are built-in modules, no dependency changes needed.

### Step 2: Create the empty input model
- [x] Add `GetMyExpenseClaimsInput` class after `SearchHandbookInput`
- [x] Make it inherit from `BaseModel` with no fields
- [x] Add docstring: "The checked input of get_my_expense_claims. No fields: the tool takes no arguments."

**Why:** This Pydantic model enforces at the type level that the tool accepts no inputs, so the AI model has no way to specify an employee. Following the pattern of SearchHandbookInput for consistency.

### Step 3: Write the helper function to load claims
- [x] Add `_load_my_expense_claims(asker_id: str) -> list[dict]` function
- [x] Read `data/expense_claims.csv` using `csv.DictReader`
- [x] Filter rows where `row["employee_id"] == asker_id`
- [x] Sort by `expense_date` descending (newest first)
- [x] Return list of claim dictionaries with all CSV fields
- [x] Handle missing file with a clear error message
- [x] Log to stderr using `logger.info()` or `logger.error()`

**Why:** Separating data loading logic from the tool function keeps concerns separated. The helper can be unit tested independently if needed. Using DictReader gives us dictionaries with field names automatically, which we return directly as JSON.

### Step 4: Write the tool function
- [x] Add `@mcp.tool()` decorator
- [x] Define `get_my_expense_claims(ctx: Context) -> str`
- [x] Add comprehensive docstring describing what the tool returns, each field format, that amounts are in rupees, and that it takes no input
- [x] Read asker with `asker_id = getattr(ctx.request_context.meta, "asker_id", None)`
- [x] If asker is None, raise an error: "No asker_id in request context. Cannot retrieve claims without knowing who is asking."
- [x] Log the call with `logger.info("get_my_expense_claims called by %s", asker_id)`
- [x] Call `_load_my_expense_claims(asker_id)`
- [x] Return `json.dumps(claims, ensure_ascii=False)`

**Why:** This follows the exact pattern of search_handbook: read asker from meta, validate it's present, log the call, do the work, return JSON. The docstring is for the AI model that will call this tool in part 3b.

### Step 5: Verify no stdout pollution
- [x] Check that all logging uses `logger` (goes to stderr)
- [x] Check that there are no `print()` statements
- [x] Verify no debug output goes to stdout

**Why:** MCP protocol uses stdout, so any print() breaks the connection. All logging must go to stderr.

### Step 6: Run tests
- [x] Run `uv run pytest tests/test_module3a.py` and verify all pass
- [x] Run `uv run tools_check.py --as E017` and verify only EXP-0033
- [x] Run `uv run tools_check.py --as E012` and verify EXP-0031, EXP-0027 in that order
- [x] Run `uv run check.py` and verify every line passes

**Why:** These are the success criteria. All must pass before the module is complete.
