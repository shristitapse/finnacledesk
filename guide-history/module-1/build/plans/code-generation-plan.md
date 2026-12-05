# Code Generation Plan: Module 1 - The Gemini Call

## Implementation Steps

### Step 1: Set up the retry decorator
- [x] Add `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))` above the existing `@traceable` decorator
- [x] This decorator will automatically retry the entire function on any exception, up to 3 times total, with exponential backoff (1s, 2s waits)

### Step 2: Create inner function to wrap API call
- [x] Define an inner function that will be wrapped by retry logic
- [x] This separates the retry mechanism from the time measurement (we want to measure total time including retries)

### Step 3: Record start time
- [x] Use `start_time = time.time()` at the beginning of call_gemini() to capture when the call started
- [x] This measurement happens before the retry logic runs, so it includes all retry attempts and waits

### Step 4: Create the Gemini client inside the retryable function
- [x] Use `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] This happens inside the retry wrapper so if client creation fails, it will be retried

### Step 5: Call generate_content with the required parameters
- [x] Call `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`
- [x] This follows the exact API signature from the task rules

### Step 6: Extract reply text safely
- [x] Use `reply = getattr(response, "text", "")` to get the text field, defaulting to empty string if missing
- [x] This handles the case where Gemini returns a response with no text content

### Step 7: Read and map token counts
- [x] Access `response.usage_metadata`
- [x] Create the usage_metadata dict: `{"input_tokens": response.usage_metadata.prompt_token_count, "output_tokens": response.usage_metadata.candidates_token_count, "total_tokens": response.usage_metadata.total_token_count}`
- [x] These are the real token counts from Gemini, never estimated

### Step 8: Calculate total duration
- [x] Use `duration = time.time() - start_time` to get the elapsed time
- [x] This captures the full time including all retries and waits

### Step 9: Return the result dict
- [x] Return `{"reply": reply, "usage_metadata": usage_metadata, "duration": duration}`
- [x] This matches the structure expected by handler.py and the @traceable decorator

### Step 10: Handle the all-retries-failed case
- [x] Wrap the retry function call in try-except to catch tenacity.RetryError
- [x] Raise `GeminiAPIError("Gemini API unavailable after 3 attempts")` with a short message
- [x] This converts the retry exhaustion into our application-specific exception that handler.py knows how to handle

## Code Structure Overview

```python
@traceable(...)
def call_gemini(message_text: str, system_instruction: str) -> dict:
    start_time = time.time()
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))
    def _call_with_retry():
        # Create client
        # Call API
        # Extract response
        # Return data
        pass
    
    try:
        result = _call_with_retry()
        duration = time.time() - start_time
        return {
            "reply": ...,
            "usage_metadata": ...,
            "duration": duration
        }
    except Exception:
        raise GeminiAPIError(...)
```

This structure ensures:
- The @traceable decorator stays in place (requirement)
- Time measurement includes retries (FR4)
- Retry logic is clean and automatic (FR3)
- Exceptions are caught and converted to GeminiAPIError (FR3)
