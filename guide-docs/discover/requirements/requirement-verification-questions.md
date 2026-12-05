# Requirements Verification Questions - Module 1

## Question 1: Error handling scope
When a Gemini API call fails (e.g., 503 overloaded, network timeout), should we:

**A. Retry on all exceptions**  
**B. Retry only on specific error types (e.g., 503, timeout, rate limit)**  
C. Retry only on RuntimeError as shown in the test  
D. Other (please describe)

**Recommended: A** - The tests use RuntimeError to simulate failures, and production errors vary. Retrying on all exceptions ensures reliability for transient issues like network problems or service overload.

[Answer]:Any error from the call. Make at most 3 attempts in all, waiting 1 second and then 2 seconds between them.

---

## Question 2: Empty response handling
If Gemini returns a response with no text (empty or None), should we:

A. Raise GeminiAPIError and trigger a retry  
**B. Return an empty string "" as the reply, with token counts**  
C. Return a default message like "No response available"  
D. Other (please describe)

**Recommended: B** - The docstring says `reply: the answer's text ("" if there is none)`, and handler.py will display whatever we return. An empty string with valid token counts is a legitimate response.

[Answer]: B. Return an empty string "" as the reply, with token counts

---

## Question 3: Duration measurement
The duration field should include:

**A. The total time including all retry attempts**  
B. Only the time of the final successful call  
C. The average time across all attempts  
D. Other (please describe)

**Recommended: A** - From the employee's perspective, the full wait time (including retries) matters. This shows the real cost of reliability.

[Answer]:Yes: the total time, including the retries and waits, as the docstring says.

---

## Question 4: Retry wait times
The exponential backoff settings `wait_exponential(multiplier=1, min=1, max=4)` mean:

A. Wait exactly 1, 2, 4 seconds between attempts  
**B. Wait 1 second minimum, up to 4 seconds maximum, growing exponentially**  
C. Wait a random time between 1 and 4 seconds  
D. Other (please describe)

**Recommended: B** - This is tenacity's standard exponential backoff. It prevents overwhelming the service while retrying quickly at first. The settings match the task rules.

[Answer]:B. Wait 1 second minimum, up to 4 seconds maximum, growing exponentially

---

## Question 5: Token count field names
The response's usage_metadata has fields `prompt_token_count`, `candidates_token_count`, `total_token_count`. We return them as:

**A. `input_tokens`, `output_tokens`, `total_tokens`** (matching LangSmith convention)  
B. Keep the original names from Gemini  
C. Use `prompt`, `completion`, `total`  
D. Other (please describe)

**Recommended: A** - The docstring specifies returning `{"input_tokens", "output_tokens", "total_tokens"}`, and handler.py expects these names. LangSmith uses this standard naming.

[Answer]:Map them: prompt_token_count to input_tokens, candidates_token_count to output_tokens, total_token_count to total_tokens, read from usage_metadata.

---

## Question 6: API key validation
If the GEMINI_API_KEY environment variable is missing or empty, should we:

A. Raise GeminiAPIError immediately in call_gemini()  
**B. Let genai.Client raise its own exception when the call is made**  
C. Check and log a warning but continue anyway  
D. Other (please describe)

**Recommended: B** - The genai library will fail clearly when the key is missing. check.py already validates environment settings, so we don't duplicate validation in call_gemini().

[Answer]: B. Let genai.Client raise its own exception when the call is made

---

## Assumptions

1. **The @traceable decorator reads usage_metadata automatically** - We return a dict with `usage_metadata` as a nested dict, and LangSmith extracts the tokens for cost calculation.

2. **The tenacity retry decorator wraps the entire API call** - Any exception during client creation or generate_content will trigger a retry.

3. **The MODEL_NAME constant is correct** - We use `gemini-3.5-flash-lite` as given; we don't validate or modify it.

4. **System instruction is always a simple string** - We pass it directly to GenerateContentConfig without additional formatting.

5. **Logging is already configured** - The module's logger is set up at the top of gemini_client.py, so we can use it for debugging if needed.

6. **Tests define the contract** - If the locked tests pass, the implementation is correct. We don't add behavior beyond what the tests require.

Please review the questions and add your answers in the [Answer]: lines. If you agree with all recommendations, you can simply write "Approve all recommendations" below.
