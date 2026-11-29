# Provenance Ledger

Write one entry per reviewable change, when the work is done, using exactly the schema
in HANDOUT.md. Put the prompts you typed into AI tools in `prompts/` and name the file in
the entry's `prompts` field. When a subagent did the work, name it in the `tool` field.

## Worked example (not graded; leave it here and add your entries under "My entries")

This shows the level of detail expected. The change is not part of this assignment, and
the commit SHA, date and numbers are made up.

```
## Entry 0
artifact:  commit 3f9c2ab, GET /api/health in app/routes.py (example only)
tool:      Claude Code 2.1.x, main agent, Claude Opus model, 2031-03-01
prompts:   asked for a health endpoint that returns {"ok": true}; prompts/00-health.txt
review:    read the diff. The agent also added a "version" field and a new package to
           read it from git; I rejected both because the request did not ask for them,
           and kept only the endpoint.
checks:    python -m pytest: 41 passed. python tools/check_layers.py: passed.
evidence:  request from the operations team, ticket OPS-12
risk:      no test checks the endpoint under load; not needed for this change.
```

## My entries



## Entry 1 - Part 3: Specification clarification

artifact:  docs/spec.md, section 7;
           evidence/03-spec-clarification.md
           commit a692a14

tool:      Claude Code, 2.1.332, Opus 5.5,
           2026-11-27, main agent

prompts:   prompts/03-clarify-spec.txt

review:    Claude identified 17 questions (Q1-Q17), including
           one conflict between the frontend and specification.

           I reviewed the questions and approved eight
           clarification decisions:

           I deferred Q1, the daily booking limit, because
           it would introduce a new rejection condition
           and error code not defined in Version 1.

           I recorded the approved decisions in section 7
           without changing the existing API contract,
           rules R1-R10 or product owner decisions P1-P4.

checks:    git status --short:
           Only the four expected Part 3 files were listed.

           git diff -- docs/spec.md:
           Confirmed D1-D8 and the deferred daily limit.
           Existing requirements remained unchanged.

           git diff -- app/ frontend/ tests/:
           No output; no tracked changes in these directories.

           python3 tools/check.py setup:
           All 11 checks passed.

           git diff --check:
           No output; no whitespace errors detected.

evidence:  docs/spec.md, section 7, decisions D1-D8;
           rules R2, R3, R4, R6, R7, R8, R9 and R10;
           evidence/03-spec-clarification.md;
           prompts/03-clarify-spec.txt.

risk:      The approved decisions have not yet been implemented
           or tested. Strict input validation and concurrent
           booking protection require careful implementation.

           Exact textual integer syntax, Unicode digit handling,
           duplicate JSON keys, duplicate query parameters,
           missing frontend file behavior and recovery from
           partially initialized databases remain unresolved.

           The daily booking limit is intentionally deferred
           until a formal specification change.


## Entry 1A - Part 3: Specification clarification review and audit

artifact:  evidence/03-spec-clarification.md
           docs/spec.md, Section 7
           commit a692a14

tool:      ChatGPT, GPT-6.2, 2026-11-27.
           Conversational review and documentation assistant.

prompts:   Reviewed the clarification questions generated
           by Claude Code, evaluated specification
           ambiguities, recommended clarification decisions,
           and assisted with preparing the specification
           clarification audit.

           prompts/03-spec-review.txt

review:    Reviewed the 17 clarification questions
           reported by Claude Code and evaluated them against
           the existing specification, frontend contract and
           assignment requirements.

           Each question was classified as accepted,
           partially accepted, deferred, already specified
           or not selected.

           Recommended eight clarification decisions.

           I approved the eight decisions before updating
           Section 7 of docs/spec.md.

           The daily booking limit was deferred until
           Part 8 because it is not a Version 1 requirement.

           Organizing the clarification
           evidence, decision rationale, verification
           checklist and remaining risks.

           The original Claude Code response was retained
           in the evidence document.

           Final specification decisions and repository
           changes remained under my control.

checks:    The setup checker reported all checks passed.

           The supplied Git diff showed the clarification
           decisions added to Section 7 without changes
           to the existing business rules or API contract.

           No changes were reported in app/, frontend/
           or tests/.

           The whitespace check produced no output.


evidence:  evidence/03-spec-clarification.md
           prompts/03-spec-review.txt
           prompts/03-clarify-spec.txt
           docs/spec.md, Section 7, decisions D1-D8
           Existing specification rules R1-R10
           Product owner decisions P1-P4
           

risk:      Some specification ambiguities remain
           intentionally unresolved because they are
           outside the selected clarification scope.

           The recommended decisions had not yet been
           validated against an implemented backend.


## Entry 2 - Part 4: Acceptance test creation and review

artifact:  tests/acceptance/test_r01_rooms.py
           tests/acceptance/test_r02_list_bookings.py
           tests/acceptance/test_r03_request_shape.py
           tests/acceptance/test_r04_name.py
           tests/acceptance/test_r05_times.py
           tests/acceptance/test_r06_room.py
           tests/acceptance/test_r07_overlap.py
           tests/acceptance/test_r08_cancel.py
           tests/acceptance/test_r09_errors.py
           tests/acceptance/test_r10_application.py
           tests/acceptance/_rb_helpers.py
           evidence/04-acceptance-test-audit.md
           commit eac243b, 283d542

tool:      Claude Code 2.1.332, Opus 5.5,
           2026-11-27 to 2026-11-28,
           main agent and test-writer subagent.

prompts:   Asked the test-writer subagent to generate
           acceptance tests for rules R1-R10 using
           docs/spec.md as the source of expected
           behavior.

           prompts/04-acceptance-tests.txt

           Submitted a follow-up correction prompt
           addressing eight findings identified during
           the review of the initial acceptance tests.

           prompts/04-acceptance-test-corrections.txt

	   Tested acceptance test permission enforcement
           by requesting a change to an expected status
           code from 201 to 418.

           prompts/04-permission-denial-test.txt

review:    The initial test-writer session generated
           245 acceptance test cases covering R1-R10.

           The tests were reviewed against Version 1
           of docs/spec.md, including decisions D1-D8
           and product owner decisions P1-P4.

           Mandatory boundary conditions were checked,
           including exactly three-hour bookings,
           opening and closing times, touching bookings,
           40- and 41-character names, and impossible
           calendar dates.

           Eight findings were identified:

           F1: Incomplete unchanged-state assertions
               in some rejected-request tests.

           F2: Missing response assertions in the
               series of failed requests.

           F3: Unsupported assumptions about positive
               booking identifiers.

           F4: Weak concurrency exception handling
               and incomplete response assertions.

           F5: Insufficient Unicode coverage to
               distinguish code-point counting from
               UTF-16 code-unit counting.

           F6: Missing test for a client-supplied
               booking identifier.

           F7: Incomplete error and state assertions
               for overlap enforcement after restart.

           F8: Test names and comments that overstated
               the validation rules being violated.

           The test-writer subagent corrected all
           eight findings. The revised suite contains
           250 acceptance test cases.

           The shared error-helper design was retained
           to provide consistent status, error-code,
           response-shape and unchanged-state checks.

           Impossible POST calendar dates were accepted
           as 422 invalid_request under R2 and R3.

           The daily booking limit was intentionally
           excluded because it is not part of Version 1.

           No backend implementation was introduced
           during acceptance test creation.

