# Module 2: Requirement Verification Questions

## Questions

### Q1: Rule text boundaries
When extracting a rule's text, should it include the rule's own heading line (e.g., "### **FIN-001 Meals**"), or only the content that follows it?

**Options:**
- A) Include the heading in the text field
- B) Exclude the heading from the text field (only the content below it)
- C) Include it in full_content but not in text
- **D) Exclude it from text; full_content is "{rule_id} {title}\n\n{text}" (recommended)**

**Why:** The docstring says `full_content = f"{rule_id} {title}\n\n{text}"`, which suggests the heading is reconstructed, not extracted directly.

[Answer]: D) Exclude it from text; full_content is "{rule_id} {title}\n\n{text}

---

### Q2: Handling whitespace in rule text
Should leading/trailing whitespace be preserved, or should each rule's text be stripped?

**Options:**
- A) Preserve all whitespace exactly as it appears
- **B) Strip leading and trailing whitespace from each rule's text (recommended)**
- C) Normalize all whitespace to single spaces
- D) Other (please describe)

**Why:** The docstring mentions "with spaces trimmed," which suggests stripping.

[Answer]: B) Strip leading and trailing whitespace from each rule's text

---

### Q3: Score clamping
If Chroma returns a cosine distance outside [0, 1] (theoretically possible due to floating-point), should the score be clamped to stay within [0, 1]?

**Options:**
- **A) Yes, clamp to [0, 1] using max(0, min(1, score)) (recommended)**
- B) No, trust Chroma's output without clamping
- C) Raise an error if distance is out of range
- D) Other (please describe)

**Why:** The requirement says "kept between 0 and 1," which suggests defensive programming.

[Answer]: A) Yes, clamp to [0, 1] using max(0, min(1, score)) 

---

### Q4: Rule ID extraction order
When extracting rule IDs from the reply, if a rule ID appears multiple times, should it appear once in the returned list (at its first occurrence), or multiple times?

**Options:**
- **A) Once only, at its first occurrence (recommended)**
- B) Every time it appears
- C) Once, but at its last occurrence
- D) Other (please describe)

**Why:** "In the order the reply first names them" suggests deduplication at first occurrence.

[Answer]: Each ID once, in the order the reply first names it, and only IDs the search returned. Plain Python, no AI call.

---

### Q5: Case sensitivity for rule ID matching
Should rule ID matching in `found_rule_ids()` be case-sensitive?

**Options:**
- **A) Yes, case-sensitive (FIN-001 matches FIN-001 but not fin-001) (recommended)**
- B) No, case-insensitive
- C) Other (please describe)

**Why:** The given RULE_ID pattern `\b[A-Z]+-\d{3}\b` only matches uppercase, so replies should follow that convention.

[Answer]: Yes, an exact match, as the given RULE_ID pattern in handbook_search.py does

---

### Q6: Empty results handling
If no rules are found in the handbook (split_into_rules returns empty list), or if search returns no passages, should the functions raise an error or return an empty list?

**Options:**
- **A) Return empty list and let the caller handle it (recommended)**
- B) Raise a ValueError
- C) Log a warning and return empty list
- D) Other (please describe)

**Why:** The existing code in `handler.py` already checks `if passages:`, so it expects an empty list as a valid result.

[Answer]: Return an empty list only when the search finds nothing. If the index hasn't been built, the given open_collection() raises a clear error asking to run build_index.py, and search() doesn't catch that error, so I see it.

---

## Assumptions

Based on the existing code and tests, I'm assuming:

1. **The handbook structure is stable:** Each rule starts with `### **{RULE_ID} {TITLE}**` and runs until the next `###` heading or end of file.

2. **Chroma distance is cosine:** The collection is created with `{"hnsw:space": "cosine"}`, so `query()` returns cosine distances.

3. **TOP_K is respected:** Even if fewer than TOP_K passages exist, we return what's available (no error).

4. **Passage metadata fields:** Chroma stores `rule_id`, `title`, `text`, and `source` in metadata, and `search()` should return these plus `score`.

5. **No duplicate rule IDs in handbook:** Each rule ID appears exactly once as a heading in the handbook.

6. **found_rule_ids is order-preserving:** The list maintains the order IDs first appear in the reply, among those that the search found.

Please review and provide your answers above where marked `[Answer]:`.
