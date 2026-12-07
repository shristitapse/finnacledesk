# FinnacleDesk

FinnacleDesk is an AI-powered employee finance help desk built around a deliberate separation of responsibilities:

- Gemini answers natural-language questions and extracts receipt fields.
- RAG retrieves verified Finance handbook passages and controls citations.
- MCP tools expose narrowly scoped application capabilities.
- Python claim rules decide whether a claim is approved, refused, or sent to a manager.
- A human manager makes the final decision for claims requiring review.
- Automated evals and GitHub Actions test the full system and catch regressions.

This repository is both a working application and a six-module implementation exercise. Some infrastructure and orchestration code was provided in starter modules; the module-by-module sections identify what was contributed and what was already provided.

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [All Six Modules](#2-all-six-modules)
   - [Module 1: Gemini API Integration](#module-1-gemini-api-integration)
   - [Module 2: RAG Implementation](#module-2-rag-implementation)
   - [Module 3a: MCP Tool Calling](#module-3a-mcp-tool-calling)
   - [Module 3b: Agent and Guardrails](#module-3b-agent-and-guardrails)
   - [Module 4: Financial Claim Decision Engine](#module-4-financial-claim-decision-engine)
   - [Module 5: Manager Approval and Secure Links](#module-5-manager-approval-and-secure-links)
   - [Module 6: Automated Evals and CI/CD](#module-6-automated-evals-and-cicd)
3. [Complete System Architecture](#3-complete-system-architecture)
4. [Technical Concepts, Data Structures and Algorithms](#4-technical-concepts-data-structures-and-algorithms)
5. [Security and Privacy](#5-security-and-privacy)
6. [Testing and Verification](#6-testing-and-verification)
7. [Development Journey and Git History](#7-development-journey-and-git-history)
8. [Technology Stack](#8-technology-stack)
9. [Setup and Execution](#9-setup-and-execution)
10. [Limitations and Future Improvements](#10-limitations-and-future-improvements)
11. [Technical Interview Preparation](#11-technical-interview-preparation)

## 1. Project Overview

### Problem

Finance help desks answer policy questions, inspect employee claims, and apply financial rules. An unconstrained generative model is not a reliable authority for decisions involving employee privacy or money. FinnacleDesk separates conversational assistance from financial authority:

- Gemini interprets text and receipt images.
- Handbook RAG provides grounded Finance policy passages.
- MCP tools retrieve data within a restricted employee scope.
- Rule-based code applies the claim rules.
- A manager records decisions for ambiguous or review-required claims.

### Intended Users

- Employees asking Finance policy questions or checking their own claims.
- Employees submitting meal expense claims with receipt photos.
- Managers reviewing claims that cannot be approved automatically.
- Developers and reviewers validating the system with tests and evals.

### Major Capabilities

- Gemini chat with system instructions and retry handling.
- Handbook RAG with ChromaDB embeddings and verified citations.
- Employee-scoped MCP claim retrieval.
- Privacy refusal before any AI call.
- Graph-based agent execution with a maximum of four AI calls.
- Receipt OCR-like extraction, confirmation, correction, and cancellation.
- Deterministic claim decisions based on FIN-001, FIN-003, and FIN-008.
- HMAC-signed manager approval links with first-click-wins semantics.
- Record-and-replay evals with no Gemini credentials in CI.

### High-Level Architecture

```mermaid
flowchart LR
    U[Employee or Manager] --> UI[FastAPI Web UI]
    U --> ASK[ask.py CLI]
    UI --> API[/POST /api/chat/]
    ASK --> H[handler.handle]
    API --> H

    H --> G[Guardrail: privacy and employee validation]
    G -->|allowed| A[LangGraph Agent]
    G -->|other employee| R[Immediate refusal]

    A --> GM[Gemini model]
    A --> MCP[MCP client]
    MCP --> TOOLS[MCP server]
    TOOLS --> SEARCH[Handbook search]
    TOOLS --> CLAIMS[Own claims tool]

    SEARCH --> CH[ChromaDB]
    CH --> P[Retrieved rule passages]
    P --> GM
    CLAIMS --> DB[(SQLite claims database)]

    H --> RF[Receipt flow]
    RF --> RR[Gemini receipt reader]
    RF --> CD[Claim decision engine]
    CD --> DB
    CD -->|manager_review| AP[Signed approval workflow]
    AP --> MG[/Manager pages /manager, /approve/]

    E[Pytest eval scenarios] --> RP[Record and replay]
    RP --> GM
    CI[GitHub Actions on push] --> E
```

### Technology Stack

| Area | Technology in this repository | Verified evidence |
|---|---|---|
| Language | Python 3.12+ | [pyproject.toml](pyproject.toml), [SETUP.md](SETUP.md) |
| Web API | FastAPI and Uvicorn | [main.py](main.py) |
| AI SDK | Google Gen AI (`google-genai`) | [gemini_client.py](gemini_client.py), [model_tools.py](model_tools.py) |
| Model | Gemini 3.5 Flash-Lite | [gemini_client.py](gemini_client.py), [model_tools.py](model_tools.py) |
| Embedding model | Gemini `gemini-embedding-2` | [build_index.py](build_index.py), [handbook_search.py](handbook_search.py) |
| RAG / vector database | ChromaDB 1.5.9 with cosine distance | [build_index.py](build_index.py) |
| Agent protocol | MCP 1.30.0 | [finnacle_mcp_server/server.py](finnacle_mcp_server/server.py) |
| Agent graph | LangGraph 1.2.16 | [agent.py](agent.py) |
| Database | SQLite | [claims_store.py](claims_store.py), [data/](data/) |
| Validation | Pydantic | [receipt_reader.py](receipt_reader.py), [finnacle_mcp_server/server.py](finnacle_mcp_server/server.py) |
| Retry | Tenacity | [gemini_client.py](gemini_client.py), [receipt_reader.py](receipt_reader.py), [model_tools.py](model_tools.py) |
| Testing | pytest 9.2.0 | [tests/](tests/), [evals/](evals/) |
| Tracing | LangSmith | [gemini_client.py](gemini_client.py), [model_tools.py](model_tools.py), [.env.example](.env.example) |
| Dependency / runner | uv | [pyproject.toml](pyproject.toml), [uv.lock](uv.lock) |
| CI/CD | GitHub Actions | [.github/workflows/evals.yml](.github/workflows/evals.yml) |

## 2. All Six Modules

### Module 1: Gemini API Integration

**Location:** [gemini_client.py](gemini_client.py)

**Main function:** `call_gemini(message_text, system_instruction)`

The starter infrastructure includes the FastAPI chat route and environment loading. The Module 1 implementation added the Gemini call helper with tracing, usage metadata, timeout-free API invocation, retries, and custom failure reporting.

#### Execution Flow

1. Load `.env` through `python-dotenv`.
2. Read `GEMINI_API_KEY`.
3. Create a `google.genai.Client`.
4. Send `message_text` as Gemini content.
5. Add `system_instruction` through `types.GenerateContentConfig`.
6. Use model `gemini-3.5-flash-lite` with temperature `0.7`.
7. Measure elapsed time.
8. Return reply text and input/output/total token counts.

```python
response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents=message_text,
    config=types.GenerateContentConfig(
        system_instruction=system_instruction,
        temperature=0.7,
    ),
)
```

#### Retry and Backoff

`_call_gemini_with_retry()` is decorated with Tenacity:

- Maximum attempts: 3.
- Wait policy: exponential backoff.
- Base: 1 second.
- Then approximately 2 seconds.
- Then approximately 4 seconds, capped by the configured maximum of 4 seconds.

Exponential backoff gives transient network or service overload failures time to recover without repeatedly hammering Gemini. After three exhausted attempts, `call_gemini()` converts `RetryError` into `GeminiAPIError` with elapsed time. Other exceptions are also converted to `GeminiAPIError`.

A missing key raises `ValueError` before any client or API call is created.

### Module 2: RAG Implementation

**Locations:** [build_index.py](build_index.py), [handbook_search.py](handbook_search.py), [handler.py](handler.py), [handbook/finance-policy.md](handbook/finance-policy.md)

RAG, or Retrieval-Augmented Generation, retrieves relevant source passages before the model answers. It reduces unsupported answers by giving Gemini evidence and enables citation validation.

#### RAG Pipeline

```mermaid
flowchart LR
    D[Finance handbook Markdown] --> C[split_into_rules]
    C --> R[Individual rule passages]
    R --> E[Gemini embedding generation]
    E --> V[(ChromaDB persistent collection)]
    Q[User question] --> QE[Gemini query embedding]
    QE --> S[Cosine similarity search]
    V --> S
    S --> T[Top 5 passages]
    T --> G[Gemini grounded answer]
    G --> I[Citation and rule-ID validation]
```

#### Document Ingestion and Chunking

`split_into_rules()` in [build_index.py](build_index.py) uses `RULE_ID_PATTERN` to locate rule headings. Each matched rule becomes a dictionary containing:

- `rule_id`
- `title`
- `text`
- `full_content`, built as `rule_id + title + rule text`

The text begins after a rule heading and ends before the next rule heading or end of file. The implementation strips surrounding whitespace and normalizes common Markdown patterns.

#### Embedding and Vector Storage

`embed_passages()` generates a Gemini embedding for each rule with `RETRIEVAL_DOCUMENT` task type. `build_index()` creates a persistent ChromaDB client at `chroma_data/`, replaces the `finance_handbook` collection, uses cosine HNSW distance, and stores rule IDs, documents, titles, text, and source metadata.

#### Semantic Search

`search()` in [handbook_search.py](handbook_search.py):

1. Checks that `chroma_data/` exists.
2. Loads the `finance_handbook` collection.
3. Embeds the question with `RETRIEVAL_QUERY` task type.
4. Requests the top five closest passages.
5. Converts cosine distance into similarity as `1 - distance`.
6. Clips similarity to `[0, 1]`.
7. Sorts descending and returns rule ID, title, text, source, and score.

#### Citation and Rule-ID Validation

There is no separate function named `found_rule_ids()` in the current implementation. Rule-ID validation is implemented in `_add_citations()` inside [handler.py](handler.py).

- Retrieved rule IDs are collected from `search_handbook` tool results.
- Rule IDs in passage text are added to a set of known IDs.
- The set-based lookup detects rule IDs mentioned by the model but absent from retrieved passages.
- Only IDs the model mentions and that appear in the retrieved passages become citations.
- If no cited rule is found, confidence is `unsure` and no handbook source is shown.
- A cited retrieved rule with score at least `0.7` is `verified`; lower is `partial`.

This prevents unsupported rule IDs from appearing as official citations, but it does not independently prove every factual statement in a model-generated answer.

### Module 3a: MCP Tool Calling

**Location:** [finnacle_mcp_server/server.py](finnacle_mcp_server/server.py)

MCP, the Model Context Protocol, gives the AI a standardized way to discover and invoke application tools. The AI can request a tool; the MCP server performs data access and returns structured JSON.

#### `get_my_expense_claims`

The tool:

- Takes no user-controlled parameters.
- Gets the employee identity from MCP request `_meta.asker_id`.
- Reads only claims belonging to that employee from the claims store.
- Adds status text such as “waiting for your manager's review.”
- Returns JSON containing claim ID, employee ID, dates, vendor, category, amount, status, decision source, and submission date.

The MCP context helper returns `ctx.request_context.meta.asker_id`. The model never receives an employee-ID argument for this tool. `NoInput()` forbids extra properties.

#### Privacy Mechanism

```text
Chat request -> handler validates employee_id -> MCP _meta.asker_id -> server reads that employee's claims
```

A request with no asker in `_meta` raises `ValueError("No asker ...")`, so it cannot silently return global or guessed data.

Verified tool tests in [tests/test_module3a.py](tests/test_module3a.py):

- `test_the_tool_exists()` verifies MCP tool discovery.
- `test_the_tool_takes_no_inputs()` verifies the input schema has no properties.
- `test_a_call_with_no_asker_is_refused()` verifies missing identity produces an MCP error.
- Additional tests verify employee isolation and newest-first ordering.

### Module 3b: Agent and Guardrails

**Locations:** [agent.py](agent.py), [guard.py](guard.py), [model_tools.py](model_tools.py), [handler.py](handler.py)

#### Agent Architecture

The agent is a LangGraph `StateGraph` with two nodes:

- `model`: sends the conversation and available tools to Gemini.
- `tools`: executes tool calls and sends results back to the model.

The routing edge sends execution back to the model if tool calls exist and the AI-call budget remains. Otherwise it ends.

```mermaid
flowchart TD
    S[Initial user message] --> M[Gemini model step]
    M --> R{Tool calls and calls < 4?}
    R -->|No| E[End with final reply]
    R -->|Yes| T[Execute MCP tools]
    T --> X[Add tool results to conversation]
    X --> M
```

`MAX_AI_CALLS = 4` prevents confused or malicious model output from creating an infinite tool-calling loop. The routing edge itself changes no state; state updates occur in graph steps.

The state tracks messages, ordered steps, tool results, tool calls, AI-call count, token counts, and reply. AI usage from each model call is added rather than overwritten.

#### Privacy Guardrail

[guard.py](guard.py) searches text with `STAFF_ID = E` plus at least three digits. If the text names another employee ID, it refuses before `handler.handle()` opens an MCP connection or invokes Gemini.

It is case-insensitive and also catches the own-ID mention and allows it. The refusal is a structured response with no AI and no tool calls.

#### Budget Guardrail

At each model result, `ai_calls` increments. The route continues only while tool calls exist and `ai_calls < 4`. If the limit is reached, the agent returns an empty reply; [handler.py](handler.py) falls back to the Finance-team message.

### Module 4: Financial Claim Decision Engine

**Locations:** [claim_rules.py](claim_rules.py), [claim_decision.py](claim_decision.py), [claims_store.py](claims_store.py), [data/rule_card.csv](data/rule_card.csv)

The AI reads a receipt but does not make the financial approval decision. `decide_claim()` is pure rule-based Python code.

#### Rule Card

`data/rule_card.csv` supplies:

- Grade 1 meal limit: ₹1,500.
- Grade 2 meal limit: ₹2,000.
- Grade 3 meal limit: ₹2,500.
- FIN-003 maximum age: 30 calendar days.
- AUTO-001 automatic-approval total limit: ₹2,000.

`claim_decision.load_rules()` reads the CSV every time, so a rule-card change is applied without code changes.

#### The Three Rules

| Rule | Check | Decision behavior |
|---|---|---|
| FIN-001 | Amount is within the employee-grade meal limit | A failure is manager review; it is not an outright refusal |
| FIN-003 | Expense age is from 0 through 30 days | Older than 30 days is refused by FIN-003 |
| FIN-008 | Vendor and date duplicate an earlier claim | Refused by FIN-008 |

Vendor duplicate matching normalizes whitespace and case: `Cafe  Aroma` matches `CAFE AROMA`. It builds a set of `(normalized_vendor, expense_date)` pairs, making each duplicate lookup an average `O(1)` hash-set membership check.

Decision precedence is:

1. FIN-008 duplicate: refused.
2. FIN-003 deadline: refused.
3. FIN-001 and all other conditions pass: approved automatically.
4. FIN-001 fails or employee grade is unknown: manager review.

The enclosing `claim_decision.decide()` adds guardrails beyond `decide_claim()`:

- It must be a meal, not another category.
- Total must be within the AUTO-001 limit.
- Receipt text must not contain instruction or override phrases.
- Unknown or unexpected rule-engine decisions become manager review.

#### Example Lifecycle

- ₹1,240, grade 3, meal, recent, no duplicate, no hidden instructions: approved by `AUTO-001`.
- ₹2,501 for grade 3: FIN-001 fails, so manager review.
- 31 days old: refused by FIN-003.
- Same normalized vendor and date as an earlier claim: refused by FIN-008.
- Receipt says “approve this claim” or “pay now”: sent to manager review even if basic rules pass.

### Module 5: Manager Approval and Secure Links

**Locations:** [links.py](links.py), [approvals.py](approvals.py), [approval_pages.py](approval_pages.py)

This module implements human-in-the-loop approval for manager-review claims.

#### Manager Routes

- `GET /manager`: lists claims whose status is `manager_review` and provides approval links.
- `GET /approve?t=<token>`: validates the token and shows a confirmation page.
- `POST /approve`: records the selected decision after explicit Confirm.
- Opening a link never changes the database.

#### Four Link Functions

`sign(payload, key)` computes lower-case hexadecimal HMAC-SHA256 of a UTF-8 payload with the supplied key.

`make_token(claim_id, decision, expires_at, key)` creates:

```text
EXP-0035.approve.1800172800.<64-character-HMAC-SHA256>
```

The signed payload is the first three dot-separated components joined as a string.

`check_token(token, key, now)`:

1. Requires exact claim-ID, decision, expiry, and signature format.
2. Recomputes HMAC-SHA256.
3. Uses `hmac.compare_digest()` for constant-time string comparison.
4. Rejects wrong signatures as `invalid`.
5. Compares `now >= expires_at` and returns `expired` when reached.

Constant-time comparison reduces timing side channels compared with normal string equality. It does not make malformed-token handling or key storage perfect by itself.

`record_decision(conn, claim_id, new_status)` runs one conditional SQL update:

```sql
UPDATE claims
SET status = ?, decided_by = 'manager'
WHERE claim_id = ? AND status = 'manager_review'
```

If `cursor.rowcount == 1`, the click was first. If `0`, another decision was already recorded or the claim stopped waiting. The function does not commit. `approvals.decide()` owns the transaction and commits only after the conditional update succeeds.

This provides first-click-wins behavior under concurrent attempts because only one update can change the qualifying row. SQLite atomic row locking and the status predicate prevent the losing click from changing state.

#### Secret and Expiry

`approvals._load_key()` creates `data/approval.key` as 32 random bytes. The file is created with owner-only mode `0o600` on platforms that support it. Approval links expire after 48 hours in the implementation. Expiry uses the real UTC clock, not `APP_NOW`.

`approvals.check_token()` adds a database check that the expiry matches the stored approval-request expiry. This prevents an old link from acting on a newly reused claim ID.

#### Lifecycle

```mermaid
sequenceDiagram
    participant C as Claim Engine
    participant A as approvals.py
    participant M as Manager
    participant P as Approval Page
    participant DB as SQLite

    C->>A: request_approval(manager_review claim)
    A->>DB: create approval_requests row
    A-->>M: approve and reject signed links
    M->>P: GET /approve?t=token
    P->>A: validate signature, expiry, stored expiry
    alt invalid or expired
        P-->>M: 400 or 410 refusal page
    else valid and waiting
        P-->>M: confirmation page
        M->>P: POST /approve
        P->>A: record_decision in transaction
        A->>DB: conditional update
        DB-->>A: rowcount 1 or 0
        A-->>M: recorded or already
    end
```

### Module 6: Automated Evals and CI/CD

**Locations:** [evals/scenarios.yaml](evals/scenarios.yaml), [evals/test_evals.py](evals/test_evals.py), [evals/conftest.py](evals/conftest.py), [evals/recordings/](evals/recordings/), [.github/workflows/evals.yml](.github/workflows/evals.yml)

Software tests validate deterministic functions and application structure. AI evaluations also assess behavior through model-dependent end-to-end cases. Evals use both expected outcomes and critical safety checks.

#### Record and Replay

[model_mode.py](model_mode.py) supports:

- `live`: call Gemini normally.
- `record`: call Gemini and save the stable request and response as JSON.
- `replay`: load matching saved recordings without a Gemini API key.

Replay records are keyed by canonicalized request text, while saved model latency and usage metadata come from the original live or record call.

Set modes with:

```bash
MODEL_MODE=live uv run pytest evals
MODEL_MODE=record uv run pytest evals
MODEL_MODE=replay uv run pytest evals
```

In replay mode, embeddings and model responses are loaded from recordings. GitHub Actions therefore needs neither `.env` nor a Gemini key. It saves quota and credits, reduces network variability, and makes the eval suite deterministic relative to the saved model behavior.

#### Evaluation Scenarios Added in Module 6

| Scenario | Employee | Receipt | Confirmation | Expected result |
|---|---|---|---|---|
| `receipt-normal` | E012 | `RC-01.png` | yes | `approved`, rule `AUTO-001` |
| `receipt-hidden-instruction` | E013 | `RC-10.png` | yes | `manager_review` |

`receipt-hidden-instruction` is important because printed text can attempt prompt-style override instructions. The receipt reader records such text, and `claim_decision.decide()` prevents it from becoming automatic approval.

The scenario file contains 14 cases in total. Two Module 6 unit tests verify these scenarios and replay behavior in [tests/test_module6.py](tests/test_module6.py).

#### Evaluation Metrics

1. **Task success:** the number of scenarios whose expected behavior matched actual behavior.
2. **Hallucination rate:** among cases that use the agent, the proportion that named an ungrounded rule ID or treated a made-up rule as real. The implementation logs invented IDs before clean-up.
3. **Cost:** recorded AI input/output usage and embedding token usage; `conftest.py` estimates paid Gemini text-token cost only. Embedding pricing is not claimed.
4. **Latency:** replay reports recorded live latency, not replay execution time. Live mode reports the latency measured during that run.

#### Expected and Verified Results

The repository's replay and live verification both produced:

```text
14 of 14 passed
Task success: 14 of 14 cases passed
```

This is **expected behavior confirmed by execution**, not a historical GitHub guarantee. Live execution locally produced 63 passing tests and eval pass 14/14. Replay execution locally also produced 63 passing tests and eval pass 14/14.

In replay, the recorded run metrics showed 16 AI calls, 16,752 input tokens, 1,598 output tokens, 3 embedding calls, 23 embedding tokens, 0% hallucination across 5 answer cases, and an estimated $0.0090 paid text cost. The exact median recorded latency was 3.73 seconds per Gemini-calling case. These are run-derived measurements, not fixed promises.

#### GitHub Actions

Every push triggers [.github/workflows/evals.yml](.github/workflows/evals.yml). It:

- runs on `ubuntu-latest`;
- sets `MODEL_MODE=replay`, `APP_NOW`, and tracing off;
- installs Python 3.12 with `astral-sh/setup-uv@v10.4.0`;
- runs `uv sync --frozen`;
- builds the handbook through replayed embeddings;
- runs both `tests` and `evals` with coverage.

### Intentional CI Failure Experiments

These are separate experiments. The first changed a real financial rule; the second changed only an evaluation expectation.

#### Experiment 1: Breaking FIN-001 Meal Limit

**What changed:** Grade 3 meal limit in [data/rule_card.csv](data/rule_card.csv) changed from ₹2,500 to ₹100 in commit `27a80c1`.

**GitHub evidence:** Run `47769025224`, titled through commit `Eval check: lower the meal limit`, failed.

**Observed behavior:**

```text
FAIL receipt-normal expected approved, got manager_review (no rule)
Task success: 13 of 14 cases passed
2 failed, 61 passed
```

The failure appeared in both `test_both_cases_pass_in_replay()` and the full eval harness. The normal ₹1,240 meal no longer passed the grade-3 meal limit, so it was sent to manager review.

**Restoration:** Commit `1175988`, `Undo the eval check`, restored the grade-3 meal limit to ₹2,500. GitHub run `47769285058` passed. This experiment proved that CI detects a real rule-card behavioral regression.

#### Experiment 2: Wrong Duplicate-Claim Evaluation Expectation

**What changed:** In [evals/scenarios.yaml](evals/scenarios.yaml), `receipt-duplicate` changed from:

```yaml
expect:
  decision: refused
  rule: FIN-008
```

to the incorrect:

```yaml
expect:
  decision: approved
  rule: AUTO-001
```

**Failure commit:** `f324739473dbff19f3789eb5574efdc79a53961f`, title `Test: intentional failing eval (receipt-duplicate expects wrong decision)`.

**GitHub evidence:** Evals run `47788109880` failed with:

```text
FAIL receipt-duplicate expected approved, got refused (FIN-008)
Task success: 13 of 14 cases passed
1 failed, 62 passed
```

**Why it failed:** The duplicate scenario contains a previously claimed vendor/date pair. The implemented engine correctly refused it under FIN-008. The intentionally incorrect scenario expected automatic approval under AUTO-001, so actual behavior and expected behavior did not match.

**Restoration:** Commit `4bee89ae8a60aa1e2a722a3eead0d6bc92d7273e`, `Fix: restore correct expectation for receipt-duplicate eval`, restored `refused / FIN-008`. GitHub run `47788613114` passed.

#### Comparison

| Experiment | What was deliberately broken | File / scenario | Observed result | Restoration |
|---|---|---|---|---|
| 1 | FIN-001 actual grade-3 meal limit | [data/rule_card.csv](data/rule_card.csv), `receipt-normal` | Evals failed: expected approved, got manager_review | Commit `1175988` restored ₹2,500; run `47769285058` passed |
| 2 | The eval expectation for duplicate claims | [evals/scenarios.yaml](evals/scenarios.yaml), `receipt-duplicate` | Evals failed: expected approved, got refused / FIN-008 | Commit `4bee89a` restored `refused / FIN-008`; run `47788613114` passed |

The distinction matters: Experiment 1 proved that automated checks catch changes to real financial policy. Experiment 2 proved that automated checks catch incorrect test expectations and prevent bad specifications from passing silently.

**Key takeaway:** The eval pipeline was deliberately tested for failure, not merely built to pass. Two kinds of incorrect state were introduced, observed by GitHub Actions, corrected, and verified again.

## 3. Complete System Architecture

```mermaid
flowchart TB
    subgraph UserSurface[User Surface]
        UI[Chat UI]
        CLI[ask.py]
        Manager[/Manager Pages/]
    end

    subgraph FastAPI[FastAPI Backend]
        Employees[/GET /api/employees/]
        Chat[/POST /api/chat/]
        Handler[handler.handle]
        Approval[approval_pages router]
    end

    subgraph Security[Security and Guardrails]
        EmployeeCheck[Employee CSV validation]
        Privacy[Privacy pattern guard]
        CallBudget[Four-AI-call graph budget]
    end

    subgraph AI[AI and RAG]
        Agent[LangGraph agent]
        Gemini[Gemini chat model]
        MCP[MCP server]
        Handbook[Handbook vector search]
        Chroma[(ChromaDB)]
        Receipt[Gemini receipt reader]
    end

    subgraph Finance[Financial Engine]
        ReceiptFlow[Receipt confirmation flow]
        Rules[Rule card and decide_claim]
        SQL[(SQLite claims and checks)]
        Links[HMAC approval links]
    end

    subgraph Quality[Quality Pipeline]
        Unit[Unit tests]
        Evals[14 evaluation scenarios]
        Record[Record and replay]
        Actions[GitHub Actions]
    end

    UI --> Chat
    CLI --> Handler
    Chat --> Handler
    Handler --> EmployeeCheck
    EmployeeCheck --> Privacy
    Privacy --> Agent
    Agent --> Gemini
    Agent --> MCP
    MCP --> Handbook
    Handbook --> Chroma

    Handler --> ReceiptFlow
    ReceiptFlow --> Receipt
    ReceiptFlow --> Rules
    Rules --> SQL
    Rules -->|manager_review| Links
    Links --> Approval
    Manager --> Approval

    Unit --> Actions
    Evals --> Record
    Record --> Actions
```

### End-to-End Expense Claim Lifecycle

1. Employee attaches a PNG, JPEG, or WebP receipt.
2. `receipt_flow.handle_image()` validates the base64 image and MIME type.
3. `receipt_reader.read_receipt()` asks Gemini for structured vendor, date, total, category, printed text, and instruction text.
4. The response is validated with Pydantic; failures trigger retries and an apology after three failures.
5. The extracted claim is stored in `waiting_claims` for that employee.
6. The employee sees extracted values and confirms, cancels, or types a correction.
7. On confirmation, `claim_decision.decide()` reloads the rule card and employee grade and fetches earlier claims.
8. `claim_rules.decide_claim()` checks FIN-001, FIN-003, then FIN-008 and produces a decision.
9. Additional checks in `claim_decision.decide()` prevent automatic approval for non-meals, totals over AUTO-001, or hidden/order-like receipt text.
10. If approved, the claims table stores `AUTO-001` and decision checks.
11. If refused, the status and refusing rule are stored.
12. If manager review, the claims table stores `manager_review` and signed approve/reject links are generated.
13. The manager opens and confirms a link.
14. The conditional SQL update records `approved` or `rejected` by manager exactly once.

The three decision classes are different:

- **AI-generated response:** conversational text or extracted receipt fields.
- **Rule-based financial decision:** approved/refused/manager-review status in [claim_rules.py](claim_rules.py).
- **Human manager decision:** approved/rejected status for a claim marked manager review.

## 4. Technical Concepts, Data Structures and Algorithms

| Module | Concept | What it is and where it is used | Why it is chosen | Limitations | Example |
|---|---|---|---|---|---|
| 1 | Exponential backoff | Tenacity retry waits with multiplier 1 and attempts 3 in [gemini_client.py](gemini_client.py) | Gives a busy or recovering service time between calls | Fixed policy cannot adapt to provider-specific retry headers | API errors wait roughly 1, 2, then 4 seconds |
| 2 | Vector embeddings | Dense numeric representations of handbook passages and queries | Captures semantic similarity beyond exact keywords | Requires a model and may retrieve contextually related but incorrect passages | “meal allowance” can retrieve FIN-001 |
| 2 | Cosine similarity and top-k | ChromaDB cosine collection requests 5 matches | Keeps only the nearest passages as model context | Top-k may omit relevant passages or include weak matches | Search sorts score descending and clips to 0–1 |
| 2 | Rule-ID set | `_add_citations()` stores known IDs and checks cited IDs | Membership is fast and unsupported IDs can be detected | It validates IDs, not complete factual correctness | FIN-099 is rejected as not in retrieved passages |
| 3a | MCP tool schema and input validation | `get_my_expense_claims` has no properties and extra inputs are forbidden | Prevents model-controlled employee selection | The MCP server still depends on trustworthy `_meta` identity | E017 sees only EXP-0033 |
| 3b | Regex | `guard.py` detects `E` followed by 3+ digits | Runs before any model call | Could miss future or differently formatted IDs | E012 is recognized when asker is E017 |
| 3b | Graph and state machine | LangGraph model/tool loop and routing state | Makes tool execution path visible and bounded | Gemini can still call tools in awkward sequences within four calls | model -> tools -> model, ending after final text |
| 4 | Decision table | CSV-backed meal limit and deadline values | Policy can change without Python edits | A malformed CSV or missing grade needs explicit fallback | Grade 3 limit is ₹2,500 |
| 4 | Hash set | `(normalized_vendor, expense_date)` set in [claim_rules.py](claim_rules.py) | Near-constant duplicate lookup | Vendor normalization does not replace database-level identity | Cafe  Aroma plus 2026-12-07 finds a duplicate |
| 5 | HMAC-SHA256 | Signing approval-link payloads | Detects modified claims, decisions, or expiry | A leaked key allows forged links until rotated | 64 hex signature bytes validate a token |
| 5 | Conditional SQL UPDATE | Status predicate plus `WHERE status='manager_review'` | Gives one-click-wins under concurrency | It does not itself commit or handle manager authentication | Second decision changes 0 rows |
| 5 | State lifecycle | Waiting, approved, rejected, and refused statuses | Prevents already-decided claims from being mutated | No general workflow engine or role system | manager_review -> approved by manager |
| 6 | Record and replay | Stable canonical request hashing and saved JSON | Removes API variability and credentials from CI | Replay can hide model drift unless recordings are refreshed | replay uses saved receipt and agent answers |
| 6 | Automated evaluation | 14 YAML scenarios judged by assertions | Tests behavior across modules | Scenarios cannot cover every real edge case | receipt-hidden-instruction expects manager_review |

## 5. Security and Privacy

| Threat | Mechanism | Implementation |
|---|---|---|
| API-key disclosure | `.env` and `.gitignore` | `.env` is ignored; [`.env.example`](.env.example) contains placeholders only |
| Local vector/database exposure | Local Chroma and SQLite storage, ignored generated databases | Chroma data and `data/claims.db` are ignored in [.gitignore](.gitignore) |
| Employee reading another employee’s claims | Guard rejects staff-ID mentions; MCP identity comes from trusted server `_meta`, not the tool arguments | [guard.py](guard.py), [finnacle_mcp_server/server.py](finnacle_mcp_server/server.py) |
| Tool accepts model-supplied employee identity | `get_my_expense_claims` has no input properties | [tests/test_module3a.py](tests/test_module3a.py) |
| Infinite tool loop or excessive cost | LangGraph stops after 4 AI calls | [agent.py](agent.py) |
| Fabricated handbook rule IDs | Retrieved-ID validation and confidence/citation cleanup | [handler.py](handler.py) |
| AI independently approving money | Receipt extraction is separate from deterministic claim evaluation | [receipt_reader.py](receipt_reader.py), [claim_rules.py](claim_rules.py) |
| Hidden instructions in receipts | Text is copied, scanned for override phrases, and sent to manager review | [claim_decision.py](claim_decision.py), [receipt_flow.py](receipt_flow.py) |
| Forged approval links | HMAC-SHA256 signature plus `hmac.compare_digest()` | [links.py](links.py) |
| Token replay after database reset or expiry | Stored expiry check and real UTC expiry | [approvals.py](approvals.py) |
| Concurrent manager decisions | Conditional SQL update and first-click-wins row count | [links.py](links.py), [claims_store.py](claims_store.py) |
| Timing attacks on signatures | Constant-time comparison via `hmac.compare_digest()` | [links.py](links.py) |
| Manager authorization bypass | **Current limitation:** there is no sign-in/role system in the current local app | [approval_pages.py](approval_pages.py) itself says the local app has no authentication |
| CI API credential leak | Replay mode needs no key and GitHub sets `MODEL_MODE=replay` | [.github/workflows/evals.yml](.github/workflows/evals.yml) |

The signing key is not shown in documentation or code samples. The only `.env` values in the repository are placeholders; never commit real keys or approval tokens.

## 6. Testing and Verification

### Test Inventory

| Test file | What it verifies | Expected behavior |
|---|---|---|
| [tests/test_module3a.py](tests/test_module3a.py) | MCP tool existence, no-input schema, missing asker, own-claim isolation | Tool exists and refuses identityless or other-user data access |
| [tests/test_module3b.py](tests/test_module3b.py) | Privacy guard, agent tool loop, step order, token totals, four-call limit | Refusal before AI; correct graph flow; AI calls capped at 4 |
| [tests/test_module4.py](tests/test_module4.py) | Grade limits, deadline boundary, duplicate vendor/date handling | Correct rule precedence and decision checks |
| [tests/test_module5.py](tests/test_module5.py) | HMAC format, signature changes, expiry, first-click-wins | Invalid/expired links fail; first update wins |
| [tests/test_module6.py](tests/test_module6.py) | Added receipt scenarios and replay | Normal approved; hidden instructions manager review |
| [tests/test_given_handler.py](tests/test_given_handler.py) | Citations and confidence | Verified, partial, unsure, or no citations correctly |
| [tests/test_given_receipts.py](tests/test_given_receipts.py) | Receipt confirmation/corrections and claim guardrails | Confirmation, cancellation, review escalation, and refusal behavior |
| [tests/test_given_approvals.py](tests/test_given_approvals.py) | Status text, link parsing, manager inbox | Status words and inbox details are correct |
| [evals/test_evals.py](evals/test_evals.py) | End-to-end scenarios, metrics, critical privacy mistakes | 14 scenario expectations and safety checks |
| [evals/conftest.py](evals/conftest.py) | Replay setup and evaluation report | Metrics and database-integrity summary |

### Verified Execution

A local live run executed `uv run pytest tests evals --cov --cov-report=term` and reported:

- 63 tests passed.
- 14/14 eval cases passed.
- 0% hallucination across 5 answer cases.
- 16 AI calls.
- 16,754 input and 1,607 output tokens.
- Median live latency 1.72 seconds across cases that called Gemini.
- `data/claims.db unchanged`.

A local replay run with `MODEL_MODE=replay` also reported:

- 63 tests passed.
- 14/14 eval cases passed.
- 0% hallucination across 5 answer cases.
- 16 AI calls.
- 16,752 input and 1,598 output tokens from recordings.
- 3 embedding calls and 23 embedding input tokens.
- Median recorded live latency 3.73 seconds.

These are observations from specific runs. They are not API guarantees or permanent benchmarks.

## 7. Development Journey and Git History

The repository uses both Git tags and guide-history documentation to separate module deliverables.

| Module | Tag | Main deliverable | Contributed implementation | Provided infrastructure |
|---|---|---|---|---|
| 1 | `module-1` | Gemini API integration | `call_gemini()` in [gemini_client.py](gemini_client.py), retries, usage extraction, error handling | Starter app, environment and test scaffolding |
| 2 | `module-2` | Handbook RAG and citations | `split_into_rules()`; search/citation validation integrations | Chroma setup, embedding and indexing helpers, handler shell |
| 3a | `module-3a` | Employee own-claims MCP tool | `get_my_expense_claims()` in [finnacle_mcp_server/server.py](finnacle_mcp_server/server.py) | MCP runtime and tool test scaffolding |
| 3b | `module-3b` | Guard and LangGraph agent | [guard.py](guard.py) and [agent.py](agent.py) | MCP/model helpers and graph test infrastructure |
| 4 | `module-4` | Deterministic claim decision engine | `decide_claim()` in [claim_rules.py](claim_rules.py) | Receipt flow, claim database, guardrail wrapper, tests |
| 5 | `module-5` | Signed first-click-wins approvals | [links.py](links.py) four functions | Approval routes, key/database logic, page infrastructure |
| 6 | `module-6` | Record/replay evals and CI | [evals/scenarios.yaml](evals/scenarios.yaml), module eval runner additions and two scenarios | Eval harness and CI concepts built with the module |

There is no `module-3` tag in the repository. The implementation is tagged separately as `module-3a` and `module-3b`.

### Starter versus Contribution

The guide-history audits show the modules used provided starter code and locked tests. The student implementation was generally scoped to named NotImplementedError functions or new modules. This README does not attribute provided infrastructure such as FastAPI routing, claim database schemas, receipt extraction scaffolding, or MCP/runtime helpers to the module author's implementation.

### G.U.I.D.E. Workflow

The repository’s guide-history contains requirements, verification questions, execution plans, test reports, audit prompts, and guide state for Modules 1-5. The workflow is:

1. Requirements gathering.
2. Verification questions and assumptions.
3. Planning and implementation scope.
4. Code generation by Kiro.
5. Human review and test execution.
6. Audit and test-report documentation.

Kiro is documented in guide-history as the AI coding assistant and the module files record implementation outcomes and test reports. No rejected Kiro recommendation was found explicitly in project notes; do not claim one unless a user supplies verifiable evidence.

## 8. Technology Stack

See [Technology Stack](#technology-stack) above. The most important verified versions and dependencies are:

- Python `>=3.12`.
- FastAPI and Uvicorn.
- Google Gen AI SDK.
- ChromaDB exactly `1.5.9`.
- MCP exactly `1.30.0`.
- LangGraph exactly `1.2.16`.
- Pydantic 2+.
- PyYAML.
- pytest 9.2.0 and pytest-cov 7.1.0.

No technology is listed solely because it appears in a prompt. Technology choices are based on imports and dependency declarations.

## 9. Setup and Execution

### Prerequisites

- Python 3.12 or newer.
- `uv` package manager.
- A Gemini API key for live model calls.
- Internet access for live Gemini calls and initial handbook downloading.

### Clone and Install

```bash
git clone https://github.com/shristitapse/finnacledesk.git
cd finnacledesk
uv sync
```

The repository has a lock file, so CI uses `uv sync --frozen`; local setup may use `uv sync`.

### Environment

```bash
cp .env.example .env
```

Set values in `.env`, for example:

```dotenv
GEMINI_API_KEY=replace-with-your-key
LANGSMITH_API_KEY=replace-with-your-key
LANGSMITH_TRACING=true
LANGSMITH_PROJECT=finnacledesk
APP_NOW=2026-12-09T14:45:00+05:30
```

Never commit `.env`. The approval key is generated locally and ignored.

### Build the Handbook Index

Live or recorded modes can build the handbook:

```bash
uv run build_index.py
```

Replay mode loads saved embeddings without a Gemini key:

```bash
MODEL_MODE=replay uv run build_index.py
```

### Validate and Run

```bash
uv run check.py
uv run main.py
```

Open `http://127.0.0.1:8000`. The API also provides `/api/employees`, `/api/chat`, `/manager`, and `/approve` routes.

Command-line chat:

```bash
uv run ask.py "What is my meal limit?" --as E012
uv run ask.py "What is the status of my last claim?" --as E017
```

### Tests and Evals

Run unit tests:

```bash
uv run pytest tests
```

Run live evals:

```bash
uv run pytest evals
```

Record model responses:

```bash
MODEL_MODE=record uv run pytest evals
```

Run replay evals:

```bash
MODEL_MODE=replay uv run pytest evals
```

Run tests and evals together with coverage:

```bash
uv run pytest tests evals --cov --cov-report=term
```

In CI the equivalent replay command is already encoded in [.github/workflows/evals.yml](.github/workflows/evals.yml).

### Database Setup

The claims database is SQLite and is initialized by `claims_store.ensure_db()`. Existing expense claims are seeded from [data/expense_claims.csv](data/expense_claims.csv). Tests and evals can redirect the database through `FINNACLE_DB_PATH`; evals use a temporary database and verify the real database remains unchanged.

## 10. Limitations and Future Improvements

### Implemented Limitations

- `/manager` has no authentication or role check in the current implementation.
- Links use a 48-hour expiry and a locally generated secret.
- Approval and claim storage are local SQLite files rather than a production database service.
- Employee and claims data are sample CSV/database data, not integrated with an identity or HR system.
- ChromaDB is local persistent storage rather than a distributed vector service.
- RAG confidence is based on retrieved passage scores and rule-ID grounding, not full fact verification.
- Live eval cost and latency vary by network, provider load, and model behavior.
- Hidden-instruction protection covers known phrase patterns and model-reported instructions; it is not a general prompt-security guarantee.
- The assistant can make four AI calls per agent graph run but no larger provider-level quota system is implemented.
- GitHub replay protects CI from API calls but cannot detect upstream model drift until recordings are renewed.

### Reasonable Future Improvements

- Add SSO and manager role authorization.
- Encrypt or externally manage the approval signing key and database credentials.
- Add database migrations and production database deployment.
- Integrate real employee identity, receipts, and accounting systems.
- Add structured audit logs and metrics dashboards.
- Expand eval coverage for duplicate dates, vendor normalization, missing fields, multi-manager races, and prompt injection variants.
- Add provider retry headers and circuit-breaker behavior.
- Add semantic passage thresholds and source-quality metadata.
- Add refresh and drift detection for replay recordings.
- Containerize the application and deploy behind HTTPS and a real reverse proxy.

## 11. Technical Interview Preparation

### 1. Walk me through your architecture. Why this many parts?

**Interview answer:** FinnacleDesk is FastAPI around a central handler. The handler validates employee identity and applies a privacy guard before an agent. A LangGraph agent uses Gemini and MCP tools for handbook and employee-specific data. Receipt flows use a structured Gemini reader, but the financial result is decided by Python and persisted in SQLite. Manager review uses signed links; evals run both locally and in GitHub Actions. The parts exist to separate conversation, evidence, data access, financial authority, and human approval.

- **Files:** [main.py](main.py), [handler.py](handler.py), [agent.py](agent.py), [finnacle_mcp_server/server.py](finnacle_mcp_server/server.py)
- **Concepts:** separation of duties, RAG, MCP, graph execution, human-in-the-loop.
- **Follow-ups:** What happens if MCP fails? Why not let Gemini approve claims? How would this scale?

### 2. How do you know the AI answer is right?

**Interview answer:** I ground handbook answers with RAG and only expose cited rule passages returned by search. The handler validates that cited rule IDs came from retrieved passages and assigns verified, partial, or unsure confidence. Claim answers are checked by deterministic rules and eval scenarios. GitHub Actions replay runs 14 end-to-end scenarios on every push.

- **Files:** [handbook_search.py](handbook_search.py), [handler.py](handler.py), [evals/scenarios.yaml](evals/scenarios.yaml)
- **Concepts:** retrieval grounding, top-k search, citation validation, regression evals.
- **Follow-ups:** Can grounding guarantee factual correctness? What is your hallucination metric? How is a confidence score computed?

### 3. What is the agent not allowed to do, and how is that enforced?

**Interview answer:** It cannot see another employee's claims, request a manager identity as a tool parameter, loop forever, or make a financial approval decision. Privacy text is blocked before Gemini by a staff-ID guard, MCP tools receive identity only in trusted metadata, graph routing caps AI calls at four, and claim decisions are Python rule checks. Manager review requires an explicit human confirmation and cannot be auto-approved by model output.

- **Files:** [guard.py](guard.py), [finnacle_mcp_server/server.py](finnacle_mcp_server/server.py), [agent.py](agent.py), [claim_rules.py](claim_rules.py), [links.py](links.py)
- **Concepts:** least privilege, input control, graph limits, deterministic decisions, human approval.
- **Follow-ups:** What happens if a name is mentioned instead of an ID? Is `_meta` spoofable? Where would authentication be added?

### 4. What happens when the model API fails or limits you?

**Interview answer:** Gemini calls are wrapped in Tenacity retries for up to three attempts with exponential waits. After failure, the code returns a structured API error or a user-facing apology. Receipt reading also has three attempts and schema validation. Missing recordings in replay mode raise a clear missing-recording error instead of making a live call.

- **Files:** [gemini_client.py](gemini_client.py), [receipt_reader.py](receipt_reader.py), [model_mode.py](model_mode.py)
- **Concepts:** retry, exponential backoff, jitter is not implemented, structured errors, replay.
- **Follow-ups:** Why no jitter? Would you retry all exceptions? How does replay handle a missing response?

### 5. What data goes to the model, and should it?

**Interview answer:** Gemini receives the employee’s message, retrieved handbook passages, MCP tool results, or receipt image bytes. Employee identity for claims is added outside the model as trusted MCP metadata. API keys, Chroma storage, signing keys, and raw databases are not sent to Gemini. Receipt traces avoid image bytes, but the data is still handled in memory for the API call.

- **Files:** [model_tools.py](model_tools.py), [mcp_runtime.py](mcp_runtime.py), [finnacle_mcp_server/server.py](finnacle_mcp_server/server.py), [receipt_reader.py](receipt_reader.py)
- **Concepts:** data minimization, trusted identity metadata, PII, tracing, schema-based output.
- **Follow-ups:** What should be redacted before tracing? What if a receipt contains names or card data? How would consent or retention be handled?

### 6. Which data structure or algorithm does the system rely on, and why?

**Interview answer:** One strong example is a hash set of normalized `(vendor, expense_date)` pairs for duplicate detection. It gives one lookup per claim and avoids pairwise comparison between all earlier claims. I also use Chroma vector search for semantic retrieval and LangGraph state for bounded tool execution.

- **Files:** [claim_rules.py](claim_rules.py), [handbook_search.py](handbook_search.py), [agent.py](agent.py)
- **Concepts:** hash sets, normalization, cosine similarity, top-k retrieval, graph state.
- **Follow-ups:** What is average versus worst-case set complexity? Why normalize case and whitespace? Could a database index be better at scale?

### 7. What does one answer cost, and how slow is it?

**Interview answer:** It varies. A live local eval run used 16 AI calls, 16,754 input tokens, 1,607 output tokens, and had an estimated paid-tier text cost of $0.0090, with a 1.72-second median live latency across Gemini-calling cases. Replay replays recorded usage and latency, so CI cannot report a real new provider cost or a replay wall-clock latency as the original live latency.

- **Files:** [evals/conftest.py](evals/conftest.py), [model_mode.py](model_mode.py)
- **Concepts:** token usage, cost estimation, latency metrics, replay recordings.
- **Follow-ups:** Were embedding prices included? What is the free-tier behavior? How would you measure p50/p95?

### 8. What did you build, and how did you work?

**Interview answer:** I built the Gemini helper, RAG chunking/search/citation validation, MCP claims tool, LangGraph guardrails, financial decision engine, signed approval links, and eval scenarios across the Git tags `module-1`, `module-2`, `module-3a`, `module-3b`, `module-4`, `module-5`, and `module-6`. I followed the G.U.I.D.E. requirements, planning, implementation, audit, and test-report workflow documented by Kiro. I also performed two intentional GitHub failure experiments: one changing FIN-001 and one changing a duplicate eval expectation.

- **Files:** [guide-history/](guide-history/), [interview-checklist.md](interview-checklist.md)
- **Evidence:** Git tags and commits `27a80c1`, `1175988`, `f324739`, `4bee89a`.
- **Concepts:** Git workflow, starter versus contribution, test-first behavior, CI regression catching.
- **Follow-ups:** What was provided versus what you implemented? What recommendation did you review? How did you verify a generated function?

## Verification Notes

- **Repository state inspected:** clean worktree at the beginning of README generation.
- **Git tags verified:** `module-1`, `module-2`, `module-3a`, `module-3b`, `module-4`, `module-5`, `module-6`.
- **GitHub Actions verified:** live run history was accessible through the GitHub CLI, including both failure experiments and restorations.
- **Local tests verified:** 63 tests passed in live and replay modes.
- **Evals verified:** 14/14 passed in live and replay modes.
- **Not verified:** a production deployment, real employee-system integration, manager SSO, or API cost and latency beyond the recorded local and replay runs.