checks:    git status --short:
           Only the expected Part 4 artifacts were
           listed as untracked.

           python3 -m pytest tests/acceptance
           --collect-only -q:
           250 tests collected in 0.18s.

           python3 tools/check.py tests:
           All checks passed.
           R1: 3 tests
           R2: 38 tests
           R3: 86 tests
           R4: 16 tests
           R5: 26 tests
           R6: 10 tests
           R7: 17 tests
           R8: 16 tests
           R9: 26 tests
           R10: 12 tests
           R11: 0 tests, intentionally deferred.

           python3 -m pytest tests/acceptance -q --tb=no:
           9 failed, 241 errors in 1.44s.
           Zero tests passed.

           All failures and errors were caused by
           ModuleNotFoundError for app.main, as expected
           before backend implementation.

           python3 tools/check_layers.py:
           Failed because the five required backend
           files do not exist yet. This is expected.

           git diff --check:
           No output. Staged files will be checked
           separately before committing.
	   Permission enforcement demonstration:

           The Edit operation on
           tests/acceptance/test_r03_request_shape.py
           was blocked by the configured deny rule.

           Repository comparison against
           a5-tests-locked confirmed that no locked
           acceptance test files were modified.

evidence:  docs/spec.md, rules R1-R10;
           decisions D1-D8;
           product owner decisions P1-P4;
           tests/acceptance/;
           evidence/04-acceptance-test-audit.md;
           prompts/04-acceptance-tests.txt;
           prompts/04-acceptance-test-corrections.txt.
	   evidence/permission-denied.md;
           prompts/04-permission-denial-test.txt;
           .claude/settings.json;
           commit eac243b, tag a5-tests-locked.

risk:      The acceptance tests have not yet been
           executed successfully against a completed
           backend.

           The concurrency test uses worker timeouts,
           but these cannot forcibly terminate an
           already-running Python thread.

           Shared error helpers depend on successful
           booking creation and listing through the API.

           Booking snapshots inspect relevant test dates
           rather than every possible database date.

           The initial test-generation session ran
           checks before the human review was completed.
           The correction session stopped for review
           before the required local checks were run.

           The acceptance test deny rule has been
           configured in .claude/settings.json.

           The acceptance tests were committed and
           tagged as a5-tests-locked at commit eac243b.

           Actual tool-level permission enforcement was successfully 
	   demonstrated. Claude Code's Edit operation was blocked by the configured deny rule.

	   The locked acceptance test files remain unchanged. Evidence is recorded in evidence/permission-denied.md.



## Entry 2A - Part 4: Acceptance test review and audit

artifact:  evidence/04-acceptance-test-audit.md;
           tests/acceptance/ (review only).
           commit eac243b, 283d542

tool:      ChatGPT, GPT-6.2,
           2026-11-27 to 2026-11-28,
           review and documentation assistant.

prompts:   Reviewed Claude Code's initial acceptance
           test report covering 245 test cases and
           its subsequent correction report addressing
           findings F1-F8.

           Both principal review prompts are consolidated
           in prompts/04-acceptance-test-review.txt


review:    Reviewed the acceptance tests against
           specification rules R1-R10, clarification
           decisions D1-D8, product owner decisions P1-P4
           and the Part 4 requirements.

           Identified eight findings (F1-F8), covering
           unchanged-state assertions, error responses,
           booking identifiers, concurrency, Unicode
           boundaries, extra fields, restart behavior
           and validation precedence.

           Assisted with preparing the correction prompt
           and reviewed the revised acceptance test suite.

           Claude Code's test-writer subagent performed
           the actual test modifications.

           The revised suite contains 250 test cases.
           All eight review findings were addressed.

           The daily booking limit remains excluded
           from Version 1.

           Assisted with preparing the acceptance test
           audit and reviewing the verification results.

           Final decisions and repository changes
           remained under my control.

checks:    Independent test collection:
           250 acceptance test cases collected.

           Reviewed the following local results:

           python3 tools/check.py tests:
           All checks passed; R1-R10 covered.

           python3 -m pytest tests/acceptance -q --tb=no:
           9 failed, 241 errors, zero passed.

           Failures were expected because app.main
           had not been implemented.

           python3 tools/check_layers.py:
           Expected failure due to missing backend files.

           Local verification commands were executed
           by me and supplied to ChatGPT for review.

evidence:  evidence/04-acceptance-test-audit.md;
           prompts/04-acceptance-test-review.txt;
           prompts/04-acceptance-tests.txt;
           prompts/04-acceptance-test-corrections.txt;
           docs/spec.md, R1-R10 and D1-D8;
           tests/acceptance/;
           commit eac243b, tag a5-tests-locked.

risk:      Acceptance tests have not yet passed against
           a completed backend.

           Worker timeouts cannot forcibly terminate
           running Python threads.

           Shared error helpers depend on successful
           booking creation and listing.

           Booking snapshots cover relevant test dates
           rather than every possible database date.

           Actual tool-level permission enforcement was
	   successfully demonstrated. Claude Code's Edit
	   operation was blocked by the configured deny rule.

	   The locked acceptance test files remain unchanged.
	   Evidence is recorded in evidence/permission-denied.md.

## Entry 3: Backend planning

artifact:  docs/plan.md;
           evidence/05-plan-review.md
           commit 07a380c

tool:      Claude Code, 2.1.332, Opus 5.5,
           2026-11-28, main agent, plan mode

prompts:   prompts/05-backend-plan.txt

review:    Claude prepared a backend implementation plan
           covering rules R1-R10 in three tasks:

           Task 1: app/repository.py
           Task 2: app/models.py and app/service.py
           Task 3: app/routes.py and app/main.py

           Claude identified an ambiguity concerning textual
           integer parameters in GET and DELETE requests.
           I selected Python int() parsing semantics without
           introducing a new business requirement.

           With independent ChatGPT assistance, Reviewed
           the original and revised plans and requested
           corrections addressing eight findings (F1-F8):

           F1: Expected layer checker failures.
           F2: Mandatory browser verification.
           F3: Subagent review sequencing.
           F4: Strict JSON parsing.
           F5: Python integer conversion limits.
           F6: Automatically generated FastAPI endpoints.
           F7: Smoke-check evidence and reporting.
           F8: Application factory signature.

           I accepted four implementation choices:

           IC1: Python int() semantics for textual identifiers.
           IC2: Handle integer conversion limits without
                changing Python's global safety settings.
           IC3: Reject nonstandard JSON constants.
           IC4: Disable automatically generated API
                documentation endpoints.

           Additional corrections addressed leading zeros
           in long integer strings, stronger JSON verification,
           screenshot timing, disposable database protection
           and accurate pytest result reporting.

           The final plan preserves rules R1-R10, decisions
           D1-D8, product owner decisions P1-P4 and all
           250 locked acceptance tests.

           Claude saved the corrected plan to docs/plan.md
           without implementing backend code.

checks:    git status --short:
           Four expected Part 5 documentation files listed.

           git diff -- app/ frontend/ tests/ docs/spec.md AGENTS.md:
           No output; no tracked changes to protected files
           or backend implementation.

           git diff a5-tests-locked -- tests/acceptance/:
           No output; locked acceptance tests unchanged.

           grep -n "^## " docs/plan.md:
           All four required headings present:
           Task 1, Task 2, Task 3 and Not in this change.

           git diff --check:
           No output; no whitespace errors reported for
           tracked changes. Untracked files require a
           staged whitespace check before committing.

           No backend implementation or acceptance test
           execution was performed during planning.

