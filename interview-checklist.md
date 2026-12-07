# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1. In module 1 - we built the call_gemini() which calls the google's gemini api with message and system instruction. 
In module 2 - we built the RAG model. We performed the chunking, embedding and built the search() and found_rule_ids() function.
In module 3a - we built the mcp tool calling. We made a tool called get_my_expense_claims that returns an employee's own expense claims as JSON.
In module 3b - we implemented guard rails- 1.privacy- no access to other employee's data 2. budget- stops after 4 ai calls 

2. The rule ID quoted from the search tells us whether the AI's answer is right. When you ask about made-up rule then it shows no citation. 

Module 6: we added two evals to test normal receipt approval and hidden instruction handling 

3. Module 3a:The agent is not allowed to take any inputs. We are using test_the_tool_takes_no_input() for enforcing it. 
Module 3b:the agent has implemented guard rails for employees not accessing other employee's data and to stop after 4 ai calls 
Module 4: the agent is not allowed to make financial approval decisions or approve any claims. This is done via decide_claims()
Module 5: AI is not allowed to make the approve or reject decisions that need manager review. We built human in the loop system where manager decides the approve or reject which uses HMAC signatures. 

4. when the model api fails, we retry 3 times and then give an error. Its called exponential backoff.

5. .env and chroma_data does not goes into the model and it should not as it contains your api keys and chroma data. 
In module 3a- the agent does not take any input and we verify this via test_the_tool_takes_no_input()

6. Data Structures: 
Module 1 &2: exponential backoff, the best k-kept 
Module 3a: tim sorts, binary search, hash
Module 3b: Graph, State Machine 
Module 4: set, hashmap 
Module 5: state machine 

7. one answer costs 8 times the input question. 
Module 6: we built record and replay evaluation that uses MODEL_MODE=replay which tests all recorded gemini responses without making api calls or using any tokens 

8.
Module 1: Tag- module-1 
Functions: call_gemini() 

Module 2: Tag- module-2
Functions: slpit_into_rules(), search(), found_rule_ids()

Module 3: Tag- module-3 
Functions: tool- get_my_expense_claims, test_the_tool_exists(), test_the_tool_takes_no_input(), test_a_call_with_no_asker_is_refused()

Module 4: Tag- module-4 
Functions: decide_claim()- it has 3 rules 
FIN-001: meal limit based on employee grade 
FIN-003: 30 day deadline 
FIN-008: duplicate detection 

Module 5: Tag- module 5
Functions: sign(), make_token(), check_token(), record_decision(), hmac.compare_digest()

Module 6: tag- module-6
evaluations scenarios- receipt-normal, receipt-hidden-instruction 