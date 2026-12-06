# Requirements Verification Questions: Module 3a

## Question 1: CSV parsing library
Which library should I use to read `data/expense_claims.csv`?

**Options:**
- A. Python's built-in `csv` module
- B. `pandas` (would need to add to pyproject.toml)
- C. Read the file as text and parse manually
- D. Other (please describe)

**Recommended:** A. Use Python's built-in `csv` module because it's already available, the file is simple (comma-separated with headers), and no other module in the codebase uses pandas. This keeps dependencies minimal.

[Answer]: A. Python's built-in `csv` module

---

## Question 2: Error handling for missing CSV file
What should happen if `data/expense_claims.csv` doesn't exist when the tool is called?

**Options:**
- A. Raise an error that stops the tool
- B. Log a warning and return an empty list
- C. Let the FileNotFoundError propagate naturally
- D. Other (please describe)

**Recommended:** A. Raise a clear error because a missing data file means the system is misconfigured. The tool can't work correctly if the file is gone, so failing loudly is safer than silently returning nothing.

[Answer]: A. Raise an error that stops the tool

---

## Question 3: Date field format in CSV
The CSV has `expense_date` as `2026-12-07`. Should I validate or reformat this?

**Options:**
- A. Return dates exactly as they appear in the CSV (already YYYY-MM-DD)
- B. Parse and reformat to ensure YYYY-MM-DD format
- C. Convert to a different format (please specify)
- D. Other (please describe)

**Recommended:** A. Return dates exactly as they are. The CSV already uses YYYY-MM-DD format, the test expects "2026-12-07" as a string, and transforming valid data adds complexity with no benefit.

[Answer]: A. Return dates exactly as they appear in the CSV (already YYYY-MM-DD)

---

## Question 4: Fields to include in the response
The CSV has these columns: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on. Should I include all of them, or only some?

**Options:**
- A. All fields from the CSV
- B. Only the fields the test checks (claim_id, employee_id, expense_date, vendor, category, amount, status, submitted_on)
- C. A subset focused on employee-visible data (exclude decided_by)
- D. Other (please describe)

**Recommended:** A. Include all fields from the CSV. The test checks eight specific fields, so we know those are needed. Including all fields is simpler (no filtering logic) and gives the AI model complete information to answer questions about claims.

[Answer]: A. All fields from the CSV

---

## Question 5: Sort order for "newest first"
The CSV has two date columns: `expense_date` (when the expense happened) and `submitted_on` (when the claim was filed). Which one defines "newest"?

**Options:**
- A. Sort by `submitted_on` descending (most recently submitted first)
- B. Sort by `expense_date` descending (most recent expense first)
- C. Sort by `claim_id` assuming higher IDs are newer
- D. Other (please describe)

**Recommended:** A. Sort by `submitted_on` descending. For an employee checking their claims, "newest" likely means "most recently submitted," since that's the order they'd think about their own paperwork. The test with E012 expects EXP-0031 before EXP-0027, and EXP-0031 was submitted on 2026-12-02 while EXP-0027 was submitted on 2026-11-21, confirming this interpretation.

[Answer]: B. Sort by `expense_date` descending (most recent expense first)

---

## Question 6: Amount field format
The CSV shows amounts as plain numbers (e.g., 4200). Should I format them in the JSON response?

**Options:**
- A. Return as numbers (4200)
- B. Return as strings with formatting ("₹4200" or "4200.00")
- C. Return as numbers but document that they represent rupees
- D. Other (please describe)

**Recommended:** C. Return amounts as numbers (the native CSV format) and state in the tool's description that amounts are in rupees. The test doesn't check amount formatting specifically, and keeping them as numbers lets the AI model do arithmetic if needed.

[Answer]: C. Return as numbers but document that they represent rupees

---

## Assumptions

1. **Path to CSV file:** The tool will read `data/expense_claims.csv` using a path relative to the project folder, the same way `handbook_search.py` likely reads handbook data. The MCP server's `cwd` is set to PROJECT_FOLDER in `mcp_runtime.py`.

2. **Empty result for unknown employee:** An employee ID not in the CSV (like E999) returns an empty list `[]`, not an error. This is confirmed by test_an_unknown_employee_gets_no_claims().

3. **CSV structure is stable:** The CSV has headers and uses standard comma-separated format with no special quoting issues. This is a reasonable assumption given it's provided synthetic data for the course.

4. **No concurrent writes:** We read the CSV on every tool call. Since this is a demo running on a laptop, we don't need to worry about file locking or the CSV changing mid-read.

5. **Tool description length:** Following the search_handbook pattern, the tool description should be comprehensive (2-4 sentences) so the AI model knows exactly what the tool returns and that it takes no input.