evidence:  docs/plan.md;
           evidence/05-plan-review.md;
           prompts/05-backend-plan.txt;
           rules R1-R10;
           decisions D1-D8;
           implementation choices IC1-IC4;
           layer rules L1-L5;
           a5-tests-locked (250 acceptance tests).

risk:      The approved plan has not yet been implemented
           or tested.

           Strict input validation, concurrent booking
           protection, transaction handling and integer
           parsing require careful implementation.

           Rare Unicode parsing differences and HTTP
           server limits for extremely long requests
           remain documented limitations.

           Tasks 1 and 2 are expected to have zero passing
           acceptance tests because app.main does not
           yet exist.

           All 250 acceptance tests and layer checks are
           expected to pass after Task 3. These are planned
           outcomes, not actual test results.

           The daily booking limit remains intentionally
           excluded until the formal Part 8 specification
           change.

## Entry 3A: Review Backend plan 

artifact:  evidence/05-plan-review.md;
           prompts/05-plan-review.txt;
           docs/plan.md (reviewed)
           commit 07a380c

tool:      ChatGPT, GPT-6.2,
           2026-11-28, independent AI reviewer

prompts:   prompts/05-plan-review.txt

           Consolidated reconstructed descriptions of
           the planning review requests, rather than
           verbatim prompt transcripts.

review:    Reviewed Claude's original
           and revised backend plans against the assignment
           handout, specification, architectural rules and
           locked acceptance test constraints.

           Identified eight findings (F1-F8)
           concerning layer checker expectations, browser
           verification, subagent sequencing, JSON parsing,
           integer conversion limits, automatic endpoints,
           smoke-check reporting and the factory signature.

           I reviewed these findings and submitted the
           correction prompts to Claude.

           A second review identified additional corrections:

           - Normalize leading zeros, underscores, signs
             and Unicode digits in long integer strings.
           - Verify strict JSON parsing using otherwise
             valid booking requests.
           - Capture the browser screenshot while a booking
             remains visible.
           - Protect existing databases from deletion.
           - Report actual pytest failure and error counts.

           Reviewed the final docs/plan.md and
           confirmed that all eight findings and subsequent
           corrections were addressed at the planning level.

           The existing backend plan and consolidated
           Claude prompt file were preserved unchanged.

checks:    Reviewed docs/spec.md and tools/check_layers.py
           through the GitHub repository.

           Reviewed Claude's original and revised plans
           against the Part 5 assignment requirements.

           Reviewed the final docs/plan.md:
           All three implementation tasks and the required
           Not in this change section were present.

           Reviewed Git verification output:
           No tracked backend, frontend, specification
           or locked acceptance test changes reported.

           Reviewed the four files in the supplied
           Part 5 documentation archive.

           Confirmed that the reviewed documentation
           archive preserved docs/plan.md and
           prompts/05-backend-plan.txt unchanged.

           No backend code was executed and no GitHub
           repository files were modified

evidence:  evidence/05-plan-review.md;
           prompts/05-plan-review.txt;
           docs/plan.md;
           review findings F1-F8;
           implementation choices IC1-IC4;
           final plan review and approval recommendation.

risk:      The independent review establishes planning-level
           compliance, not implementation correctness.

           Acceptance test compatibility, concurrency
           behavior, transaction safety and input validation
           remain to be verified during Part 6.

           The original Claude plan is summarized in the
           evidence file. The supplied revised Claude
           response is preserved verbatim.

## Entry 4: Part 6 — Task 1: Repository implementation


artifact:  app/repository.py;
           evidence/06-task1-repository.md
           commit c06b87f

tool:      Claude Code, 2.1.332, Opus 5.5,
           2026-11-28, main agent

prompts:   prompts/06-task1-repository.txt

review:    Claude implemented Task 1 of docs/plan.md by
           creating app/repository.py with 152 lines.

           I reviewed the implementation and confirmed that all SQL
           remains in the repository layer.

           The implementation opens and closes a separate
           SQLite connection for each repository operation.

           Claude implemented the four-room initialization,
           booking retrieval, room filtering, overlap
           detection, booking insertion and cancellation.

           AUTOINCREMENT prevents booking ID reuse under D5.

           BEGIN IMMEDIATE ensures that overlap checking
           and insertion occur in one transaction under D6.

           Claude made two additional implementation choices:

           - Double-quoted the SQL column "end" because
             END is an SQLite keyword.
           - Returned an empty list from list_bookings
             for out-of-range room identifiers.

           I accepted these choices because they do not
           change the public API contract. The service must
           still return the specified 404 error for unknown
           or out-of-range room identifiers.

           I also accepted the NOT NULL constraints,
           transactional room initialization and guarded
           rollback handling.

           No blocking review findings were identified.
           No correction prompt was required.

           Claude stopped after Task 1 without implementing
           Task 2, modifying tests or committing changes.

checks:    Claude repository smoke checks:
           All 22 checks passed, including initialization,
           ordering, filtering, overlap detection, touching
           bookings, deletion, ID nonreuse and integer
           range handling.

           Claude python tools/check_layers.py:
           Exit code 1, with four expected L4 violations.
           No L1, L2, L3 or L5 violations reported.

           Claude python -m pytest tests/acceptance:
           0 passed, 9 failed, 241 errors in 2.64s.

           Claude python -m pytest:
           0 passed, 9 failed, 241 errors.

           Local git status --short:
           Only app/repository.py and
           prompts/06-task1-repository.txt listed.

           git diff --no-index /dev/null app/repository.py:
           Confirmed a new 152-line repository module.

           git diff a5-tests-locked -- tests/acceptance/:
           No output; locked tests unchanged.

           git diff HEAD -- frontend/ docs/spec.md AGENTS.md:
           No output; protected files unchanged.

           Local python3 tools/check_layers.py:
           Layer check FAILED:
             L4: app/main.py is missing
             L4: app/routes.py is missing
             L4: app/service.py is missing
             L4: app/models.py is missing

           These four missing modules are expected at
           this stage of the approved implementation plan.

           Local python3 -m pytest tests/acceptance -q --tb=no:
           0 passed, 9 failed, 241 errors in 2.20s.

           All acceptance tests reported:
           ModuleNotFoundError: No module named 'app.main'.

           git diff --check:
           No output for tracked changes.

evidence:  app/repository.py;
           docs/plan.md, Task 1;
           evidence/06-task1-repository.md;
           prompts/06-task1-repository.txt;
           rules R1, R2, R6, R7, R8 and R10;
           decisions D2, D5 and D6;
           layer rules L1-L5;
           a5-tests-locked (250 acceptance tests).

risk:      Repository-level checks passed, but the complete
           backend has not yet been implemented.

           Task 2 must enforce room existence, input
           validation, error precedence and the specified
           API-level errors.

           Task 3 must verify API integration, concurrent
           booking protection, database persistence and
           isolation through the locked acceptance tests.

           The four L4 violations and 250 unsuccessful
           acceptance tests are expected because the
           remaining backend modules do not yet exist.

           The daily booking limit remains intentionally
           excluded until Part 8.

