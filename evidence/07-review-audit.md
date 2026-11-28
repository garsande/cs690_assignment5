# Part 7 — Review audit

## Original reports and scope

- `evidence/review.md`: reviewer ran in parallel with contract-checker, finished in 1m 2s; one minor R9 finding, no blocking findings.
- `evidence/contract-check.md`: finished in 40s; 29 of 30 items matched, item 28 was an intentional mismatch.
- Main agent reported saving both reports as returned, except removal of tool-added two-space indentation. Neither subagent ran tests or edited implementation.

## Finding dispositions

| Finding | Decision | Resolution |
|---|---|---|
| Reviewer finding 1: unpaired surrogate causes non-R9 HTTP 500 | Fixed | `1ed204e` — R3 rejects surrogate code points in required string fields with 422 `invalid_request`. |
| Contract-checker item 28: `daily_limit` | Rejected | Not in the spec. Section 7 lists it as Proposed, not built (Q1); deferred until Part 8. |

The chosen interpretation treats malformed Unicode as R3 request data, not an R4 name-length failure. The original spec did not explicitly settle this edge case. No new error code or business rule was introduced. The frontend's unused room filter, unread date field and HTML maxlength of 60 are not defects.

## Reproduction (Claude-reported)

TestClient with a disposable database and raw JSON containing an escaped lone high surrogate in booked_by returned HTTP 500, plain text `Internal Server Error`, content type `text/plain; charset=utf-8`. With exceptions enabled, the underlying exception was UnicodeEncodeError at the SQLite insert. The seed row `(1, 4, '2031-03-15', '20:00', '21:00', 'Seed')` and sequence `[('bookings', 1)]` remained unchanged, including after a second attempt. Valid international names, emoji and escaped valid surrogate pairs succeeded; 40 emoji succeeded and 41 returned 422 invalid_name. Temporary database deletion was reported.

## Correction and review

Only `app/service.py` changed: 11 insertions. `_has_unpaired_surrogate` checks U+D800–U+DFFF. The new check runs after required string type checks and before date/time checks, R4–R7. Extra fields remain ignored; D3 trimming and length remain unchanged. Valid escaped pairs are combined by JSON decoding. Independent source inspection found no blocking issue. A separate execution of the extracted helper passed 10/10 cases: high, low, embedded and reversed surrogates; decoded valid pair; José Ñúñez; 李小龍; emoji; family emoji sequence; empty string. This is a helper-only check, not independent HTTP or full-suite execution.

## Claude-reported checks

37 surrogate regression checks passed, including required fields, precedence, ignored extra keys/values, valid international names, 40/41 emoji, database rows and ID counter unchanged after rejections, GET and DELETE. Earlier smoke, F1 and spot checks reported passing. Layer checker exited 0; acceptance 250 passed in 27.38s; full pytest 250 passed in 27.51s. Disposable database deleted as reported.

## Local checks (provided terminal output)

- `git status --short`: only service.py modified and two reports plus prompt untracked.
- `git diff -- app/service.py`: two insertion hunks, 11 lines total.
- `git diff a5-tests-locked -- tests/acceptance/`: empty.
- `git diff HEAD -- frontend/ docs/spec.md docs/plan.md AGENTS.md`: empty.
- `git diff HEAD -- app/repository.py app/models.py app/routes.py app/main.py`: empty.
- `python3 tools/check_layers.py`: Layer check passed: L1 to L5 hold.
- `python3 -m pytest tests/acceptance -q`: 250 passed in 29.88s.
- `python3 -m pytest -q`: 250 passed in 30.56s.
- `git diff --check` and `git diff --cached --check`: no output.
- `git diff --cached --stat`: app/service.py, 11 insertions.
- Commit `1ed204e` — Fix reviewer finding 1: Reject unpaired Unicode surrogates.
- Post-commit status: only original reports and review prompt untracked.

## Limitations and follow-up

Claude execution results are reported. No permanent regression test was added; the locked suite remains unchanged. The exact original prompts are retained in the existing Claude prompt file; REPORT.md Q4 must record both dispositions. The documentation commit and remote push are pending at the time of this audit.
