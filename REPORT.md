# Assignment 5 report

Name: Sandeep Garg
Agent tool and version (Claude Code ): Claude Code, 2.1.332, Opus 5.5

Answer each question in two to five sentences, below the question, unless it asks for a
table. Point to commits, files, tests or rule IDs where you can.

## 1. Clarify (Part 3)

How many questions did the agent list? Which one, if guessed wrong, would have changed
the backend's behavior the most, and what did you decide?

The agent identified 17 clarification questions after reviewing `docs/spec.md` and `frontend/app.js`. Q1 was particularly significant because the frontend recognized the `daily_limit` error code, but Version 1 of the specification did not define a daily booking limit. Guessing incorrectly would have introduced an unauthorized business rule that rejected otherwise valid bookings. I decided to defer this feature until Part 8 and approved eight clarification decisions (D1–D8), documented in `docs/spec.md`, Section 7, and committed in `a692a14`.

## 2. Tests before the lock (Part 4)

Name one weak test you found before the lock and how you fixed it. Did any locked test
turn out to be wrong later? If so, which test, which rule, and why.

During Part 4, I identified weak error-handling tests that checked HTTP status codes and error codes but did not verify that failed requests left stored bookings unchanged; I had the test-writer add booking-state snapshots before and after failed requests to strengthen R9 coverage.

Before introducing R11, all 250 original acceptance tests passed, but the following four locked tests subsequently failed because their Version 1 booking assumptions conflict with the Version 2 daily booking limit.

| Failing test | Rule | Reason |
|---|---|---|
| `test_r2_ordered_by_room_id_then_start` | R2, R11 | Third setup booking exceeds the daily limit. |
| `test_r2_room_filter_returns_only_that_room` | R2, R11 | Third setup booking exceeds the daily limit. |
| `test_r7_gap_filled_between_two_bookings_is_allowed` | R7, R11 | Expects a third non-overlapping booking to succeed. |
| `test_r7_overlap_with_one_of_several_bookings_is_overlap` | R7, R11 | Third setup booking violates R11 before the overlap assertion executes. |

I chose to preserve the original locked tests rather than modify their booking data, skip the tests, or weaken R11, following the handout's instructions for incorrect locked tests.

All 15 new R11 tests passed, the combined suite reported 261 passed and 4 failed, and the architecture layer checker confirmed that L1–L5 hold.

The four failures remain a documented limitation, and the all-tests-pass requirement remains unsatisfied.

**Evidence:** `evidence/04-acceptance-test-audit.md`, `evidence/08-r11-daily-limit.md`

**Commits:** `091d96a` (specification), `4671556` (tests), `328eb4e` (implementation), `6d6d88b` (verification documentation).


## 3. The plan (Part 5)

What did you reject from the plan, or add to "Not in this change", and why?

I kept the daily booking limit, additional dependencies, ORM integration, authentication, and unspecified functionality outside the scope of the initial implementation. I also required the plan to preserve the frontend and locked acceptance tests, use SQLite through Python's standard library, and maintain separation between the repository, service and HTTP layers. During the plan review, I requested clearer integer-parsing rules, explicit verification criteria, and browser-based testing. These decisions reduced unnecessary implementation complexity and prevented the agent from introducing behavior outside the approved specification, as documented in `docs/plan.md` and commit `07a380c`.

## 4. Review findings (Part 7)

One row for every finding in `evidence/review.md` and `evidence/contract-check.md`.

| # | Agent | Finding, in a few words | Fixed (commit SHA) or rejected (reason) |
|---|---|---|---|
| 1 | Reviewer | Unpaired Unicode surrogates cause an unhandled encoding exception and HTTP 500. | **Fixed — `1ed204e`.** Added validation for unpaired Unicode surrogates in required string fields. Invalid requests now return `422 invalid_request` without changing stored bookings, preserving R3 and R9. |
| 28 | Contract-checker | The frontend handles `daily_limit`, but the backend does not implement it. | **Rejected — Not in the spec.** Version 1 did not define a daily booking limit. Implementing it during Part 7 would have introduced an unauthorized business rule and error code. |