## Entry 4A: Review

artifact:  app/repository.py (reviewed);
           evidence/06-task1-repository.md;
           prompts/06-task1-review.txt
           commit c06b87f

tool:      ChatGPT, GPT-6.2,
           2026-11-28, independent AI reviewer

prompts:   prompts/06-task1-review.txt

review:    Reviewed Claude's
           repository implementation against the approved
           Task 1 plan, specification and backend rules.

           The review confirmed that SQL is isolated in
           the repository layer and that connections are
           opened and closed separately for each operation.

           Reviewed the database schema, room
           initialization, parameterized SQL, booking
           retrieval, integer range guards, transaction
           handling and cancellation behavior.

           The overlap condition correctly rejects
           conflicting bookings while allowing bookings
           that touch at their start or end times.

           Accept Claude's two
           additional implementation choices concerning
           the quoted SQL column and out-of-range filters.

           No blocking findings were identified.

           I reviewed the findings and accepted the
           repository implementation without requesting
           further code changes.

checks:    Independently inspected the uploaded
           app/repository.py source file.

           Executed repository-level checks using a
           disposable SQLite database.

           Concurrent booking experiment:
           8 simultaneous identical booking requests.
           1 successful insertion.
           7 overlapping requests rejected.
           Exactly 1 booking persisted.

           Additional independent checks passed:
           - Repeated room initialization.
           - Touching bookings.
           - Booking deletion.
           - Booking ID nonreuse.
           - Out-of-range integer handling.

           An earlier independent verification attempt
           contained an incorrect function call that
           omitted the database path argument.

           The verification script was corrected and
           the independent checks completed successfully.
           No repository source changes were necessary.

           Reviewed the local Git output:
           Locked tests and protected files unchanged.

           Reviewed local layer checker output:
           Four expected L4 violations only.

           Reviewed local pytest output:
           0 passed, 9 failed, 241 errors in 2.20s.
           All reported missing app.main.

evidence:  evidence/06-task1-repository.md;
           prompts/06-task1-review.txt;
           app/repository.py;
           docs/plan.md, Task 1;
           decisions D2, D5 and D6;
           independent eight-thread concurrency experiment;
 

risk:      The independent repository checks do not
           establish complete API-level correctness.

           Service-level validation and HTTP error
           translation remain unimplemented.

           Concurrent requests through the HTTP interface,
           database isolation and restart behavior must
           still pass the locked acceptance tests.

## Entry 5: Part 6 — Task 2: Models and service implementation

artifact:  app/models.py;
           app/service.py;
           evidence/06-task2-service.md
           commit 2fc01a2

tool:      Claude Code, 2.1.332, Opus 5.5,
           2026-11-28, main agent

prompts:   prompts/06-task2-service.txt

review:    Claude implemented Task 2 of docs/plan.md by
           creating app/models.py and app/service.py.

           I reviewed the implementation with independent
           AI assistance.

           The models module defines a frozen NewBooking
           dataclass containing the five required booking
           fields.

           The service module implements rules R1-R9
           without introducing SQL or HTTP handling.

           I confirmed that booking validation follows
           the required R9 precedence:

           R3 -> R4 -> R5 -> R6 -> R7.

           The implementation preserves strict JSON
           integer validation under D1, integer range
           handling under D2, name normalization under
           D3 and GET validation precedence under D4.

           Independent review identified one finding:

           F1: The textual integer parsing fallback
           accepted certain control characters that
           Python int() rejects.

           I requested a localized correction to
           parse_textual_int() while preserving the
           approved IC1 and IC2 implementation choices.

           Claude corrected the fallback by using int()
           to validate a shortened probe containing the
           distinct whitespace and digit characters.

           The correction preserves valid Unicode digits,
           signs, underscores and long leading-zero
           identifiers without changing Python's global
           integer conversion limit.

           I reviewed and accepted the corrected
           implementation.

           No additional business rules, API error codes
           or external dependencies were introduced.

           Claude stopped after Task 2 without implementing
           Task 3 or committing changes.

checks:    Claude Task 2 smoke checks:
           All 77 original checks passed again.

           F1 regression checks:
           All 58 checks passed.

           Claude reported zero mismatches in its
           exhaustive Unicode character comparison.

           Rejected service calls left the database
           unchanged.

           Python integer conversion limit:
           4300 before and after verification.

           Claude python -m pytest:
           0 passed, 9 failed, 241 errors.

          
           Local python3 tools/check_layers.py:
           Layer check FAILED:
             L4: app/main.py is missing
             L4: app/routes.py is missing

           The ledger whitespace warning must be resolved
           before committing.

evidence:  app/models.py;
           app/service.py;
           docs/plan.md, Task 2;
           evidence/06-task2-service.md;
           prompts/06-task2-service.txt;
           rules R1-R9;
           decisions D1-D4;
           implementation choices IC1 and IC2;
           F1 correction and regression checks;
           layer rules L1-L5;
           a5-tests-locked (250 acceptance tests).

risk:      Service-level smoke checks passed, but HTTP
           integration remains unimplemented.

           Task 3 must correctly decode JSON requests,
           translate RuleViolation into the specified
           HTTP status and error response, and implement
           the application factory and static file routes.

           API-level concurrency, persistence and
           database isolation must still be verified
           through the locked acceptance tests.

           The two L4 violations and 250 unsuccessful
           acceptance tests are expected because the
           remaining backend modules do not yet exist.

           The daily booking limit remains intentionally
           excluded until Part 8.

## Entry 5A: Models and service implementation review

artifact:  app/models.py (reviewed);
           app/service.py (reviewed);
           evidence/06-task2-service.md;
           prompts/06-task2-review.txt
           commit 2fc01a2

tool:      ChatGPT, GPT-6.2,
           2026-11-28, independent AI reviewer

prompts:   prompts/06-task2-review.txt


review:    Reviewed Claude's
           Task 2 implementation against the approved
           plan, specification and backend rules.

           The review confirmed that the models module
           contains the required request data shape and
           that the service contains business logic
           without SQL or HTTP dependencies.

           Reviewed request validation, calendar
           dates, booking names, time restrictions,
           room existence, overlap handling, cancellation
           and error precedence.

           The review confirmed that strict POST integer
           validation rejects Boolean, floating-point
           and string room identifiers.

           Independent execution identified one finding:

           F1: The textual integer parser accepted
           certain control characters that Python int()
           rejects.

           The original parser returned integer 1 for
           "\x1c1" and "1\x1f", although Python int()
           raises ValueError for both inputs.

           I submitted the correction prompt to Claude.

           Claude revised the integer parser to validate
           a shortened probe using Python int() before
           normalizing long integer strings.

           Reviewed the revised source and
           independently verified the corrected behavior.

           F1 was resolved, and no additional blocking
           findings were identified.

checks:    Independently inspected the original uploaded
           app/models.py and app/service.py files.

           Independent service checks confirmed:
           - Four rooms initialized.
           - Valid booking creation.
           - Name trimming.
           - Strict Boolean room ID rejection.
           - Invalid calendar date rejection.
           - R3 before R4 precedence.
           - R4 before R5 precedence.
           - R5 before R6 precedence.
           - Out-of-range room rejection.
           - Overlap rejection.
           - Unchanged booking state after six
             rejected calls.
           - Long integer normalization.
           - Cancellation using a long identifier.

           Independently reproduced F1 using the
           original textual integer parser.

           Reviewed the revised app/service.py file.

           Reviewed Claude's reported results:
           77 original smoke checks passed.
           58 F1 regression checks passed.

           Reviewed the local Git output:
           Repository, locked tests, frontend,
           specification, plan and AGENTS.md unchanged.

           Reviewed local pytest output:
           0 passed, 9 failed, 241 errors in 1.73s.

