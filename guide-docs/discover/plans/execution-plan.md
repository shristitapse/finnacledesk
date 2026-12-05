# Execution Plan: Module 1 - The Gemini Call

## Files to Change

### 1. `gemini_client.py` - Implement call_gemini() function body
**Current state:** The function raises NotImplementedError  
**Change:** Fill the function body with:
- Wrap the implementation with tenacity's `@retry` decorator for retry logic
- Record start time before the call
- Create genai.Client with the API key from environment
- Call client.models.generate_content() with model, contents, and config
- Extract reply text from response (use `getattr(response, "text", "")` to handle empty responses)
- Read token counts from response.usage_metadata and map to our field names
- Calculate duration from start time to completion
- Return dict with reply, usage_metadata, and duration
- Wrap in try-except to catch all exceptions after 3 attempts and raise GeminiAPIError

**Why this approach:** The tenacity library handles the retry logic cleanly with a decorator, so we don't need manual loop code. We use `getattr` with a default for the text field because Gemini might return a response with no text. We measure duration with `time.time()` to include all retries and waits.

## Tests to Write

No additional tests needed. The locked test file `tests/test_module1.py` has 7 tests that fully cover:
- Returning the reply text
- Reading real token counts from usage_metadata
- Sending the correct parameters to Gemini
- Measuring duration
- Retrying on failure (1 failure + success)
- Giving up after 3 attempts
- Live Gemini API call (skipped unless RUN_LIVE=1)

If we want to add extra validation, we could create `tests/test_module1_extra.py` for edge cases like:
- Empty text response handling
- Very long messages
- Special characters in system instruction

However, these are not required for Module 1 success criteria.

## What We Will Not Do

1. **Not changing the @traceable decorator** - It's already configured to send metadata to LangSmith. The decorator reads our returned dict and extracts usage_metadata automatically.

2. **Not validating the API key ourselves** - We let genai.Client handle missing or invalid keys. The check.py script already validates environment settings before any real usage.

3. **Not modifying handler.py** - It already catches GeminiAPIError and converts it to a friendly user message. No changes needed there.

4. **Not changing library versions** - pyproject.toml has the correct versions. We won't update google-genai, langsmith, or tenacity.

5. **Not implementing conversation history** - Module 1 handles single messages only. handler.py receives history but doesn't pass it to call_gemini(). That's for Module 3.

6. **Not adding logging inside call_gemini()** - The logger is configured at module level, but we don't need debug logs for this simple function. The @traceable decorator already sends call data to LangSmith.

7. **Not implementing rate limiting** - The retry with exponential backoff is sufficient. If Gemini returns rate limit errors, the retry will handle them.

## Implementation Order

1. Add the @retry decorator to call_gemini() with the correct parameters
2. Add start time measurement
3. Implement the try-except block structure
4. Create the Gemini client
5. Call generate_content with the required parameters
6. Extract reply text with safe attribute access
7. Map token counts from usage_metadata
8. Calculate duration
9. Return the result dict
10. Handle the exception case (all retries failed) → raise GeminiAPIError

This order follows the logical flow: set up retry → measure time → call API → process response → return result → handle failure.
