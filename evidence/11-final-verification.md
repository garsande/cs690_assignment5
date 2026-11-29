# Part 11 — Final verification

Repository: `garsande/cs690_assignment5`

## Initial checker run

Ran `python tools/check.py`. Two checks failed: acceptance tests (261 passed, 4 failed or errored) and the prompt reference `prompts/04-acceptance-test-review.txt.` (trailing period). The ledger was reported as 19 entries, 18 complete. The submission tag was not yet created.

Additional checks: `python tools/check_layers.py` passed L1–L5; `python -m pytest tests/legacy -q` returned 80 passed in 0.12s; `python -m pytest tests/acceptance -q` returned 4 failed, 261 passed in 21.49s. The locked-test comparison excluding the new R11 file and `git diff --check` produced no output. `git tag --list` showed `a5-tests-locked`.

## Documentation correction and rerun

The prompt reference punctuation and ledger heading formatting were reviewed. The subsequent checker output confirms the prompt-reference failure is resolved. No backend or locked-test change is needed to resolve this documentation issue.

## Final pre-tag checker output

```text
python tools/check.py
== Instructions and agents (Parts 1 and 2)
[ OK ] AGENTS.md, Backend rules: 9 lines (at least 6)
[ OK ] CLAUDE.md imports @AGENTS.md
[ OK ] .claude/agents/test-writer.md: name='test-writer', tools=['Read', 'Grep', 'Glob', 'Edit', 'Write', 'Bash']
[ OK ] .claude/agents/reviewer.md: name='reviewer', tools=['Read', 'Grep', 'Glob']
[ OK ] .claude/agents/contract-checker.md: name='contract-checker', tools=['Read', 'Grep', 'Glob']
== Lock (Part 4)
[ OK ] tag a5-tests-locked exists
[ OK ] deny rules for tests/acceptance/ and frontend/ in your permission file
[ OK ] the same deny rules are in the commit tagged a5-tests-locked
[ OK ] no backend code at a5-tests-locked
[ OK ] at the lock: a test for each of R1 to R10
[ OK ] at the lock: 250 tests (at least 20)
[ OK ] at the lock: every test fails or errors (0 passed)
[ OK ] locked test files unchanged since the lock
[ OK ] evidence/permission-denied.md filled in
== Plan and build (Parts 5 and 6)
[ OK ] docs/plan.md has Task 1, Task 2, Task 3 and Not in this change headings
[ OK ] 4 commits change app/ between the lock and the R11 code (at least 3)
[ OK ] layer check: Layer check passed: L1 to L5 hold.
[FAIL] acceptance tests on your backend: 261 passed, 4 failed or errored
[ OK ] evidence/page.png is a PNG screenshot
== Reviews (Part 7)
[ OK ] evidence/review.md holds a report
[ OK ] evidence/contract-check.md holds a report
== Spec change (Part 8)
[ OK ] docs/spec.md has 'R11. Daily limit' and daily_limit
[ OK ] the spec commit comes before the code commit
[ OK ] the test commit comes before the code commit
[ OK ] 15 tests named test_r11_... (at least 3)
[ OK ] 8 decisions D1, D2, ... in spec section 7 (at least 3)
== ADR (Part 9)
[ OK ] docs/adr/0001-atomic-booking-transactions.md has Status and all sections
== Legacy (Part 10)
[ OK ] 80 characterization tests in tests/legacy (at least 8)
[ OK ] they pass on your refactored file: 80 passed in 0.11s
[ OK ] they pass on the original file: 80 passed in 0.13s
[ OK ] legacy/old_format.py has been refactored
[ OK ] the characterization tests were committed before the refactor
[ OK ] type hints on every function
== Report and ledger (Part 11)
[ OK ] LEDGER.md: 20 entries, 19 with all seven fields (at least 8)
[ OK ] every entry names a prompt file that exists
[ OK ] REPORT.md has your name
[ -- ] tag a5-submit (add it last, then push with tags)

1 check(s) failed.
```

## Remaining failure and disposition

The four failures identified in the preceding human acceptance run are:

- `tests/acceptance/test_r02_list_bookings.py::test_r2_ordered_by_room_id_then_start`
- `tests/acceptance/test_r02_list_bookings.py::test_r2_room_filter_returns_only_that_room`
- `tests/acceptance/test_r07_overlap.py::test_r7_gap_filled_between_two_bookings_is_allowed`
- `tests/acceptance/test_r07_overlap.py::test_r7_overlap_with_one_of_several_bookings_is_overlap`

These tests attempt a third booking for the same person and date, which R11 now rejects. The earlier human decision was to preserve the locked tests and the R11 implementation, disclose the conflicts in REPORT.md Question 2, and not skip or weaken tests. See `evidence/08-r11-daily-limit.md` and commits `091d96a`, `4671556`, `328eb4e`. The all-tests-pass requirement remains unsatisfied and may affect grading.

## Verification scope

Reviewed the output, the checker confirms the report name, not the completeness of all eight answers. One detected ledger entry remains incomplete although the threshold passes. Final report review, final commit, submission tag, remote verification and Canvas submission are not certified by this pre-tag record. 