evidence:  evidence/06-task2-service.md;
           prompts/06-task2-review.txt;
           app/models.py;
           app/service.py;
           docs/plan.md, Task 2;
           rules R1-R9;
           decisions D1-D4;
           implementation choices IC1 and IC2;
           F1 independent reproduction;
           12 independent parser regression checks;
           user-provided local verification transcript.

risk:      Independent service-level verification does
           not establish complete API-level correctness.

           The independent execution environment used
           Python 3.13.5, while the local project uses
           Python 3.12.

           Claude's exhaustive Unicode comparison was
           reviewed as reported evidence but was not
           independently repeated by ChatGPT.

           HTTP error translation, JSON decoding,
           concurrency, persistence and database
           isolation require Task 3 verification.


## Entry 6: Part 6 — Task 3: Routes and application implementation

artifact:  app/routes.py;
           app/main.py;
           evidence/06-task3-routes.md;
           evidence/page-bookings.png;
           evidence/page-overlap.png;
           evidence/page.png
	   commit 577944c

tool:      Claude Code, 2.1.332, Opus 5.5,
           2026-11-28, main agent

prompts:   prompts/06-task3-routes.txt

review:    Claude implemented Task 3 of docs/plan.md by
           creating app/routes.py and app/main.py.

           I reviewed both implementation files.

           The routes module translates HTTP requests
           into service calls and service results into
           HTTP responses without introducing business
           logic or SQL.

           I confirmed that the implementation maps all
           six specification-defined error codes to
           their required HTTP status codes.

           Error responses contain exactly two fields:
           error and message, as required by R9.

           POST requests use strict JSON decoding and
           execute service operations in a threadpool.

           DELETE requests return HTTP 204 with an
           empty response body.

           The application factory initializes the
           database and booking service using the
           supplied database path.

           Static frontend files are resolved relative
           to the application source, satisfying D7.

           Swagger, ReDoc and OpenAPI endpoints are
           disabled, satisfying IC4.

           Claude disclosed two additional implementation
           decisions:

           1. Explicit UTF-8 decoding of request bodies.

           2. Translation of JSON decoding RecursionError
              into 422 invalid_request.

           I reviewed and accepted both decisions because
           they improve request error handling without
           introducing new business rules, endpoints
           or error codes.

           Claude reported that all 250 locked acceptance
           tests passed and all architectural layer rules
           were satisfied.

           Claude did not have a browser tool available,
           so it started Uvicorn using a disposable
           database and requested human verification.

           I completed the browser walkthrough and
           captured three screenshots demonstrating
           booking creation, overlap prevention and
           cancellation.

           No locked acceptance tests, frontend files,
           previously implemented backend modules or
           specification rules were changed.

checks:    Claude python tools/check_layers.py:
           Layer check passed: L1 to L5 hold.

           Claude python -m pytest tests/acceptance:
           250 passed in 68.35s.
           0 failed, 0 errors.

           Claude python -m pytest:
           250 passed in 28.91s.
           0 failed, 0 errors.

           Claude additional HTTP spot checks:
           ALL SPOT CHECKS PASSED.

           /docs, /redoc and /openapi.json:
           HTTP 404.

           Otherwise valid JSON containing NaN,
           Infinity or -Infinity:
           HTTP 422 invalid_request.
           Existing bookings remained unchanged.

           Invalid UTF-8 and excessively nested JSON:
           HTTP 422 invalid_request.

           GET with 5000 leading zeros followed by 1:
           HTTP 200 with room 1 bookings.

           POST with a 5000-digit room identifier:
           HTTP 404 room_not_found.

           DELETE with a 5000-digit booking identifier:
           HTTP 404 booking_not_found.

           Successful DELETE:
           HTTP 204 with an empty response body.

           Local source review:
           app/routes.py contains 99 new lines.
           app/main.py contains 38 new lines.

           git diff HEAD -- app/repository.py
           app/models.py app/service.py:
           No output; previous modules unchanged.

           git diff a5-tests-locked -- tests/acceptance/:
           No output; locked tests unchanged.

           git diff HEAD -- frontend/ docs/spec.md
           docs/plan.md AGENTS.md:
           No output; protected files unchanged.

           Local python3 tools/check_layers.py:
           Layer check passed: L1 to L5 hold.

           Local python3 -m pytest tests/acceptance -q:
           250 passed in 29.69s.
           0 failed, 0 errors.

           Local python3 -m pytest -q:
           250 passed in 29.22s.
           0 failed, 0 errors.

           git diff --check:
           No output.

           Manual browser verification:

           Opened RoomBook at localhost:8000.

           Confirmed all four rooms and their correct
           seating capacities were displayed.

           Selected booking date 2031-03-14.

           Created booking A:
           Quiet Room A, Alice, 09:00-10:00.

           Created booking B:
           Quiet Room A, Bob, 11:00-12:00.

           Confirmed both bookings were displayed.

           Attempted overlapping booking:
           Quiet Room A, Charlie, 09:30-10:30.

           The application displayed the expected
           overlap error, and both existing bookings
           remained unchanged.

           Cancelled Bob's booking.

           Confirmed Bob was removed and Alice's
           booking remained visible.

           Captured three screenshots:
           evidence/page-bookings.png
           evidence/page-overlap.png
           evidence/page.png

           Final screenshot size: 186 KB.

evidence:  app/routes.py;
           app/main.py;
           docs/plan.md, Task 3;
           evidence/06-task3-routes.md;
           prompts/06-task3-routes.txt;
           evidence/page-bookings.png;
           evidence/page-overlap.png;
           evidence/page.png;
           rules R1-R10;
           decisions D1-D8;
           implementation choices IC1-IC4;
           architectural rules L1-L5;
           a5-tests-locked (250 acceptance tests).

risk:      All 250 locked acceptance tests pass, but
           passing tests do not establish correctness
           for every possible input.

           Escaped unpaired Unicode surrogate characters
           in booking names may cause encoding errors
           during persistence. This potential edge case
           was identified during independent review but
           has not been reproduced.

           Formal reviewer and contract-checker subagent
           reviews remain pending until Part 7.

           The daily booking limit remains intentionally
           excluded until Part 8.

           Verification server shutdown and disposable
           database cleanup have not yet been confirmed.

## Entry 6A: Part 6 — Task 3: Review

artifact:  app/routes.py (reviewed);
           app/main.py (reviewed);
           evidence/06-task3-routes.md;
           prompts/06-task3-review.txt;
           evidence/page-bookings.png (reviewed);
           evidence/page-overlap.png (reviewed);
           evidence/page.png (reviewed)
	   commit 577944c

tool:      ChatGPT, GPT-6.2,
           2026-11-28, independent AI reviewer

prompts:   prompts/06-task3-review.txt

