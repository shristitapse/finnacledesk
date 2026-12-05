# Requirements: Module 1 - The Gemini Call

## Goal
Implement `call_gemini(message_text, system_instruction)` in `gemini_client.py` to send employee questions to Google's Gemini API and return the answer with accurate token counts. The function must retry failed calls to ensure reliability and report the real duration including retries.

## Functional Requirements

### FR1: Call Gemini API with message and system instruction
The function creates a Gemini client using the API key from environment variable `GEMINI_API_KEY`, then calls `generate_content()` with:
- `model=MODEL_NAME` (gemini-3.5-flash-lite)
- `contents=message_text` (the employee's question)
- `config=types.GenerateContentConfig(system_instruction=system_instruction)` (FinnacleDesk's role)

**Test:** `test_it_sends_the_question_and_the_instruction` verifies the model name, message text, and system instruction are passed correctly.

### FR2: Return reply text and accurate token counts
Extract the reply text from the response (or "" if none) and read the token counts from `usage_metadata`:
- Map `prompt_token_count` → `input_tokens`
- Map `candidates_token_count` → `output_tokens`
- Map `total_token_count` → `total_tokens`

Return a dict with keys: `reply` (string), `usage_metadata` (dict with the three token fields), and `duration` (seconds as float or int).

**Test:** `test_it_returns_the_answer` checks the reply text. `test_it_returns_the_real_token_counts` verifies token counts come from usage_metadata and are never invented.

### FR3: Retry failed calls with exponential backoff
If any exception occurs during the API call, retry with exponential backoff:
- Maximum 3 attempts in all (initial + 2 retries)
- Wait 1 second before the second attempt, 2 seconds before the third
- Use tenacity's `@retry` with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`

If all 3 attempts fail, raise `GeminiAPIError` with a short message describing the failure.

**Test:** `test_a_failure_is_retried` verifies a single failure triggers one retry. `test_it_gives_up_after_three_attempts` confirms exactly 3 attempts are made before raising GeminiAPIError.

### FR4: Measure total duration including retries
Track the total time from when call_gemini() starts to when it returns, including all retry attempts and wait times. This shows the real cost of reliability from the employee's perspective.

**Test:** `test_it_reports_how_long_the_call_took` checks that duration is a number >= 0.

## Guardrails

### G1: API key security
The API key is read only from the `GEMINI_API_KEY` environment variable. The key must never be:
- Printed to console or logs
- Written to any file
- Included in error messages
- Stored in application code

**Enforcement:** Use `os.getenv("GEMINI_API_KEY")` to read the key. The key stays in `.env` file only. At Finish stage, run the key check command on staged files to verify no keys leaked.

### G2: Preserve existing code structure
The implementation fills only the body of `call_gemini()`. These parts must not change:
- The `@traceable` decorator (LangSmith needs it for cost tracking)
- The imports and MODEL_NAME constant
- The GeminiAPIError class definition
- Files: handler.py, main.py, ask.py, check.py, ui/, tests/test_module1.py
- Library versions in pyproject.toml

**Enforcement:** Only edit the function body of `call_gemini()`. The execution plan confirms no other files change. Tests verify the decorator and naming remain intact.

## How Requirements Are Tested

1. **Unit tests (tests/test_module1.py)**: Six tests with a fake Gemini client verify retry logic, token count reading, parameter passing, and error handling. All must pass. One live test exists but is skipped unless RUN_LIVE=1.

2. **Integration test (ask.py)**: Running `uv run ask.py "What is FinnacleDesk?" --as E012` sends a real question through handler.py to Gemini and prints the reply with token usage. This confirms the full flow works and returns real token counts > 0.

3. **System validation (check.py)**: Running `uv run check.py` performs 7 checks including environment settings, API endpoints, the handler function, and a live Gemini call. All checks must show PASS.

4. **Key security check**: At commit time, grep staged files for Gemini or LangSmith API key patterns. The command must find nothing.