I accepted the reviewer finding after reproducing the Unicode encoding exception and verified that the correction preserved valid Unicode names, existing business rules, and the API error contract.

I rejected the contract-checker finding because the daily booking limit was not part of Version 1 of the specification.

The rejected finding was subsequently addressed in Part 8 when the product owner formally introduced R11, following the required specification, acceptance test, and implementation commit sequence.

The original rejection remains valid because the finding was evaluated against the specification that existed at the time of the review.

**Evidence:**
- `evidence/review.md`
- `evidence/contract-check.md`
- `evidence/07-review-audit.md`
- `evidence/08-r11-daily-limit.md`

**Commits:**
- `1ed204e` — Fix reviewer finding 1: Reject unpaired Unicode surrogates
- `2cf2171` — Document Part 7 read-only reviews and finding resolutions
- `091d96a` — Spec: R11 daily limit
- `4671556` — Test: R11
- `328eb4e` — R11: daily limit



## 5. The spec change (Part 8)

Did the contract checker, or any earlier step, notice that the page already handles an
error code the spec did not define? Why does a change go spec, then test, then code, in
three commits?

Yes, the discrepancy was first identified as Q1 during Part 3 and was subsequently reported as finding 28 by the contract-checker during Part 7. The frontend already handled `daily_limit`, but Version 1 of the specification did not authorize that error code or business rule. I introduced R11 through three separate commits: `091d96a` for the specification, `4671556` for the acceptance tests, and `328eb4e` for the implementation. This sequence establishes the intended behavior before implementation, demonstrates that the new tests detect missing functionality, and prevents the agent from changing the requirements to match its code. All 15 new R11 tests passed, although four original locked tests remained incompatible with the new rule.

## 6. Where the lock stops (Part 4)

Name one way an agent could still change a locked test despite your deny rule, and what
in this assignment would catch it.

An agent could potentially bypass the file-editing deny rule by using an allowed shell command or Python script to rewrite a locked acceptance test. The permission rule restricts the agent's editing tool but does not necessarily provide operating-system-level protection against every possible modification. The assignment detects such changes by comparing the original acceptance test files against the `a5-tests-locked` Git tag. I verified that the direct editing attempt was denied, recorded the refusal in `evidence/permission-denied.md`, and used Git comparisons to confirm that the original locked tests remained unchanged.

## 7. Legacy parser (Part 10)

Which odd behaviors did you pin? Did the agent's first refactor change any behavior, and
how did you find out? Before fixing one of these bugs for real, what would you check?


I pinned the existing legacy behavior, including incorrect noon and midnight conversions, ignored lowercase PM suffixes, unpadded minutes, malformed dates, unusual whitespace handling, Unicode capitalization, and exceptions raised by invalid inputs. The 80 characterization tests were committed before refactoring in `6e6341b`, with incorrect results explicitly marked `# BUG: pinned, not fixed`. The agent's first refactor, committed in `045073f`, introduced no observed behavioral changes, as all 80 unchanged characterization tests passed, the sample CSV output remained identical, and the agent reported zero differences across 201,287 differential comparisons. Before fixing any existing bug, I would investigate the intended behavior, check downstream dependencies and historical booking data, and obtain approval for the behavioral change before updating the corresponding tests and implementation.

## 8. The agent team

What did giving each agent one job and its own tools buy you? Name one thing that went
wrong with an agent and how you caught it.

Giving each agent a specialized responsibility reduced the risk of uncontrolled changes and separated acceptance test creation, implementation review, and API contract verification. The test-writer derived expected behavior from the specification, while the reviewer and contract-checker used read-only tools to identify problems without modifying the implementation. One issue occurred when the test-writer initially created error-handling tests that verified response codes but did not consistently check whether stored bookings remained unchanged. I caught this during the acceptance test review and requested booking-state snapshots to strengthen R9 coverage before locking the tests. This demonstrated that specialized agents improve accountability but still require human review and independent verification.

## Screenshot

`evidence/page.png` shows the page with at least one booking made through your backend.