review:    Reviewed Claude's Task 3 implementation against the approved
           backend plan, specification and architectural
           rules.

           The review confirmed that app/routes.py
           performs HTTP translation without introducing
           SQL or booking business logic.

           Reviewed all API endpoints, error
           status mappings, response structures, raw
           request decoding, integer handling and
           cancellation response behavior.

           The review confirmed that app/main.py
           implements the required application factory,
           database initialization, service setup,
           router registration and static file serving.

           Reviewed Claude's two additional
           implementation decisions:

           1. Explicit UTF-8 decoding.

           2. Handling JSON decoding RecursionError.

           Both decisions were recommended for acceptance
           because they preserve the existing API contract
           and error response structure.

           No blocking implementation findings were
           identified.

           Identified one potential residual
           edge case involving escaped unpaired Unicode
           surrogate characters in booking names.

           This was recorded as an open risk rather
           than expanding the approved Task 3 scope.

           Reviewed Claude's reported execution
           results and my independent local Git, layer
           checker and pytest output..

           I captured and supplied all three screenshots
           for independent visual review.

checks:    Independently inspected the uploaded
           app/routes.py and app/main.py files.

           Reviewed HTTP status mapping:
           invalid_request: 422
           invalid_name: 422
           invalid_time: 422
           room_not_found: 404
           booking_not_found: 404
           overlap: 409

           Confirmed that the R9 response contains
           exactly error and message.

           Confirmed that routes.py does not import
           repository.py or execute SQL.

           Confirmed the application factory signature,
           repository-relative frontend path and disabled
           documentation endpoints.

           Reviewed Claude's reported layer check:
           L1-L5 passed.

           Reviewed Claude's reported acceptance tests:
           250 passed in 68.35s.

           Reviewed Claude's reported full pytest:
           250 passed in 28.91s.

           Reviewed Claude's reported HTTP spot checks:
           All passed.

           No failed tests or test errors.

           Reviewed Git output confirming that the
           locked acceptance tests, frontend, previous
           backend modules, specification, plan and
           AGENTS.md remained unchanged.

           Reviewed git diff --check:
           No whitespace warnings.

           Independently inspected three screenshots:

           All screenshots showed the selected booking
           date of 2031-03-14 and four rooms with the
           correct seating capacities.
           
evidence:  evidence/06-task3-routes.md;
           prompts/06-task3-review.txt;
           app/routes.py;
           app/main.py;
           docs/plan.md, Task 3;
           evidence/page-bookings.png;
           evidence/page-overlap.png;
           evidence/page.png;
           rules R1-R10;
           architectural rules L1-L5;
           
risk:      Screenshot review establishes visible
           application behavior but does not independently
           establish raw HTTP status codes or database
           transaction guarantees.

           Those guarantees are supported separately
           by the automated acceptance test results.

           The potential Unicode surrogate encoding
           issue remains untested.

## Entry 7 — Read-only reviews and individual correction

artifact:  evidence/review.md;
           evidence/contract-check.md;
           app/service.py;
           evidence/07-review-audit.md
           fix commit 1ed204e

tool:      Claude Code, 2.1.332, Opus 5.5,
           2026-11-28, main agent,
           reviewer and contract-checker subagents

prompts:   prompts/07-read-only-reviews.txt

           Run both read-only reviews in parallel,
           preserve their original reports, reproduce
           the reviewer finding, and fix only the
           accepted finding after human approval.

review:    Both subagents ran in parallel. The reviewer
           completed in 1 minute and 2 seconds, and
           the contract-checker completed in 40 seconds.

           The reviewer reported one minor R9 finding
           and no blocking findings.

           The contract-checker reported 29 matching
           items out of 30, with one intentional
           mismatch involving daily_limit.

           I reviewed both original reports before
           authorizing any implementation changes.

           I accepted reviewer finding 1 after Claude
           reproduced the UnicodeEncodeError caused by
           an unpaired Unicode surrogate in booked_by.

           The original request returned HTTP 500 with
           a plain-text response instead of the error
           structure required by R9.

           I approved treating an unpaired surrogate
           in a required string field as invalid
           request data under R3, returning HTTP 422
           with error code invalid_request.

           I reviewed the correction in service.py.
           It adds a Unicode validation helper and
           invokes it during R3 validation, before
           R4 through R7.

           The correction preserves D3 name processing,
           valid Unicode characters, ignored extra
           fields and existing validation precedence.

           I rejected contract-checker item 28:
           Not in the spec. The daily booking limit
           is documented in Section 7 as "Proposed,
           not built" (Q1) and is intentionally
           deferred until Part 8.

           No other implementation changes were
           authorized.

checks:    Claude Code reported:

           ALL SURROGATE REGRESSION CHECKS PASSED
           37 regression checks passed.

           Rejected requests preserved database rows
           and the booking ID counter.

           I independently ran:

           python3 tools/check_layers.py:
           Layer check passed: L1 to L5 hold.

           python3 -m pytest tests/acceptance -q:
           250 passed in 29.88s.

           python3 -m pytest -q:
           250 passed in 30.56s.

           git diff a5-tests-locked -- tests/acceptance/:
           No differences.

           git diff HEAD -- frontend/ docs/spec.md
           docs/plan.md AGENTS.md:
           No differences.

           git diff HEAD -- app/repository.py
           app/models.py app/routes.py app/main.py:
           No differences.

           git diff --check:
           No whitespace errors.

           git diff --cached --check:
           No whitespace errors.

           git diff --cached --stat:
           app/service.py, 11 insertions.

           The individual correction was committed
           as 1ed204e.

evidence:  evidence/review.md preserves the original
           reviewer findings.

           evidence/contract-check.md preserves the
           original contract-checker findings.

           evidence/07-review-audit.md records the
           reproduction, human decisions, correction
           review and verification results.

           R3: Required string validation.
           R4: Existing name validation preserved.
           R9: Correct error response and unchanged
           database state after rejected requests.

           Commit 1ed204e:
           Fix reviewer finding 1: Reject unpaired
           Unicode surrogates.

risk:      The original specification did not explicitly
           define unpaired Unicode surrogate handling.
           The selected interpretation was approved
           during human review.

           The surrogate regression checks were run
           separately and were not added to the locked
           acceptance suite.

           The daily booking limit remains intentionally
           unimplemented until Part 8.

           No blocking findings remain in either
           original review report.

## Entry 7A — Independent review of Part 7 findings

artifact:  evidence/review.md;
           evidence/contract-check.md;
           app/service.py;
           evidence/07-review-audit.md
           fix commit 1ed204e

tool:      ChatGPT, GPT-6.2, 2026-11-28,
           supplementary independent review

prompts:   prompts/07-review-audit.txt

           Review both subagent reports, assess the
           findings against the current specification,
           evaluate the reproduced defect, and review
           the proposed implementation correction.

review:    I used AI to independently assess both
           read-only subagent reports before approving
           implementation changes.

           Agreed that reviewer finding
           represented a potential R9 violation and
           recommended reproducing it before making
           a correction.

           After Claude reproduced the HTTP 500 error,
           recommended treating unpaired
           Unicode surrogates as invalid request data
           under R3 rather than an invalid name
           under R4.

           I approved this interpretation and asked
           Claude to implement the individual fix.

           Reviewed the updated service.py
           and confirmed that the new validation was
           placed in the service layer after the
           required string-type checks and before
           subsequent business rules.

           Also reviewed the preservation of
           D3 name processing, valid Unicode names,
           ignored extra fields and R3-R7 precedence.

           Rejected
           contract-checker item 28 because daily_limit
           was not defined in the current specification.

checks:    Reviewed Claude's reported 37
           surrogate regression checks and the
           reported acceptance and layer results.

           I supplied my local verification results:

           Layer check passed: L1 to L5 hold.

           Acceptance tests:
           250 passed in 29.88s.

           Full pytest suite:
           250 passed in 30.56s.

           Locked acceptance tests, frontend,
           specification, plan and other backend
           modules remained unchanged.

           The correction was committed separately
           as 1ed204e with 11 insertions in
           app/service.py.

evidence:  evidence/07-review-audit.md records the
           independent assessment, finding dispositions,
           implementation review and verification.

           prompts/07-review-audit.txt

           Reviewer finding 1:
           Accepted and fixed in commit 1ed204e.

           Contract-checker item 28:
           Rejected because it is not in the spec.

risk:      The independent execution was limited
           to the Unicode validation helper, not the
           full HTTP and database integration tests.
           The separate regression checks are not
           permanent acceptance tests.

## Entry 8 - R11 daily limit implementation

artifact:  docs/spec.md;
           tests/acceptance/test_r11_daily_limit.py;
           app/repository.py;
           app/service.py;
           app/routes.py;
           evidence/08-r11-daily-limit.md;
           evidence/page-daily-limit.png;
           evidence/page-daily-limit-after-cancel.png

           commits:
           091d96a Spec: R11 daily limit
           4671556 Test: R11
           328eb4e R11: daily limit

tool:      Claude Code, 2.1.332, Opus 5.5, main agent

prompts:   prompts/08-r11-implementation.txt

review:    I introduced R11 through three separate commits:
           specification, acceptance tests, and implementation.

           I manually added the new R11 acceptance test file
           without modifying any original locked test.

           Before implementation, I confirmed that seven
           tests failed because the backend did not enforce
           the daily booking limit.

           Claude implemented R11 in repository.py,
           service.py and routes.py.

           I reviewed and accepted the use of
           str.strip().casefold() for Unicode-aware
           case-insensitive name comparison.

           Stored and returned names retain their original
           capitalization and internal whitespace after
           trimming, as required by D3.

           I accepted the atomic transaction design in which
           the overlap check, daily-limit check and insertion
           occur within one BEGIN IMMEDIATE transaction.

           R7 remains ahead of R11 in validation precedence.

           I reviewed the four original test failures and
           determined that their Version 1 booking assumptions
           conflict with the new R11 requirement.

           I did not authorize changes to any locked test,
           frontend file or unrelated implementation.

checks:    Before implementation:
           15 tests collected in 0.02s.
           7 failed, 8 passed in 2.36s.

           After implementation:
           python3 tools/check_layers.py:
           Layer check passed: L1 to L5 hold.

           python3 -m pytest
           tests/acceptance/test_r11_daily_limit.py -q:
           15 passed in 3.02s.

           python3 -m pytest tests/acceptance -q:
           4 failed, 261 passed in 30.26s.

           python3 -m pytest -q:
           4 failed, 261 passed in 29.93s.

           git diff --check:
           No whitespace errors.

           Original locked acceptance tests:
           No differences.

           New R11 acceptance tests:
           No differences after commit 4671556.

           Implementation diff:
           3 files changed, 52 insertions,
           12 deletions.

           Browser verification:
           Two bookings for Ana and ANA were accepted
           on 2031-03-14 in different rooms.

           A third booking for ana was rejected with
           the existing daily-limit message.

           After cancellation of the first booking,
           the previously rejected booking succeeded.

evidence:  R11 daily booking limit;
           R9 validation precedence and error response;
           D3 name preservation;
           D6 atomic transaction behavior;
           15 R11 acceptance tests;
           browser rejection and cancellation screenshots;
           evidence/08-r11-daily-limit.md.

risk:      Four original locked tests retain Version 1
           assumptions that conflict with R11.

           The original tests remain unchanged, and R11
           has not been weakened to satisfy them.

           The complete test suite therefore does not
           meet the all-tests-pass requirement.

           These conflicts will be documented in REPORT.md
           and require instructor clarification.

           Unicode casefold() is broader than lower()
           for certain international characters.

           Historical Version 1 references in the original
           plan and specification decisions remain unchanged.

## Entry 8A — Implementation review

artifact:  tests/acceptance/test_r11_daily_limit.py;
           app/repository.py;
           app/service.py;
           app/routes.py;
           evidence/08-r11-daily-limit.md;
           evidence/page-daily-limit.png;
           evidence/page-daily-limit-after-cancel.png

           commits:
           091d96a Spec: R11 daily limit
           4671556 Test: R11
           328eb4e R11: daily limit

tool:      ChatGPT, GPT-6.2, 2026-11-28,
           supplementary test drafting and review

prompts:   prompts/08-r11-test-review.txt

review:    Proposed 15 acceptance test cases
           covering the daily limit, case-insensitive
           comparison, whitespace handling, cancellation,
           different dates, different people, validation
           precedence, persistence and concurrency.

           I manually added the new test file and ran
           the tests before backend implementation.

           Reviewed the uploaded Claude response
           and all three modified implementation files.

           The review confirmed that the daily-limit
           policy remains in the service layer, SQL
           remains in the repository layer, and HTTP
           error translation remains in the routes layer.

           I instructed
           Claude not to make further changes.

           Identified and reviewed the four
           original locked-test conflicts.

           I retained the original tests rather than
           changing their expected behavior or weakening
           the new specification.

           Reviewed both R11
           browser screenshots and confirmed the visible
           rejection and successful rebooking behavior.

checks:    Reviewed the pre-implementation output:
           7 failed, 8 passed in 2.36s.

           Reviewed the human-executed R11 test output:
           15 passed in 3.02s.

           Reviewed the complete acceptance suite:
           4 failed, 261 passed in 30.26s.

           Reviewed the full pytest suite:
           4 failed, 261 passed in 29.93s.

           Reviewed the successful L1-L5 layer check.

           Reviewed the empty protected-file diffs
           and the implementation change summary.
           
evidence:  R11 test coverage;
           R9 error contract and validation precedence;
           D3 and D6 preservation;
           original acceptance test preservation;
           human-executed test results;
           evidence/08-r11-daily-limit.md.

risk:      The complete acceptance suite retains four
           failures caused by Version 1 expectations.

           The supplementary review relied on uploaded
           source files, terminal output and screenshots.

artifact:  docs/adr/0001-atomic-booking-transactions.md;
           evidence/09-adr-analysis.md
           commit [SHA after commit]

## Entry 9: Architecture decision

tool:      Claude Code, 2.1.332, Opus 5.5,
           2026-11-28, main agent
	   commit 5ad00e2

prompts:   prompts/09-adr-analysis.txt

review:    Claude analyzed the existing SQLite transaction
           and confirmed that BEGIN IMMEDIATE protects
           both R7 and R11 against concurrent requests.

           The agent evaluated seven architectural
           approaches and reported 20 successful repeated
           runs of both concurrency acceptance tests.

           I reviewed the alternatives and selected the
           existing transaction-based approach because
           it satisfies D6 without additional dependencies,
           schema changes or unnecessary complexity.

           I accepted the documented lock contention and
           throughput limitations. No implementation
           change was authorized.

checks:    Agent-reported concurrency verification:
           20 runs, 2 tests passed per run.
           Total: 40 successful test executions.
	   
	   python3 -m pytest \ tests/acceptance/test_r07_overlap.py::test_r7_concurrent_identical_requests_create_one_booking \
           tests/acceptance/test_r11_daily_limit.py::test_r11_concurrent_requests_cannot_exceed_limit \ -q
	   
           ..                                                                                         [100%]
	   2 passed in 0.58s


evidence:  docs/spec.md: D6, R7, R9, R11;
           app/repository.py;
           app/service.py;
           tests/acceptance/test_r07_overlap.py;
           tests/acceptance/test_r11_daily_limit.py;
           evidence/09-adr-analysis.md.

risk:      Extreme SQLite lock contention may produce
           an unhandled database locking error.

           Cross-process concurrency has not been directly
           tested. The four previously documented locked
           acceptance test conflicts remain unchanged.

## Entry 9A: Architecture decision review
artifact:  docs/adr/0001-atomic-booking-transactions.md;
           evidence/09-adr-analysis.md
	   commit 5ad00e2

tool:      ChatGPT, GPT-6.2,
           2026-11-28, supplementary reviewer

prompts:   prompts/09-adr-review.txt

review:    Reviewed Claude's reported concurrency
           analysis, architectural alternatives and
           remaining limitations.

           The review supported retaining BEGIN IMMEDIATE
           and clarified the scope of application-level
           locks and database transaction guarantees.

checks:    Reviewed the agent-reported concurrency
           results and standalone SQLite experiment.

           Verified the original ADR template structure.

evidence:  evidence/09-adr-analysis.md;
           docs/adr/0001-atomic-booking-transactions.md;
           docs/adr/0000-template.md.

risk:      Review relies on the agent-reported execution
           results until independently verified locally.

           Lock timeout handling remains outside the
           current specification.

## Entry 10: Legacy code

artifact:  tests/legacy/test_old_format.py;
           legacy/old_format.py;
           evidence/10-legacy-baseline.txt;
           evidence/10-legacy-refactor.md
           commits 6e6341b and 045073f

tool:      Claude Code, 2.1.332, Opus 5.5,
           2026-11-28, main agent

prompts:   prompts/10-legacy-analysis.txt
           prompts/10-characterization-tests.txt
           prompts/10-legacy-refactor.txt

review:    I reviewed the original legacy implementation
           and its sample output before authorizing any
           implementation changes.

           The main agent identified normal behavior,
           incorrect outputs, unusual parsing behavior
           and exceptions.

           I approved 38 characterization test functions,
           parameterized into 80 test cases, including
           15 BUG comments.

           I used the main agent rather than the
           test-writer because characterization tests
           derive expected values from existing behavior
           rather than the specification.

           I verified the characterization tests against
           the unchanged implementation and committed
           them before authorizing the refactoring.

           I reviewed the refactored implementation,
           including type hints, docstrings, named
           constants and removal of repeated split calls.

           I accepted the first refactor because no
           behavioral differences were observed.

checks:    Before refactoring:
           python -m pytest tests/legacy -v
           80 passed in 0.18s.

           After refactoring:
           python -m pytest tests/legacy -v
           80 passed in 0.14s.

           python tools/check_layers.py
           Layer check passed: L1 to L5 hold.

           python -m pytest
           4 failed, 341 passed in 21.58s.

           The four failures are the previously
           documented locked acceptance test conflicts
           introduced by R11.

           Sample CSV output comparison:
           No differences.

           Characterization test comparison:
           No differences.

           Locked acceptance test comparison:
           No differences.

           Backend and frontend comparison:
           No differences.

           git diff --check:
           No output.

           Claude additionally reported:
           40,007 to_24h differential comparisons.
           161,280 parse_old_row differential comparisons.
           Zero observed differences.

           git status --short:
           Clean after commit.

evidence:  Characterization tests committed in 6e6341b
           before implementation changes.

           Refactored implementation committed in
           045073f.

           Both commits pushed to origin/main.

           evidence/10-legacy-baseline.txt
           evidence/10-legacy-refactor.md

risk:      Existing legacy bugs remain intentionally
           preserved.

           Characterization and differential testing
           provide strong evidence of behavior
           preservation but cannot prove equivalence
           for every possible input.

           The four existing R11 acceptance test
           conflicts remain unresolved.

## Entry 10A: Legacy code review

artifact:  tests/legacy/test_old_format.py;
           legacy/old_format.py;
           evidence/10-legacy-refactor.md
           commits 6e6341b and 045073f

tool:      ChatGPT, GPT-6.2,
           2026-11-28, supplementary review

prompts:   prompts/10-legacy-review.txt

review:    Review the legacy analysis,
           characterization tests and refactored
           implementation.

           Recommended additional cases covering
           whitespace, malformed inputs, Unicode names,
           ignored components and exception classes.

           Reviewed the 379-line characterization
           test file and found no blocking issues.

           The refactoring review confirmed that the
           implementation retained indexing rather than
           tuple unpacking, preserving exception classes
           and ignored extra components.


checks:    Static review of both uploaded Python files.

           Reviewed Claude's reported test results and
           differential comparisons.

           Reviewed verification results:
           80 legacy tests passed before refactoring.
           80 legacy tests passed after refactoring.
           Layer checker passed.
           Sample output remained unchanged.
           Protected file comparisons were empty.

           Full suite:
           341 passed, 4 previously documented failures.

evidence:  evidence/10-legacy-refactor.md
           prompts/10-legacy-review.txt
           commits 6e6341b and 045073f

risk:      Existing legacy bugs and four R11 test
           conflicts remain documented.

## Entry 11: Final assignment verification

artifact:  REPORT.md;
           LEDGER.md;
           evidence/11-final-verification.md

tool:      ChatGPT, GPT-6.2,
           2026-11-28, supplementary review

prompts:   prompts/11-final-verification-review.txt

review:    I executed the final assignment checker
           and reviewed its results.

           The initial checker reported two failures:
           the previously documented acceptance test
           conflicts and an incorrect prompt file
           reference in LEDGER.md.

           I reviewed the ledger formatting and prompt
           reference issues and reran the checker.

           The prompt reference failure was resolved.

           I retained the original locked acceptance
           tests and the R11 implementation rather
           than changing the tests or weakening the
           approved business rule.

checks:    python tools/check.py

           Initial run:
           2 checks failed.

           Final pre-tag run:
           1 check failed.

           Acceptance tests:
           261 passed, 4 failed.

           Legacy characterization tests:
           80 passed on the original implementation.
           80 passed on the refactored implementation.

           python tools/check_layers.py:
           Layer check passed: L1 to L5 hold.

           Original locked acceptance tests:
           Unchanged since a5-tests-locked.

           Ledger:
           20 detected entries, 19 complete,
           before adding this entry.

           All prompt file references passed.

           git diff --check:
           No output during the initial verification.

evidence:  evidence/11-final-verification.md
           evidence/08-r11-daily-limit.md
           evidence/10-legacy-refactor.md
           REPORT.md, Question 2

risk:      Four original locked acceptance tests
           remain incompatible with R11.

           The all-tests-pass requirement remains
           unsatisfied.