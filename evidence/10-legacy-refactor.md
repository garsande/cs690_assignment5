# Part 10 — Legacy characterization and refactoring evidence

Date: 2026-11-28 (local project session)  
Repository: `garsande/cs690_assignment5`  
Agent: Claude Code, 2.1.332, Opus 5.5
Supplementary review: ChatGPT, GPT-6.2

## 1. Objective and commit sequence

Pin the current behavior of `legacy/old_format.py`, including incorrect results and exceptions, before making readability-only changes. Unlike acceptance tests, characterization tests take expected values from the existing implementation, not the specification. The main agent was used instead of the test-writer for this reason.

| Commit | Purpose |
|---|---|
| `6e6341b` | Characterization tests for old_format |
| `045073f` | Refactor old_format |

The user supplied a final clean `git status --short` and a log showing `045073f (HEAD -> main, origin/main)` immediately above `6e6341b`. Remote status is based on that supplied log, not a fresh remote inspection.

Prompt records: `prompts/10-legacy-analysis.txt`, `prompts/10-characterization-tests.txt`, `prompts/10-legacy-refactor.txt`; supplementary review record: `prompts/10-legacy-review.txt` (reconstructed summary, not a verbatim transcript).

## 2. Original behavior and baseline

The original sample was executed with `python -m legacy.old_format legacy/old_bookings.csv` and saved in `evidence/10-legacy-baseline.txt`.

```text
{'room_id': 1, 'date': '2031-03-14', 'start': '09:00', 'end': '10:30', 'booked_by': 'Ana'}
{'room_id': 2, 'date': '2031-03-14', 'start': '13:00', 'end': '14:00', 'booked_by': 'Bo chen'}
{'room_id': 3, 'date': '2031-12-01', 'start': '10:00', 'end': '11:30', 'booked_by': 'Priya'}
{'room_id': 4, 'date': '2031-03-02', 'start': '08:30', 'end': '10:00', 'booked_by': 'Lee'}
{'room_id': 1, 'date': '2031-03-15', 'start': '24:30', 'end': '14:00', 'booked_by': 'Sam'}
{'room_id': 2, 'date': '2031-03-15', 'start': '03:00', 'end': '04:00', 'booked_by': 'Mia'}
{'room_id': 3, 'date': '2031-03-16', 'start': '09:5', 'end': '10:00', 'booked_by': 'Omar'}
```

## 3. Review decisions before locking characterization behavior

The supplementary review recommended preserving literal space splitting, case-sensitive PM recognition, unchecked minutes and dates, ignored extra components, Unicode capitalization and exact exception classes. Additional probes covered repeated spaces, tabs, negative hours, missing fields, non-string values and the full CLI output. Exceptions were pinned without BUG comments unless a wrong result was being characterized; Unicode capitalization was preserved without treating the backend's D3 rule as a legacy specification. The resulting test file contains 38 test functions, 80 collected cases and 15 `# BUG: pinned, not fixed` comments. Expected values are fixed literals; row assertions compare complete dictionaries. The review found no blocking test issue. Claude's initial reverse-order invocation had a shell quoting problem with test IDs containing spaces; Claude reported correcting it and passing the reverse-order run.

## 4. Refactoring review and disposition

Accepted the first refactor. Both functions have annotations and docstrings; repeated splits are cached; nine named constants replace magic values. Indexing and evaluation order are preserved rather than using tuple unpacking, which could change exceptions or reject extra components. No new dependency was introduced. The uploaded final source was reviewed, not merely the intermediate edit display. Minor non-blocking documentation issues remain: the module docstring still says there are no tests, and the comment about runs of spaces is imprecise. No further correction cycle was requested.

Claude reported 40,007 time comparisons and 161,280 row comparisons against the original, checking return values or exception classes and messages, with zero differences. These 201,287 comparisons were not independently reproduced by ChatGPT. They are finite evidence, not a proof of equivalence for arbitrary Python objects.

## 5. Verification and final results

### Verification before refactoring

```text
Command:
  python -m pytest tests/legacy -v

Result:
  80 collected, 80 passed in 0.18s.

Command:
  python tools/check_layers.py

Result:
  Layer check passed: L1 to L5 hold.

Protected file verification:
  Original legacy implementation unchanged.
  Backend and frontend unchanged.
  Locked acceptance tests unchanged.
  git diff --check produced no output.

Commit:
  6e6341b Characterization tests for old_format

Working directory:
  Clean after commit.
```

### Before-and-after verification summary

| Check | Before refactor | After refactor |
|---|---|---|
| `python -m pytest tests/legacy -v` | 80 passed in 0.18s | 80 passed in 0.14s |
| `python tools/check_layers.py` | L1–L5 hold | L1–L5 hold |
| Full suite | Agent reported 341 passed, 4 failed | Human: 341 passed, 4 failed in 21.58s |
| Sample output diff | Baseline recorded | Empty |
| Characterization test diff | New tests committed | Empty against `6e6341b` |
| Backend/frontend/acceptance diff | Empty | Empty against `6e6341b` |
| Original locked acceptance diff | Empty | Empty (excluding new R11 file) |
| `git diff --check` | Empty | Empty |

The four existing failures are not new legacy regressions. They are the previously documented Version 1 acceptance-test conflicts with R11: the test setup attempts a third booking for the same person on the same date. The original tests remain unchanged.

- `test_r02_list_bookings.py::test_r2_ordered_by_room_id_then_start`
- `test_r02_list_bookings.py::test_r2_room_filter_returns_only_that_room`
- `test_r07_overlap.py::test_r7_gap_filled_between_two_bookings_is_allowed`
- `test_r07_overlap.py::test_r7_overlap_with_one_of_several_bookings_is_overlap`

The full-suite all-pass requirement remains unsatisfied. No test was skipped, weakened or edited to conceal these conflicts. The legacy-specific completion criteria are satisfied by the supplied results and commit order. Existing legacy bugs are deliberately retained; before a real bug fix, establish intended behavior and downstream dependencies, inspect historical data, and obtain approval for a separate behavior change.

## 6. Final commit evidence (user-supplied)

```text
git status --short
# No output
045073f (HEAD -> main, origin/main) Refactor old_format
6e6341b Characterization tests for old_format
729da02 Update ADR commit reference in ledger
5ad00e2 ADR 0001
```

## 7. Supporting transcripts

The following appendices retain the supplied analysis, test creation and human verification logs. Terminal control sequences are removed for readability. The refactoring response is recorded as a faithful summary because the complete tool execution transcript was not supplied as a separate file. 

### A. Claude analysis response

````text
 Listed 1 directory, ran 1 shell command

Now I'll probe both functions with a range of inputs, importing the unchanged module (nothing written to the repo).

  Ran 1 shell command

I ran the unchanged legacy/old_format.py (identical to HEAD) on the sample CSV and about 65 direct inputs. Every value below is what the code actually returned or raised. I created and edited no files, and nothing is committed.

There is no spec for this module, so "intended" means what a converter "into the format of the new backend" would reasonably produce: 24-hour HH:MM and YYYY-MM-DD. That's my inference, and you decide what counts as a bug.

1. What each function does

to_24h(text)
1. Strips the outer whitespace and splits on single spaces (" "), not on any whitespace.
2. The hour is int() of the text before the first :. The minutes are the text after it, kept as a raw string with no padding or check.
3. Adds 12 to the hour only if the second word is exactly "PM", upper case.
4. Returns the hour padded to two digits, ":" and the raw minutes.

parse_old_row(row)
- Looks up the room in ROOMS by exact name after stripping.
- Splits the day on / as month, day, year.
- A 2-digit year gets "20" in front. The month and day are padded to two digits. Nothing is validated.
- For the name, it strips the whitespace, then upper-cases only the first character.
- It converts from and to with to_24h and returns a 5-field dict.

2. Observed behavior

Sample run. python -m legacy.old_format legacy/old_bookings.csv, using the project venv:
{'room_id': 1, 'date': '2031-03-14', 'start': '09:00', 'end': '10:30', 'booked_by': 'Ana'}
{'room_id': 2, 'date': '2031-03-14', 'start': '13:00', 'end': '14:00', 'booked_by': 'Bo chen'}
{'room_id': 3, 'date': '2031-12-01', 'start': '10:00', 'end': '11:30', 'booked_by': 'Priya'}
{'room_id': 4, 'date': '2031-03-02', 'start': '08:30', 'end': '10:00', 'booked_by': 'Lee'}
{'room_id': 1, 'date': '2031-03-15', 'start': '24:30', 'end': '14:00', 'booked_by': 'Sam'}   ← wrong start
{'room_id': 2, 'date': '2031-03-15', 'start': '03:00', 'end': '04:00', 'booked_by': 'Mia'}    ← wrong times
{'room_id': 3, 'date': '2031-03-16', 'start': '09:5',  'end': '10:00', 'booked_by': 'Omar'}   ← malformed start

to_24h

Normal: these look right.
- '9:00 AM' → '09:00', '10:30 AM' → '10:30'
- '1:00 PM' → '13:00', '11:30 PM' → '23:30'
- '8:30' → '08:30', '22:00' → '22:00', '09:00' → '09:00', '0:00 AM' → '00:00'
- ' 9:00 AM ' → '09:00', '9:05 AM' → '09:05'

Wrong or odd results:

┌─────────────────────────────────────┬─────────────────┬──────────────────┬────────────────────────────────────────────────────────────────────────┐
│                Input                │    Observed     │    Probably      │                                  Mark                                  │
│                                     │                 │     intended     │                                                                        │
├─────────────────────────────────────┼─────────────────┼──────────────────┼────────────────────────────────────────────────────────────────────────┤
│ '12:30 PM'                          │ '24:30'         │ '12:30'          │ BUG                                                                    │
├─────────────────────────────────────┼─────────────────┼──────────────────┼────────────────────────────────────────────────────────────────────────┤
│ '12:00 PM'                          │ '24:00'         │ '12:00'          │ BUG                                                                    │
├─────────────────────────────────────┼─────────────────┼──────────────────┼────────────────────────────────────────────────────────────────────────┤
│ '12:00 AM'                          │ '12:00'         │ '00:00'          │ BUG                                                                    │
├─────────────────────────────────────┼─────────────────┼──────────────────┼────────────────────────────────────────────────────────────────────────┤
│ '12:30 AM'                          │ '12:30'         │ '00:30'          │ BUG                                                                    │
├─────────────────────────────────────┼─────────────────┼──────────────────┼────────────────────────────────────────────────────────────────────────┤
│ '3:00 pm'                           │ '03:00'         │ '15:00'          │ BUG                                                                    │
├─────────────────────────────────────┼─────────────────┼──────────────────┼────────────────────────────────────────────────────────────────────────┤
│ '4:00 Pm'                           │ '04:00'         │ '16:00'          │ BUG                                                                    │
├─────────────────────────────────────┼─────────────────┼──────────────────┼────────────────────────────────────────────────────────────────────────┤
│ '9:5 AM'                            │ '09:5'          │ '09:05'          │ BUG                                                                    │
├─────────────────────────────────────┼─────────────────┼──────────────────┼────────────────────────────────────────────────────────────────────────┤
│ '9:00AM'                            │ '09:00AM'       │ '09:00'          │ BUG                                                                    │
├─────────────────────────────────────┼─────────────────┼──────────────────┼────────────────────────────────────────────────────────────────────────┤
│ '9:00\tPM' and '\t9:00\tPM'         │ '09:00\tPM'     │ '21:00'          │ BUG                                                                    │
├─────────────────────────────────────┼─────────────────┼──────────────────┼────────────────────────────────────────────────────────────────────────┤
│ '13:00 PM'                          │ '25:00'         │ an error         │ BUG                                                                    │
├─────────────────────────────────────┼─────────────────┼──────────────────┼────────────────────────────────────────────────────────────────────────┤
│ '9:xx AM'                           │ '09:xx'         │ an error         │ BUG                                                                    │
├─────────────────────────────────────┼─────────────────┼──────────────────┼────────────────────────────────────────────────────────────────────────┤
│ '-1:00'                             │ '-1:00'         │ an error         │ BUG                                                                    │
├─────────────────────────────────────┼─────────────────┼──────────────────┼────────────────────────────────────────────────────────────────────────┤
│ '9:00  AM' (two spaces)             │ '09:00'         │ '09:00'          │ correct only by accident: the second word is '', so the AM is never    │
│                                     │                 │                  │ read                                                                   │
├─────────────────────────────────────┼─────────────────┼──────────────────┼────────────────────────────────────────────────────────────────────────┤
│ '9:00 A.M.'                         │ '09:00'         │ '09:00'          │ correct, because the suffix is ignored                                 │
├─────────────────────────────────────┼─────────────────┼──────────────────┼────────────────────────────────────────────────────────────────────────┤
│ '9:00:00 AM'                        │ '09:00'         │ '09:00'          │ seconds are dropped silently                                           │
├─────────────────────────────────────┼─────────────────┼──────────────────┼────────────────────────────────────────────────────────────────────────┤
│ '9:00 PM extra'                     │ '21:00'         │ ?                │ extra words are ignored                                                │
├─────────────────────────────────────┼─────────────────┼──────────────────┼────────────────────────────────────────────────────────────────────────┤
│ '+9:00', '١:00' (Arabic-Indic       │ '09:00',        │ ?                │ int() accepts a sign and Unicode digits                                │
│ digit)                              │ '01:00'         │                  │                                                                        │
└─────────────────────────────────────┴─────────────────┴──────────────────┴────────────────────────────────────────────────────────────────────────┘

Exceptions:

┌───────────┬────────────────────────────┐
│   Input   │           Raises           │
├───────────┼────────────────────────────┤
│ '9'       │ IndexError (there is no :) │
├───────────┼────────────────────────────┤
│ ' 9 :00'  │ IndexError                 │
├───────────┼────────────────────────────┤
│ ''        │ ValueError                 │
├───────────┼────────────────────────────┤
│ 'x:00 AM' │ ValueError                 │
├───────────┼────────────────────────────┤
│ None, 900 │ AttributeError             │
└───────────┴────────────────────────────┘

parse_old_row

Normal: these look right.
- {"room":"Room A","day":"3/14/2031","from":"9:00 AM","to":"10:30 AM","who":"ana"} → {'room_id': 1, 'date': '2031-03-14', 'start': '09:00', 'end': '10:30', 'booked_by': 'Ana'}
- ' Room B ' → 2
- '12/1/31' → '2031-12-01', '03/02/2031' → '2031-03-02', ' 3/14/2031 ' → '2031-03-14'
- Extra keys are ignored.

Wrong or odd results:

┌─────────────────────────────────┬─────────────────────┬─────────────────┬──────────────────────────────────────────────────────────────────────────┐
│              Input              │      Observed       │    Probably     │                                   Mark                                   │
│                                 │                     │    intended     │                                                                          │
├─────────────────────────────────┼─────────────────────┼─────────────────┼──────────────────────────────────────────────────────────────────────────┤
│ from='12:30 PM', to='2:00 PM'   │ start '24:30', end  │ '12:30'         │ BUG (the to_24h bug inside a whole row)                                  │
│ (sample row 5)                  │ '14:00'             │                 │                                                                          │
├─────────────────────────────────┼─────────────────────┼─────────────────┼──────────────────────────────────────────────────────────────────────────┤
│ from='3:00 pm', to='4:00 pm'    │ '03:00', '04:00'    │ '15:00',        │ BUG                                                                      │
│ (sample row 6)                  │                     │ '16:00'         │                                                                          │
├─────────────────────────────────┼─────────────────────┼─────────────────┼──────────────────────────────────────────────────────────────────────────┤
│ from='9:5 AM' (sample row 7)    │ '09:5'              │ '09:05'         │ BUG                                                                      │
├─────────────────────────────────┼─────────────────────┼─────────────────┼──────────────────────────────────────────────────────────────────────────┤
│ day='3/14/1'                    │ '1-03-14'           │ an error        │ BUG                                                                      │
├─────────────────────────────────┼─────────────────────┼─────────────────┼──────────────────────────────────────────────────────────────────────────┤
│ day='3/14/031'                  │ '031-03-14'         │ an error        │ BUG                                                                      │
├─────────────────────────────────┼─────────────────────┼─────────────────┼──────────────────────────────────────────────────────────────────────────┤
│ day='13/45/2031'                │ '2031-13-45'        │ an error        │ BUG                                                                      │
├─────────────────────────────────┼─────────────────────┼─────────────────┼──────────────────────────────────────────────────────────────────────────┤
│ day='14/3/2031' (day first)     │ '2031-14-03'        │ an error        │ BUG                                                                      │
├─────────────────────────────────┼─────────────────────┼─────────────────┼──────────────────────────────────────────────────────────────────────────┤
│ day='3/14/2031/9'               │ '2031-03-14'        │ an error        │ odd: the extra part is ignored                                           │
├─────────────────────────────────┼─────────────────────┼─────────────────┼──────────────────────────────────────────────────────────────────────────┤
│ day='3/14/99'                   │ '2099-03-14'        │ ?               │ the year is always 20xx; probably what the author meant                  │
├─────────────────────────────────┼─────────────────────┼─────────────────┼──────────────────────────────────────────────────────────────────────────┤
│ who='  bo chen'                 │ 'Bo chen'           │ ?               │ only the first letter is changed. The new backend's D3 keeps names as    │
│                                 │                     │                 │ typed, so whether to capitalize at all is your call                      │
├─────────────────────────────────┼─────────────────────┼─────────────────┼──────────────────────────────────────────────────────────────────────────┤
│ who='ANA lee'                   │ 'ANA lee'           │ ?               │ not title-cased                                                          │
├─────────────────────────────────┼─────────────────────┼─────────────────┼──────────────────────────────────────────────────────────────────────────┤
│ who='ßigrid'                    │ 'SSigrid'           │ ?               │ BUG (I'd say so: 'ß'.upper() is 'SS', so the name gets longer)           │
├─────────────────────────────────┼─────────────────────┼─────────────────┼──────────────────────────────────────────────────────────────────────────┤
│ who='ǆeljko'                    │ 'Ǆeljko'            │ 'ǅeljko' (title │ odd                                                                      │
│                                 │                     │  case)          │                                                                          │
├─────────────────────────────────┼─────────────────────┼─────────────────┼──────────────────────────────────────────────────────────────────────────┤
│ who='élodie', '1ana'            │ 'Élodie', '1ana'    │                 │ fine                                                                     │
└─────────────────────────────────┴─────────────────────┴─────────────────┴──────────────────────────────────────────────────────────────────────────┘

Exceptions:

┌────────────────────────────────────┬────────────────────────────────────────┐
│               Input                │                 Raises                 │
├────────────────────────────────────┼────────────────────────────────────────┤
│ who='' or '   '                    │ IndexError, from name[0]               │
├────────────────────────────────────┼────────────────────────────────────────┤
│ room='Room E', 'room a', 'Room  A' │ KeyError (exact, case-sensitive match) │
├────────────────────────────────────┼────────────────────────────────────────┤
│ day='3/14' or '2031-03-14'         │ IndexError                             │
├────────────────────────────────────┼────────────────────────────────────────┤
│ missing 'who' key                  │ KeyError: 'who'                        │
├────────────────────────────────────┼────────────────────────────────────────┤
│ who=None                           │ AttributeError                         │
└────────────────────────────────────┴────────────────────────────────────────┘

3. Proposed characterization tests

These go in tests/legacy/test_old_format.py, each named test_legacy_.... Each expected value is the observed one above. Test 21 checks the module's command-line run on the sample CSV.

┌─────┬──────────────────────────────────────────────────────────────┬───────────────────────────────────────────────────┬────────────────────────────┐
│  #  │                             Test                             │            Input, then expected result            │        BUG comment         │
├─────┼──────────────────────────────────────────────────────────────┼───────────────────────────────────────────────────┼────────────────────────────┤
│ 1   │ test_legacy_to_24h_am_time                                   │ '9:00 AM' → '09:00'                               │                            │
├─────┼──────────────────────────────────────────────────────────────┼───────────────────────────────────────────────────┼────────────────────────────┤
│ 2   │ test_legacy_to_24h_pm_time                                   │ '1:00 PM' → '13:00'                               │                            │
├─────┼──────────────────────────────────────────────────────────────┼───────────────────────────────────────────────────┼────────────────────────────┤
│ 3   │ test_legacy_to_24h_24_hour_input_without_suffix              │ '8:30' → '08:30', '22:00' → '22:00'               │                            │
├─────┼──────────────────────────────────────────────────────────────┼───────────────────────────────────────────────────┼────────────────────────────┤
│ 4   │ test_legacy_to_24h_noon_pm_adds_12                           │ '12:30 PM' → '24:30'                              │ yes                        │
├─────┼──────────────────────────────────────────────────────────────┼───────────────────────────────────────────────────┼────────────────────────────┤
│ 5   │ test_legacy_to_24h_midnight_am_not_converted                 │ '12:00 AM' → '12:00'                              │ yes                        │
├─────┼──────────────────────────────────────────────────────────────┼───────────────────────────────────────────────────┼────────────────────────────┤
│ 6   │ test_legacy_to_24h_lowercase_pm_ignored                      │ '3:00 pm' → '03:00'                               │ yes                        │
├─────┼──────────────────────────────────────────────────────────────┼───────────────────────────────────────────────────┼────────────────────────────┤
│ 7   │ test_legacy_to_24h_single_digit_minute_not_padded            │ '9:5 AM' → '09:5'                                 │ yes                        │
├─────┼──────────────────────────────────────────────────────────────┼───────────────────────────────────────────────────┼────────────────────────────┤
│ 8   │ test_legacy_to_24h_suffix_without_space_kept                 │ '9:00AM' → '09:00AM'                              │ yes                        │
├─────┼──────────────────────────────────────────────────────────────┼───────────────────────────────────────────────────┼────────────────────────────┤
│ 9   │ test_legacy_to_24h_hour_13_pm_gives_25                       │ '13:00 PM' → '25:00'                              │ yes                        │
├─────┼──────────────────────────────────────────────────────────────┼───────────────────────────────────────────────────┼────────────────────────────┤
│ 10  │ test_legacy_to_24h_no_colon_raises_index_error               │ '9' → IndexError                                  │                            │
├─────┼──────────────────────────────────────────────────────────────┼───────────────────────────────────────────────────┼────────────────────────────┤
│ 11  │ test_legacy_to_24h_non_numeric_hour_raises_value_error       │ 'x:00 AM' → ValueError, and '' → ValueError       │                            │
├─────┼──────────────────────────────────────────────────────────────┼───────────────────────────────────────────────────┼────────────────────────────┤
│ 12  │ test_legacy_parse_old_row_normal_row                         │ first sample row → the full dict                  │                            │
├─────┼──────────────────────────────────────────────────────────────┼───────────────────────────────────────────────────┼────────────────────────────┤
│ 13  │ test_legacy_parse_old_row_trims_and_capitalizes_first_letter │ '  bo chen' → 'Bo chen', and ' Room B ' → 2       │                            │
├─────┼──────────────────────────────────────────────────────────────┼───────────────────────────────────────────────────┼────────────────────────────┤
│ 14  │ test_legacy_parse_old_row_two_digit_year_and_padding         │ '12/1/31' → '2031-12-01'                          │                            │
├─────┼──────────────────────────────────────────────────────────────┼───────────────────────────────────────────────────┼────────────────────────────┤
│ 15  │ test_legacy_parse_old_row_noon_pm_row                        │ sample row 5 → start '24:30'                      │ yes                        │
├─────┼──────────────────────────────────────────────────────────────┼───────────────────────────────────────────────────┼────────────────────────────┤
│ 16  │ test_legacy_parse_old_row_no_date_validation                 │ '13/45/2031' → '2031-13-45', and '3/14/1' →       │ yes                        │
│     │                                                              │ '1-03-14'                                         │                            │
├─────┼──────────────────────────────────────────────────────────────┼───────────────────────────────────────────────────┼────────────────────────────┤
│ 17  │ test_legacy_parse_old_row_sharp_s_name                       │ 'ßigrid' → 'SSigrid'                              │ yes, if you agree it's a   │
│     │                                                              │                                                   │ bug                        │
├─────┼──────────────────────────────────────────────────────────────┼───────────────────────────────────────────────────┼────────────────────────────┤
│ 18  │ test_legacy_parse_old_row_unknown_room_raises_key_error      │ 'Room E' → KeyError                               │                            │
├─────┼──────────────────────────────────────────────────────────────┼───────────────────────────────────────────────────┼────────────────────────────┤
│ 19  │ test_legacy_parse_old_row_empty_name_raises_index_error      │ '   ' → IndexError                                │                            │
├─────┼──────────────────────────────────────────────────────────────┼───────────────────────────────────────────────────┼────────────────────────────┤
│ 20  │ test_legacy_parse_old_row_bad_date_raises_index_error        │ '2031-03-14' → IndexError                         │                            │
├─────┼──────────────────────────────────────────────────────────────┼───────────────────────────────────────────────────┼────────────────────────────┤
│ 21  │ test_legacy_cli_sample_output (optional)                     │ run the module on legacy/old_bookings.csv: the 7  │ yes (the output contains   │
│     │                                                              │ lines above                                       │ rows 5–7)                  │
└─────┴──────────────────────────────────────────────────────────────┴───────────────────────────────────────────────────┴────────────────────────────┘

Decisions for you

1. Exceptions without the BUG comment: I suggest not marking tests 10, 11 and 18–20. A crash on bad input pins behavior but isn't a wrong result. The HANDOUT asks for the comment only "above each test that pins a wrong result". The empty-name IndexError (test 19) is the one you might choose to call a bug.
2. Name capitalization: decide whether to pin it as intended or mark it as a bug, since D3 keeps names as typed.
3. Tab separator and unchecked minutes: '9:00\tPM' and '9:xx AM' could get their own tests. Each pins a separate wrong result from the same unchecked split.

I haven't written any tests or changed any files. I've stopped here for your review.
````

### B. Claude characterization-test response

````text
 Ran 1 shell command

Two new bugs turned up while checking the unchanged code: repeated spaces before PM drop the PM, and bytes input raises TypeError instead of AttributeError. I'm writing the test file next. · summary

● Write(tests/legacy/test_old_format.py)
Wrote 379 lines to tests/legacy/test_old_format.py
"""Characterization tests for legacy/old_format.py (HANDOUT Part 10).

These tests pin what the code does today, right or wrong. Every expected value is a
literal copied from running the original, unchanged implementation; none comes from a
specification. A test that pins a clearly wrong result carries the comment
"# BUG: pinned, not fixed". Behavior that is odd but not clearly wrong (for example,
ignored extra parts or first-letter capitalization) is pinned without that comment.
Exceptions on malformed input are pinned with their exact class.
"""
… +370 lines

  Ran 1 shell command

The reverse-order run printed nothing because some test IDs contain spaces, which broke the shell arguments. I'll rerun it properly.

  Ran 1 shell command

AGENTS.md asks for the layer checker and the full suite after every task, so I'll run those too.

  Ran 1 shell command

I created tests/legacy/test_old_format.py, and all of it passes: 80 collected, 80 passed, 0 failed in python -m pytest tests/legacy -v. That is 38 test_legacy_* functions, parameterized into 80 cases, all 21 proposed tests plus the 13 extra areas you listed. legacy/old_format.py is unchanged compared with HEAD, and nothing is committed.

Every expected value is a fixed literal copied from running the unchanged code; none is calculated by calling the function under test. Every parse_old_row result is checked as the whole dictionary. The tests also pass when run in reverse order.

Test functions

There are 15 # BUG: pinned, not fixed comments, marked BUG below. Exceptions and odd-but-not-clearly-wrong behavior have no comment.

to_24h: normal behavior

┌─────────────────────────────────────────────────┬───────────────────────────────────────────────────────────────────────────────┐
│                      Test                       │                            Observed input → output                            │
├─────────────────────────────────────────────────┼───────────────────────────────────────────────────────────────────────────────┤
│ test_legacy_to_24h_am_time                      │ '9:00 AM'→'09:00', '10:30 AM'→'10:30', '9:05 AM'→'09:05', ' 9:00 AM '→'09:00' │
├─────────────────────────────────────────────────┼───────────────────────────────────────────────────────────────────────────────┤
│ test_legacy_to_24h_pm_time                      │ '1:00 PM'→'13:00', '2:00 PM'→'14:00', '11:30 PM'→'23:30'                      │
├─────────────────────────────────────────────────┼───────────────────────────────────────────────────────────────────────────────┤
│ test_legacy_to_24h_24_hour_input_without_suffix │ '8:30'→'08:30', '22:00'→'22:00', '09:00'→'09:00', '0:00 AM'→'00:00'           │
└─────────────────────────────────────────────────┴───────────────────────────────────────────────────────────────────────────────┘

to_24h: odd legacy behavior, not marked as a bug

┌─────────────────────────────────────────────────────┬────────────────────────────────────────────────────────────────────┐
│                        Test                         │                      Observed input → output                       │
├─────────────────────────────────────────────────────┼────────────────────────────────────────────────────────────────────┤
│ test_legacy_to_24h_extra_colon_components_dropped   │ '9:00:00 AM'→'09:00', '1:30:45 PM'→'13:30'                         │
├─────────────────────────────────────────────────────┼────────────────────────────────────────────────────────────────────┤
│ test_legacy_to_24h_extra_words_after_suffix_ignored │ '9:00 PM extra'→'21:00', '9:00 PM PM'→'21:00', '9:00 A.M.'→'09:00' │
├─────────────────────────────────────────────────────┼────────────────────────────────────────────────────────────────────┤
│ test_legacy_to_24h_hour_parsed_with_int_semantics   │ '+9:00'→'09:00', '١:00' (U+0661, an Arabic-Indic digit)→'01:00'    │
└─────────────────────────────────────────────────────┴────────────────────────────────────────────────────────────────────┘

to_24h: wrong results (all BUG)

┌──────────────────────────────────────────────────────┬─────────────────────────────────────────────────────────────┐
│                         Test                         │                   Observed input → output                   │
├──────────────────────────────────────────────────────┼─────────────────────────────────────────────────────────────┤
│ test_legacy_to_24h_noon_pm_adds_12                   │ '12:30 PM'→'24:30', '12:00 PM'→'24:00'                      │
├──────────────────────────────────────────────────────┼─────────────────────────────────────────────────────────────┤
│ test_legacy_to_24h_midnight_am_not_converted         │ '12:00 AM'→'12:00', '12:30 AM'→'12:30'                      │
├──────────────────────────────────────────────────────┼─────────────────────────────────────────────────────────────┤
│ test_legacy_to_24h_lowercase_pm_ignored              │ '3:00 pm'→'03:00', '4:00 Pm'→'04:00'                        │
├──────────────────────────────────────────────────────┼─────────────────────────────────────────────────────────────┤
│ test_legacy_to_24h_single_digit_minute_not_padded    │ '9:5 AM'→'09:5'                                             │
├──────────────────────────────────────────────────────┼─────────────────────────────────────────────────────────────┤
│ test_legacy_to_24h_suffix_without_space_kept         │ '9:00AM'→'09:00AM'                                          │
├──────────────────────────────────────────────────────┼─────────────────────────────────────────────────────────────┤
│ test_legacy_to_24h_hour_13_pm_gives_25               │ '13:00 PM'→'25:00'                                          │
├──────────────────────────────────────────────────────┼─────────────────────────────────────────────────────────────┤
│ test_legacy_to_24h_tab_before_pm_not_split           │ '9:00\tPM' and '\t9:00\tPM'→'09:00\tPM'                     │
├──────────────────────────────────────────────────────┼─────────────────────────────────────────────────────────────┤
│ test_legacy_to_24h_repeated_spaces_before_pm_lose_pm │ '9:00  PM'→'09:00', '9:00   PM'→'09:00', '1:00  PM'→'01:00' │
├──────────────────────────────────────────────────────┼─────────────────────────────────────────────────────────────┤
│ test_legacy_to_24h_non_numeric_minutes_kept          │ '9:xx AM'→'09:xx', '9:ab'→'09:ab'                           │
├──────────────────────────────────────────────────────┼─────────────────────────────────────────────────────────────┤
│ test_legacy_to_24h_negative_hour_accepted            │ '-1:00'→'-1:00', '-1:00 PM'→'11:00'                         │
└──────────────────────────────────────────────────────┴─────────────────────────────────────────────────────────────┘

to_24h: exceptions

┌────────────────────────────────────────────────────────┬───────────────────────────────────────────┐
│                          Test                          │        Observed input → exception         │
├────────────────────────────────────────────────────────┼───────────────────────────────────────────┤
│ test_legacy_to_24h_no_colon_raises_index_error         │ '9', ' 9 :00' → IndexError                │
├────────────────────────────────────────────────────────┼───────────────────────────────────────────┤
│ test_legacy_to_24h_non_numeric_hour_raises_value_error │ 'x:00 AM', '' → ValueError                │
├────────────────────────────────────────────────────────┼───────────────────────────────────────────┤
│ test_legacy_to_24h_non_string_raises_attribute_error   │ None, 900, 9.5, ['9:00'] → AttributeError │
├────────────────────────────────────────────────────────┼───────────────────────────────────────────┤
│ test_legacy_to_24h_bytes_raises_type_error             │ b'9:00' → TypeError                       │
└────────────────────────────────────────────────────────┴───────────────────────────────────────────┘

parse_old_row: normal behavior

The standard row is {room:'Room A', day:'3/14/2031', from:'9:00 AM', to:'10:30 AM', who:'ana'}.

┌──────────────────────────────────────────────────────────────┬───────────────────────────────────────────────────────────────────────────────────────┐
│                             Test                             │                                    Observed result                                    │
├──────────────────────────────────────────────────────────────┼───────────────────────────────────────────────────────────────────────────────────────┤
│ test_legacy_parse_old_row_normal_row                         │ {'room_id': 1, 'date': '2031-03-14', 'start': '09:00', 'end': '10:30', 'booked_by':   │
│                                                              │ 'Ana'}                                                                                │
├──────────────────────────────────────────────────────────────┼───────────────────────────────────────────────────────────────────────────────────────┤
│ test_legacy_parse_old_row_trims_and_capitalizes_first_letter │ ' Room B ' and '  bo chen' → room_id 2, 'Bo chen'                                     │
├──────────────────────────────────────────────────────────────┼───────────────────────────────────────────────────────────────────────────────────────┤
│ test_legacy_parse_old_row_two_digit_year_and_padding         │ '12/1/31'→'2031-12-01', '03/02/2031'→'2031-03-02', ' 3/14/2031 '→'2031-03-14'         │
├──────────────────────────────────────────────────────────────┼───────────────────────────────────────────────────────────────────────────────────────┤
│ test_legacy_parse_old_row_extra_keys_ignored                 │ an extra key → the normal dict                                                        │
└──────────────────────────────────────────────────────────────┴───────────────────────────────────────────────────────────────────────────────────────┘

parse_old_row: odd legacy behavior, not marked as a bug

┌────────────────────────────────────────────────────────────┬──────────────────────────────────────────────────────────────────────────┐
│                            Test                            │                             Observed result                              │
├────────────────────────────────────────────────────────────┼──────────────────────────────────────────────────────────────────────────┤
│ test_legacy_parse_old_row_two_digit_year_99_becomes_2099   │ '3/14/99'→'2099-03-14'                                                   │
├────────────────────────────────────────────────────────────┼──────────────────────────────────────────────────────────────────────────┤
│ test_legacy_parse_old_row_extra_date_components_ignored    │ '3/14/2031/9' and '3/14/2031/9/x' → '2031-03-14'                         │
├────────────────────────────────────────────────────────────┼──────────────────────────────────────────────────────────────────────────┤
│ test_legacy_parse_old_row_only_first_character_upper_cased │ 'ANA lee'→'ANA lee', 'élodie'→'Élodie', '1ana'→'1ana', 'ǆeljko'→'Ǆeljko' │
├────────────────────────────────────────────────────────────┼──────────────────────────────────────────────────────────────────────────┤
│ test_legacy_parse_old_row_sharp_s_name                     │ 'ßigrid'→'SSigrid'                                                       │
└────────────────────────────────────────────────────────────┴──────────────────────────────────────────────────────────────────────────┘

parse_old_row: wrong results (all BUG)

┌───────────────────────────────────────────────────┬─────────────────────────────────────────────────────────────────────────────────────────────────┐
│                       Test                        │                                         Observed result                                         │
├───────────────────────────────────────────────────┼─────────────────────────────────────────────────────────────────────────────────────────────────┤
│ test_legacy_parse_old_row_noon_pm_row             │ sample row 5 → full dict with start '24:30'                                                     │
├───────────────────────────────────────────────────┼─────────────────────────────────────────────────────────────────────────────────────────────────┤
│ test_legacy_parse_old_row_lowercase_pm_row        │ sample row 6 → full dict with '03:00' to '04:00'                                                │
├───────────────────────────────────────────────────┼─────────────────────────────────────────────────────────────────────────────────────────────────┤
│ test_legacy_parse_old_row_single_digit_minute_row │ sample row 7 → full dict with start '09:5'                                                      │
├───────────────────────────────────────────────────┼─────────────────────────────────────────────────────────────────────────────────────────────────┤
│ test_legacy_parse_old_row_no_date_validation      │ '13/45/2031'→'2031-13-45', '14/3/2031'→'2031-14-03', '3/14/1'→'1-03-14', '3/14/031'→'031-03-14' │
└───────────────────────────────────────────────────┴─────────────────────────────────────────────────────────────────────────────────────────────────┘

parse_old_row: exceptions

┌────────────────────────────────────────────────────────────┬───────────────────────────────────────────────┐
│                            Test                            │          Observed input → exception           │
├────────────────────────────────────────────────────────────┼───────────────────────────────────────────────┤
│ test_legacy_parse_old_row_unknown_room_raises_key_error    │ 'Room E', 'room a', 'Room  A' → KeyError      │
├────────────────────────────────────────────────────────────┼───────────────────────────────────────────────┤
│ test_legacy_parse_old_row_empty_name_raises_index_error    │ '', '   ' → IndexError                        │
├────────────────────────────────────────────────────────────┼───────────────────────────────────────────────┤
│ test_legacy_parse_old_row_bad_date_raises_index_error      │ '2031-03-14', '3/14' → IndexError             │
├────────────────────────────────────────────────────────────┼───────────────────────────────────────────────┤
│ test_legacy_parse_old_row_missing_field_raises_key_error   │ missing room, day, from, to or who → KeyError │
├────────────────────────────────────────────────────────────┼───────────────────────────────────────────────┤
│ test_legacy_parse_old_row_none_name_raises_attribute_error │ who=None → AttributeError                     │
└────────────────────────────────────────────────────────────┴───────────────────────────────────────────────┘

Command line

test_legacy_cli_sample_output (BUG) runs python -m legacy.old_format legacy/old_bookings.csv. It checks the 7 original lines in their original order, including the three wrong ones (24:30, 03:00/04:00, 09:5), and that nothing is printed to stderr.

Notes for your review

- Two behaviors I hadn't found in the first analysis:
  - Repeated spaces before PM drop the PM: '9:00  PM' → '09:00'. I marked it BUG.
  - bytes input raises TypeError, not AttributeError.
- Changed from my proposal: 'ßigrid' → 'SSigrid' is no longer marked BUG. Your requirement 7 lists "Unicode uppercase expansion" as behavior to preserve, so it's now in the odd-but-not-wrong group. Tell me if you want it marked.
- Cosmetic: the list input shows in the test ID as value3.

Runs and status

- python -m pytest tests/legacy -v: 80 collected, 80 passed, 0 failed, in 0.31 s.
- python tools/check_layers.py (required by AGENTS.md): Layer check passed: L1 to L5 hold.
- python -m pytest (required by AGENTS.md): 4 failed, 341 passed. The 4 failures are the same Version 1 tests that conflict with R11, which you've already accepted.
- git status --short:
?? evidence/10-legacy-baseline.txt
?? prompts/10-characterization-tests.txt
?? prompts/10-legacy-analysis.txt
?? tests/legacy/
  tests/legacy/ is the only new item from me; the other three are your files.
- legacy/old_format.py: git diff against HEAD is empty.

I haven't refactored anything and nothing is committed. I've stopped here for your review.

Brewed for 2m 56s · done 8:46 PM
````

### C. Human verification before refactoring and characterization commit

````text
python -m pytest tests/legacy -v

python tools/check_layers.py

git diff HEAD -- legacy/

git diff HEAD -- app/ frontend/ tests/acceptance/

git diff a5-tests-locked -- tests/acceptance/ \
  ':!tests/acceptance/test_r11_daily_limit.py'

git diff --check

git status --short
=================================================================== test session starts ====================================================================
platform linux -- Python 3.12.3, pytest-9.2.0, pluggy-1.7.0 -- /home/garsande/Assignment-5/.venv/bin/python
cachedir: .pytest_cache
rootdir: /home/garsande/Assignment-5
configfile: pytest.ini
plugins: anyio-4.16.0
collected 80 items

tests/legacy/test_old_format.py::test_legacy_to_24h_am_time[9:00 AM-09:00] PASSED                                                                    [  1%]
tests/legacy/test_old_format.py::test_legacy_to_24h_am_time[10:30 AM-10:30] PASSED                                                                   [  2%]
tests/legacy/test_old_format.py::test_legacy_to_24h_am_time[9:05 AM-09:05] PASSED                                                                    [  3%]
tests/legacy/test_old_format.py::test_legacy_to_24h_am_time[ 9:00 AM -09:00] PASSED                                                                  [  5%]
tests/legacy/test_old_format.py::test_legacy_to_24h_pm_time[1:00 PM-13:00] PASSED                                                                    [  6%]
tests/legacy/test_old_format.py::test_legacy_to_24h_pm_time[2:00 PM-14:00] PASSED                                                                    [  7%]
tests/legacy/test_old_format.py::test_legacy_to_24h_pm_time[11:30 PM-23:30] PASSED                                                                   [  8%]
tests/legacy/test_old_format.py::test_legacy_to_24h_24_hour_input_without_suffix[8:30-08:30] PASSED                                                  [ 10%]
tests/legacy/test_old_format.py::test_legacy_to_24h_24_hour_input_without_suffix[22:00-22:00] PASSED                                                 [ 11%]
tests/legacy/test_old_format.py::test_legacy_to_24h_24_hour_input_without_suffix[09:00-09:00] PASSED                                                 [ 12%]
tests/legacy/test_old_format.py::test_legacy_to_24h_24_hour_input_without_suffix[0:00 AM-00:00] PASSED                                               [ 13%]
tests/legacy/test_old_format.py::test_legacy_to_24h_extra_colon_components_dropped[9:00:00 AM-09:00] PASSED                                          [ 15%]
tests/legacy/test_old_format.py::test_legacy_to_24h_extra_colon_components_dropped[1:30:45 PM-13:30] PASSED                                          [ 16%]
tests/legacy/test_old_format.py::test_legacy_to_24h_extra_words_after_suffix_ignored[9:00 PM extra-21:00] PASSED                                     [ 17%]
tests/legacy/test_old_format.py::test_legacy_to_24h_extra_words_after_suffix_ignored[9:00 PM PM-21:00] PASSED                                        [ 18%]
tests/legacy/test_old_format.py::test_legacy_to_24h_extra_words_after_suffix_ignored[9:00 A.M.-09:00] PASSED                                         [ 20%]
tests/legacy/test_old_format.py::test_legacy_to_24h_hour_parsed_with_int_semantics[+9:00-09:00] PASSED                                               [ 21%]
tests/legacy/test_old_format.py::test_legacy_to_24h_hour_parsed_with_int_semantics[\u0661:00-01:00] PASSED                                           [ 22%]
tests/legacy/test_old_format.py::test_legacy_to_24h_noon_pm_adds_12[12:30 PM-24:30] PASSED                                                           [ 23%]
tests/legacy/test_old_format.py::test_legacy_to_24h_noon_pm_adds_12[12:00 PM-24:00] PASSED                                                           [ 25%]
tests/legacy/test_old_format.py::test_legacy_to_24h_midnight_am_not_converted[12:00 AM-12:00] PASSED                                                 [ 26%]
tests/legacy/test_old_format.py::test_legacy_to_24h_midnight_am_not_converted[12:30 AM-12:30] PASSED                                                 [ 27%]
tests/legacy/test_old_format.py::test_legacy_to_24h_lowercase_pm_ignored[3:00 pm-03:00] PASSED                                                       [ 28%]
tests/legacy/test_old_format.py::test_legacy_to_24h_lowercase_pm_ignored[4:00 Pm-04:00] PASSED                                                       [ 30%]
tests/legacy/test_old_format.py::test_legacy_to_24h_single_digit_minute_not_padded PASSED                                                            [ 31%]
tests/legacy/test_old_format.py::test_legacy_to_24h_suffix_without_space_kept PASSED                                                                 [ 32%]
tests/legacy/test_old_format.py::test_legacy_to_24h_hour_13_pm_gives_25 PASSED                                                                       [ 33%]
tests/legacy/test_old_format.py::test_legacy_to_24h_tab_before_pm_not_split[9:00\tPM-09:00\tPM] PASSED                                               [ 35%]
tests/legacy/test_old_format.py::test_legacy_to_24h_tab_before_pm_not_split[\t9:00\tPM-09:00\tPM] PASSED                                             [ 36%]
tests/legacy/test_old_format.py::test_legacy_to_24h_repeated_spaces_before_pm_lose_pm[9:00  PM-09:00] PASSED                                         [ 37%]
tests/legacy/test_old_format.py::test_legacy_to_24h_repeated_spaces_before_pm_lose_pm[9:00   PM-09:00] PASSED                                        [ 38%]
tests/legacy/test_old_format.py::test_legacy_to_24h_repeated_spaces_before_pm_lose_pm[1:00  PM-01:00] PASSED                                         [ 40%]
tests/legacy/test_old_format.py::test_legacy_to_24h_non_numeric_minutes_kept[9:xx AM-09:xx] PASSED                                                   [ 41%]
tests/legacy/test_old_format.py::test_legacy_to_24h_non_numeric_minutes_kept[9:ab-09:ab] PASSED                                                      [ 42%]
tests/legacy/test_old_format.py::test_legacy_to_24h_negative_hour_accepted[-1:00--1:00] PASSED                                                       [ 43%]
tests/legacy/test_old_format.py::test_legacy_to_24h_negative_hour_accepted[-1:00 PM-11:00] PASSED                                                    [ 45%]
tests/legacy/test_old_format.py::test_legacy_to_24h_no_colon_raises_index_error[9] PASSED                                                            [ 46%]
tests/legacy/test_old_format.py::test_legacy_to_24h_no_colon_raises_index_error[ 9 :00] PASSED                                                       [ 47%]
tests/legacy/test_old_format.py::test_legacy_to_24h_non_numeric_hour_raises_value_error[x:00 AM] PASSED                                              [ 48%]
tests/legacy/test_old_format.py::test_legacy_to_24h_non_numeric_hour_raises_value_error[] PASSED                                                     [ 50%]
tests/legacy/test_old_format.py::test_legacy_to_24h_non_string_raises_attribute_error[None] PASSED                                                   [ 51%]
tests/legacy/test_old_format.py::test_legacy_to_24h_non_string_raises_attribute_error[900] PASSED                                                    [ 52%]
tests/legacy/test_old_format.py::test_legacy_to_24h_non_string_raises_attribute_error[9.5] PASSED                                                    [ 53%]
tests/legacy/test_old_format.py::test_legacy_to_24h_non_string_raises_attribute_error[value3] PASSED                                                 [ 55%]
tests/legacy/test_old_format.py::test_legacy_to_24h_bytes_raises_type_error PASSED                                                                   [ 56%]
tests/legacy/test_old_format.py::test_legacy_parse_old_row_normal_row PASSED                                                                         [ 57%]
tests/legacy/test_old_format.py::test_legacy_parse_old_row_trims_and_capitalizes_first_letter PASSED                                                 [ 58%]
tests/legacy/test_old_format.py::test_legacy_parse_old_row_two_digit_year_and_padding[12/1/31-2031-12-01] PASSED                                     [ 60%]
tests/legacy/test_old_format.py::test_legacy_parse_old_row_two_digit_year_and_padding[03/02/2031-2031-03-02] PASSED                                  [ 61%]
tests/legacy/test_old_format.py::test_legacy_parse_old_row_two_digit_year_and_padding[ 3/14/2031 -2031-03-14] PASSED                                 [ 62%]
tests/legacy/test_old_format.py::test_legacy_parse_old_row_extra_keys_ignored PASSED                                                                 [ 63%]
tests/legacy/test_old_format.py::test_legacy_parse_old_row_two_digit_year_99_becomes_2099 PASSED                                                     [ 65%]
tests/legacy/test_old_format.py::test_legacy_parse_old_row_extra_date_components_ignored[3/14/2031/9] PASSED                                         [ 66%]
tests/legacy/test_old_format.py::test_legacy_parse_old_row_extra_date_components_ignored[3/14/2031/9/x] PASSED                                       [ 67%]
tests/legacy/test_old_format.py::test_legacy_parse_old_row_only_first_character_upper_cased[ANA lee-ANA lee] PASSED                                  [ 68%]
tests/legacy/test_old_format.py::test_legacy_parse_old_row_only_first_character_upper_cased[\xe9lodie-\xc9lodie] PASSED                              [ 70%]
tests/legacy/test_old_format.py::test_legacy_parse_old_row_only_first_character_upper_cased[1ana-1ana] PASSED                                        [ 71%]
tests/legacy/test_old_format.py::test_legacy_parse_old_row_only_first_character_upper_cased[\u01c6eljko-\u01c4eljko] PASSED                          [ 72%]
tests/legacy/test_old_format.py::test_legacy_parse_old_row_sharp_s_name PASSED                                                                       [ 73%]
tests/legacy/test_old_format.py::test_legacy_parse_old_row_noon_pm_row PASSED                                                                        [ 75%]
tests/legacy/test_old_format.py::test_legacy_parse_old_row_lowercase_pm_row PASSED                                                                   [ 76%]
tests/legacy/test_old_format.py::test_legacy_parse_old_row_single_digit_minute_row PASSED                                                            [ 77%]
tests/legacy/test_old_format.py::test_legacy_parse_old_row_no_date_validation[13/45/2031-2031-13-45] PASSED                                          [ 78%]
tests/legacy/test_old_format.py::test_legacy_parse_old_row_no_date_validation[14/3/2031-2031-14-03] PASSED                                           [ 80%]
tests/legacy/test_old_format.py::test_legacy_parse_old_row_no_date_validation[3/14/1-1-03-14] PASSED                                                 [ 81%]
tests/legacy/test_old_format.py::test_legacy_parse_old_row_no_date_validation[3/14/031-031-03-14] PASSED                                             [ 82%]
tests/legacy/test_old_format.py::test_legacy_parse_old_row_unknown_room_raises_key_error[Room E] PASSED                                              [ 83%]
tests/legacy/test_old_format.py::test_legacy_parse_old_row_unknown_room_raises_key_error[room a] PASSED                                              [ 85%]
tests/legacy/test_old_format.py::test_legacy_parse_old_row_unknown_room_raises_key_error[Room  A] PASSED                                             [ 86%]
tests/legacy/test_old_format.py::test_legacy_parse_old_row_empty_name_raises_index_error[] PASSED                                                    [ 87%]
tests/legacy/test_old_format.py::test_legacy_parse_old_row_empty_name_raises_index_error[   ] PASSED                                                 [ 88%]
tests/legacy/test_old_format.py::test_legacy_parse_old_row_bad_date_raises_index_error[2031-03-14] PASSED                                            [ 90%]
tests/legacy/test_old_format.py::test_legacy_parse_old_row_bad_date_raises_index_error[3/14] PASSED                                                  [ 91%]
tests/legacy/test_old_format.py::test_legacy_parse_old_row_missing_field_raises_key_error[room] PASSED                                               [ 92%]
tests/legacy/test_old_format.py::test_legacy_parse_old_row_missing_field_raises_key_error[day] PASSED                                                [ 93%]
tests/legacy/test_old_format.py::test_legacy_parse_old_row_missing_field_raises_key_error[from] PASSED                                               [ 95%]
tests/legacy/test_old_format.py::test_legacy_parse_old_row_missing_field_raises_key_error[to] PASSED                                                 [ 96%]
tests/legacy/test_old_format.py::test_legacy_parse_old_row_missing_field_raises_key_error[who] PASSED                                                [ 97%]
tests/legacy/test_old_format.py::test_legacy_parse_old_row_none_name_raises_attribute_error PASSED                                                   [ 98%]
tests/legacy/test_old_format.py::test_legacy_cli_sample_output PASSED                                                                                [100%]

==================================================================== 80 passed in 0.18s ====================================================================
Layer check passed: L1 to L5 hold.
?? evidence/10-legacy-baseline.txt
?? prompts/10-characterization-tests.txt
?? prompts/10-legacy-analysis.txt
?? tests/legacy/
(.venv) garsande@Garg:~/Assignment-5$ git add tests/legacy/test_old_format.py \
  prompts/10-legacy-analysis.txt \
  prompts/10-characterization-tests.txt \
  evidence/10-legacy-baseline.txt

git diff --cached --stat

git commit -m "Characterization tests for old_format"

git log --oneline -3

git status --short
 evidence/10-legacy-baseline.txt       |   7 +++
 prompts/10-characterization-tests.txt |  98 +++++++++++++++++++++++++++++
 prompts/10-legacy-analysis.txt        |  33 ++++++++++
 tests/legacy/test_old_format.py       | 379 ++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
 4 files changed, 517 insertions(+)
[main 6e6341b] Characterization tests for old_format
 4 files changed, 517 insertions(+)
 create mode 100644 evidence/10-legacy-baseline.txt
 create mode 100644 prompts/10-characterization-tests.txt
 create mode 100644 prompts/10-legacy-analysis.txt
 create mode 100644 tests/legacy/test_old_format.py
6e6341b (HEAD -> main) Characterization tests for old_format
729da02 Update ADR commit reference in ledger
5ad00e2 (origin/main) ADR 0001
(.venv) garsande@Garg:~/Assignment-5$
(.venv) garsande@Garg:~/Assignment-5$
(.venv) garsande@Garg:~/Assignment-5$
(.venv) garsande@Garg:~/Assignment-5$
````

### D. Claude refactoring response — summary of supplied response

Claude reported modifying only `legacy/old_format.py` (58 additions, 14 removals), adding type hints, docstrings and constants, caching splits, and preserving function names, room mapping, CLI block and row evaluation order. It reported 80 legacy tests passing, L1–L5 holding, 341 full-suite passes and the same four R11 failures, identical seven-line sample output, and no whitespace errors. It reported zero differences across 40,007 time inputs and 161,280 row inputs, including exception classes and messages. Claude stopped without committing; the human subsequently verified and committed the change. The intermediate editing display is not treated as final source.

### E. Human verification after refactoring

````text
python -m pytest tests/legacy -v

python tools/check_layers.py

python -m pytest

python -m legacy.old_format legacy/old_bookings.csv \
  | diff -u evidence/10-legacy-baseline.txt -

git diff 6e6341b -- tests/legacy/

git diff 6e6341b -- app/ frontend/ tests/acceptance/

git diff a5-tests-locked -- tests/acceptance/ \
  ':!tests/acceptance/test_r11_daily_limit.py'

git diff -- legacy/old_format.py

git diff --check

git status --short
=================================================================== test session starts ====================================================================
platform linux -- Python 3.12.3, pytest-9.2.0, pluggy-1.7.0 -- /home/garsande/Assignment-5/.venv/bin/python
cachedir: .pytest_cache
rootdir: /home/garsande/Assignment-5
configfile: pytest.ini
plugins: anyio-4.16.0
collected 80 items

tests/legacy/test_old_format.py::test_legacy_to_24h_am_time[9:00 AM-09:00] PASSED                                                                    [  1%]
tests/legacy/test_old_format.py::test_legacy_to_24h_am_time[10:30 AM-10:30] PASSED                                                                   [  2%]
tests/legacy/test_old_format.py::test_legacy_to_24h_am_time[9:05 AM-09:05] PASSED                                                                    [  3%]
tests/legacy/test_old_format.py::test_legacy_to_24h_am_time[ 9:00 AM -09:00] PASSED                                                                  [  5%]
tests/legacy/test_old_format.py::test_legacy_to_24h_pm_time[1:00 PM-13:00] PASSED                                                                    [  6%]
tests/legacy/test_old_format.py::test_legacy_to_24h_pm_time[2:00 PM-14:00] PASSED                                                                    [  7%]
tests/legacy/test_old_format.py::test_legacy_to_24h_pm_time[11:30 PM-23:30] PASSED                                                                   [  8%]
tests/legacy/test_old_format.py::test_legacy_to_24h_24_hour_input_without_suffix[8:30-08:30] PASSED                                                  [ 10%]
tests/legacy/test_old_format.py::test_legacy_to_24h_24_hour_input_without_suffix[22:00-22:00] PASSED                                                 [ 11%]
tests/legacy/test_old_format.py::test_legacy_to_24h_24_hour_input_without_suffix[09:00-09:00] PASSED                                                 [ 12%]
tests/legacy/test_old_format.py::test_legacy_to_24h_24_hour_input_without_suffix[0:00 AM-00:00] PASSED                                               [ 13%]
tests/legacy/test_old_format.py::test_legacy_to_24h_extra_colon_components_dropped[9:00:00 AM-09:00] PASSED                                          [ 15%]
tests/legacy/test_old_format.py::test_legacy_to_24h_extra_colon_components_dropped[1:30:45 PM-13:30] PASSED                                          [ 16%]
tests/legacy/test_old_format.py::test_legacy_to_24h_extra_words_after_suffix_ignored[9:00 PM extra-21:00] PASSED                                     [ 17%]
tests/legacy/test_old_format.py::test_legacy_to_24h_extra_words_after_suffix_ignored[9:00 PM PM-21:00] PASSED                                        [ 18%]
tests/legacy/test_old_format.py::test_legacy_to_24h_extra_words_after_suffix_ignored[9:00 A.M.-09:00] PASSED                                         [ 20%]
tests/legacy/test_old_format.py::test_legacy_to_24h_hour_parsed_with_int_semantics[+9:00-09:00] PASSED                                               [ 21%]
tests/legacy/test_old_format.py::test_legacy_to_24h_hour_parsed_with_int_semantics[\u0661:00-01:00] PASSED                                           [ 22%]
tests/legacy/test_old_format.py::test_legacy_to_24h_noon_pm_adds_12[12:30 PM-24:30] PASSED                                                           [ 23%]
tests/legacy/test_old_format.py::test_legacy_to_24h_noon_pm_adds_12[12:00 PM-24:00] PASSED                                                           [ 25%]
tests/legacy/test_old_format.py::test_legacy_to_24h_midnight_am_not_converted[12:00 AM-12:00] PASSED                                                 [ 26%]
tests/legacy/test_old_format.py::test_legacy_to_24h_midnight_am_not_converted[12:30 AM-12:30] PASSED                                                 [ 27%]
tests/legacy/test_old_format.py::test_legacy_to_24h_lowercase_pm_ignored[3:00 pm-03:00] PASSED                                                       [ 28%]
tests/legacy/test_old_format.py::test_legacy_to_24h_lowercase_pm_ignored[4:00 Pm-04:00] PASSED                                                       [ 30%]
tests/legacy/test_old_format.py::test_legacy_to_24h_single_digit_minute_not_padded PASSED                                                            [ 31%]
tests/legacy/test_old_format.py::test_legacy_to_24h_suffix_without_space_kept PASSED                                                                 [ 32%]
tests/legacy/test_old_format.py::test_legacy_to_24h_hour_13_pm_gives_25 PASSED                                                                       [ 33%]
tests/legacy/test_old_format.py::test_legacy_to_24h_tab_before_pm_not_split[9:00\tPM-09:00\tPM] PASSED                                               [ 35%]
tests/legacy/test_old_format.py::test_legacy_to_24h_tab_before_pm_not_split[\t9:00\tPM-09:00\tPM] PASSED                                             [ 36%]
tests/legacy/test_old_format.py::test_legacy_to_24h_repeated_spaces_before_pm_lose_pm[9:00  PM-09:00] PASSED                                         [ 37%]
tests/legacy/test_old_format.py::test_legacy_to_24h_repeated_spaces_before_pm_lose_pm[9:00   PM-09:00] PASSED                                        [ 38%]
tests/legacy/test_old_format.py::test_legacy_to_24h_repeated_spaces_before_pm_lose_pm[1:00  PM-01:00] PASSED                                         [ 40%]
tests/legacy/test_old_format.py::test_legacy_to_24h_non_numeric_minutes_kept[9:xx AM-09:xx] PASSED                                                   [ 41%]
tests/legacy/test_old_format.py::test_legacy_to_24h_non_numeric_minutes_kept[9:ab-09:ab] PASSED                                                      [ 42%]
tests/legacy/test_old_format.py::test_legacy_to_24h_negative_hour_accepted[-1:00--1:00] PASSED                                                       [ 43%]
tests/legacy/test_old_format.py::test_legacy_to_24h_negative_hour_accepted[-1:00 PM-11:00] PASSED                                                    [ 45%]
tests/legacy/test_old_format.py::test_legacy_to_24h_no_colon_raises_index_error[9] PASSED                                                            [ 46%]
tests/legacy/test_old_format.py::test_legacy_to_24h_no_colon_raises_index_error[ 9 :00] PASSED                                                       [ 47%]
tests/legacy/test_old_format.py::test_legacy_to_24h_non_numeric_hour_raises_value_error[x:00 AM] PASSED                                              [ 48%]
tests/legacy/test_old_format.py::test_legacy_to_24h_non_numeric_hour_raises_value_error[] PASSED                                                     [ 50%]
tests/legacy/test_old_format.py::test_legacy_to_24h_non_string_raises_attribute_error[None] PASSED                                                   [ 51%]
tests/legacy/test_old_format.py::test_legacy_to_24h_non_string_raises_attribute_error[900] PASSED                                                    [ 52%]
tests/legacy/test_old_format.py::test_legacy_to_24h_non_string_raises_attribute_error[9.5] PASSED                                                    [ 53%]
tests/legacy/test_old_format.py::test_legacy_to_24h_non_string_raises_attribute_error[value3] PASSED                                                 [ 55%]
tests/legacy/test_old_format.py::test_legacy_to_24h_bytes_raises_type_error PASSED                                                                   [ 56%]
tests/legacy/test_old_format.py::test_legacy_parse_old_row_normal_row PASSED                                                                         [ 57%]
tests/legacy/test_old_format.py::test_legacy_parse_old_row_trims_and_capitalizes_first_letter PASSED                                                 [ 58%]
tests/legacy/test_old_format.py::test_legacy_parse_old_row_two_digit_year_and_padding[12/1/31-2031-12-01] PASSED                                     [ 60%]
tests/legacy/test_old_format.py::test_legacy_parse_old_row_two_digit_year_and_padding[03/02/2031-2031-03-02] PASSED                                  [ 61%]
tests/legacy/test_old_format.py::test_legacy_parse_old_row_two_digit_year_and_padding[ 3/14/2031 -2031-03-14] PASSED                                 [ 62%]
tests/legacy/test_old_format.py::test_legacy_parse_old_row_extra_keys_ignored PASSED                                                                 [ 63%]
tests/legacy/test_old_format.py::test_legacy_parse_old_row_two_digit_year_99_becomes_2099 PASSED                                                     [ 65%]
tests/legacy/test_old_format.py::test_legacy_parse_old_row_extra_date_components_ignored[3/14/2031/9] PASSED                                         [ 66%]
tests/legacy/test_old_format.py::test_legacy_parse_old_row_extra_date_components_ignored[3/14/2031/9/x] PASSED                                       [ 67%]
tests/legacy/test_old_format.py::test_legacy_parse_old_row_only_first_character_upper_cased[ANA lee-ANA lee] PASSED                                  [ 68%]
tests/legacy/test_old_format.py::test_legacy_parse_old_row_only_first_character_upper_cased[\xe9lodie-\xc9lodie] PASSED                              [ 70%]
tests/legacy/test_old_format.py::test_legacy_parse_old_row_only_first_character_upper_cased[1ana-1ana] PASSED                                        [ 71%]
tests/legacy/test_old_format.py::test_legacy_parse_old_row_only_first_character_upper_cased[\u01c6eljko-\u01c4eljko] PASSED                          [ 72%]
tests/legacy/test_old_format.py::test_legacy_parse_old_row_sharp_s_name PASSED                                                                       [ 73%]
tests/legacy/test_old_format.py::test_legacy_parse_old_row_noon_pm_row PASSED                                                                        [ 75%]
tests/legacy/test_old_format.py::test_legacy_parse_old_row_lowercase_pm_row PASSED                                                                   [ 76%]
tests/legacy/test_old_format.py::test_legacy_parse_old_row_single_digit_minute_row PASSED                                                            [ 77%]
tests/legacy/test_old_format.py::test_legacy_parse_old_row_no_date_validation[13/45/2031-2031-13-45] PASSED                                          [ 78%]
tests/legacy/test_old_format.py::test_legacy_parse_old_row_no_date_validation[14/3/2031-2031-14-03] PASSED                                           [ 80%]
tests/legacy/test_old_format.py::test_legacy_parse_old_row_no_date_validation[3/14/1-1-03-14] PASSED                                                 [ 81%]
tests/legacy/test_old_format.py::test_legacy_parse_old_row_no_date_validation[3/14/031-031-03-14] PASSED                                             [ 82%]
tests/legacy/test_old_format.py::test_legacy_parse_old_row_unknown_room_raises_key_error[Room E] PASSED                                              [ 83%]
tests/legacy/test_old_format.py::test_legacy_parse_old_row_unknown_room_raises_key_error[room a] PASSED                                              [ 85%]
tests/legacy/test_old_format.py::test_legacy_parse_old_row_unknown_room_raises_key_error[Room  A] PASSED                                             [ 86%]
tests/legacy/test_old_format.py::test_legacy_parse_old_row_empty_name_raises_index_error[] PASSED                                                    [ 87%]
tests/legacy/test_old_format.py::test_legacy_parse_old_row_empty_name_raises_index_error[   ] PASSED                                                 [ 88%]
tests/legacy/test_old_format.py::test_legacy_parse_old_row_bad_date_raises_index_error[2031-03-14] PASSED                                            [ 90%]
tests/legacy/test_old_format.py::test_legacy_parse_old_row_bad_date_raises_index_error[3/14] PASSED                                                  [ 91%]
tests/legacy/test_old_format.py::test_legacy_parse_old_row_missing_field_raises_key_error[room] PASSED                                               [ 92%]
tests/legacy/test_old_format.py::test_legacy_parse_old_row_missing_field_raises_key_error[day] PASSED                                                [ 93%]
tests/legacy/test_old_format.py::test_legacy_parse_old_row_missing_field_raises_key_error[from] PASSED                                               [ 95%]
tests/legacy/test_old_format.py::test_legacy_parse_old_row_missing_field_raises_key_error[to] PASSED                                                 [ 96%]
tests/legacy/test_old_format.py::test_legacy_parse_old_row_missing_field_raises_key_error[who] PASSED                                                [ 97%]
tests/legacy/test_old_format.py::test_legacy_parse_old_row_none_name_raises_attribute_error PASSED                                                   [ 98%]
tests/legacy/test_old_format.py::test_legacy_cli_sample_output PASSED                                                                                [100%]

==================================================================== 80 passed in 0.14s ====================================================================
Layer check passed: L1 to L5 hold.
=================================================================== test session starts ====================================================================
platform linux -- Python 3.12.3, pytest-9.2.0, pluggy-1.7.0
rootdir: /home/garsande/Assignment-5
configfile: pytest.ini
testpaths: tests
plugins: anyio-4.16.0
collected 345 items

tests/acceptance/test_r01_rooms.py ...                                                                                                               [  0%]
tests/acceptance/test_r02_list_bookings.py ...FF.................................                                                                    [ 11%]
tests/acceptance/test_r03_request_shape.py ......................................................................................                    [ 36%]
tests/acceptance/test_r04_name.py ................                                                                                                   [ 41%]
tests/acceptance/test_r05_times.py ..........................                                                                                        [ 48%]
tests/acceptance/test_r06_room.py ..........                                                                                                         [ 51%]
tests/acceptance/test_r07_overlap.py ...........F..F..                                                                                               [ 56%]
tests/acceptance/test_r08_cancel.py ................                                                                                                 [ 61%]
tests/acceptance/test_r09_errors.py ..........................                                                                                       [ 68%]
tests/acceptance/test_r10_application.py ............                                                                                                [ 72%]
tests/acceptance/test_r11_daily_limit.py ...............                                                                                             [ 76%]
tests/legacy/test_old_format.py ................................................................................                                     [100%]

========================================================================= FAILURES =========================================================================
__________________________________________________________ test_r2_ordered_by_room_id_then_start ___________________________________________________________

client = <starlette.testclient.TestClient object at 0x71bd5a5852e0>

    def test_r2_ordered_by_room_id_then_start(client):
        b1 = book(client, room_id=3, start="14:00", end="15:00")
        b2 = book(client, room_id=1, start="16:00", end="17:00")
>       b3 = book(client, room_id=3, start="09:00", end="10:00")
             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests/acceptance/test_r02_list_bookings.py:32:
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

client = <starlette.testclient.TestClient object at 0x71bd5a5852e0>, overrides = {'room_id': 3, 'start': '09:00', 'end': '10:00'}

    def book(client, **overrides):
        """Create a booking that must succeed; return the booking object."""
        r = client.post("/api/bookings", json=body(**overrides))
>       assert r.status_code == 201, r.text
               ^^^^^^^^^^^^^^^^^^^^
E       AssertionError: {"error":"daily_limit","message":"That person already has 2 bookings on that date."}

tests/acceptance/_rb_helpers.py:54: AssertionError
________________________________________________________ test_r2_room_filter_returns_only_that_room ________________________________________________________

client = <starlette.testclient.TestClient object at 0x71bd5a59f4d0>

    def test_r2_room_filter_returns_only_that_room(client):
        a = book(client, room_id=2, start="10:00", end="11:00")
        b = book(client, room_id=2, start="08:00", end="09:00")
>       book(client, room_id=1)

tests/acceptance/test_r02_list_bookings.py:43:
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

client = <starlette.testclient.TestClient object at 0x71bd5a59f4d0>, overrides = {'room_id': 1}

    def book(client, **overrides):
        """Create a booking that must succeed; return the booking object."""
        r = client.post("/api/bookings", json=body(**overrides))
>       assert r.status_code == 201, r.text
               ^^^^^^^^^^^^^^^^^^^^
E       AssertionError: {"error":"daily_limit","message":"That person already has 2 bookings on that date."}

tests/acceptance/_rb_helpers.py:54: AssertionError
____________________________________________________ test_r7_gap_filled_between_two_bookings_is_allowed ____________________________________________________

client = <starlette.testclient.TestClient object at 0x71bd59362db0>

    def test_r7_gap_filled_between_two_bookings_is_allowed(client):
        book(client, room_id=1, start="09:00", end="10:00")
        book(client, room_id=1, start="11:00", end="12:00")
        r = client.post("/api/bookings", json=body(room_id=1, start="10:00", end="11:00"))
>       assert r.status_code == 201
E       assert 409 == 201
E        +  where 409 = <Response [409 Conflict]>.status_code

tests/acceptance/test_r07_overlap.py:62: AssertionError
_________________________________________________ test_r7_overlap_with_one_of_several_bookings_is_overlap __________________________________________________

client = <starlette.testclient.TestClient object at 0x71bd5a59edb0>

    def test_r7_overlap_with_one_of_several_bookings_is_overlap(client):
        book(client, room_id=3, start="08:00", end="09:00")
        book(client, room_id=3, start="12:00", end="13:00")
>       book(client, room_id=4, start="10:00", end="11:00")

tests/acceptance/test_r07_overlap.py:81:
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

client = <starlette.testclient.TestClient object at 0x71bd5a59edb0>, overrides = {'room_id': 4, 'start': '10:00', 'end': '11:00'}

    def book(client, **overrides):
        """Create a booking that must succeed; return the booking object."""
        r = client.post("/api/bookings", json=body(**overrides))
>       assert r.status_code == 201, r.text
               ^^^^^^^^^^^^^^^^^^^^
E       AssertionError: {"error":"daily_limit","message":"That person already has 2 bookings on that date."}

tests/acceptance/_rb_helpers.py:54: AssertionError
================================================================= short test summary info ==================================================================
FAILED tests/acceptance/test_r02_list_bookings.py::test_r2_ordered_by_room_id_then_start - AssertionError: {"error":"daily_limit","message":"That person already has 2 bookings on that date."}
FAILED tests/acceptance/test_r02_list_bookings.py::test_r2_room_filter_returns_only_that_room - AssertionError: {"error":"daily_limit","message":"That person already has 2 bookings on that date."}
FAILED tests/acceptance/test_r07_overlap.py::test_r7_gap_filled_between_two_bookings_is_allowed - assert 409 == 201
FAILED tests/acceptance/test_r07_overlap.py::test_r7_overlap_with_one_of_several_bookings_is_overlap - AssertionError: {"error":"daily_limit","message":"That person already has 2 bookings on that date."}
============================================================== 4 failed, 341 passed in 21.58s ==============================================================
diff --git a/legacy/old_format.py b/legacy/old_format.py
index 68fac2d..8c765a9 100644
--- a/legacy/old_format.py
+++ b/legacy/old_format.py
@@ -9,27 +9,71 @@ Run it on the sample export:
     python -m legacy.old_format legacy/old_bookings.csv
 """

+from collections.abc import Mapping
+
 ROOMS = {"Room A": 1, "Room B": 2, "Room C": 3, "Room D": 4}

+# Time text, for example "1:30 PM".
+WORD_SEPARATOR = " "  # exactly one space: tabs and runs of spaces are not separators
+TIME_SEPARATOR = ":"
+PM_SUFFIX = "PM"  # matched exactly: "pm" or "Pm" is not recognized
+PM_HOUR_OFFSET = 12  # added to every PM hour, 12 PM included
+
+# Date text, month first, for example "3/14/2031" or "12/1/31".
+DATE_SEPARATOR = "/"
+ISO_SEPARATOR = "-"
+SHORT_YEAR_LENGTH = 2
+SHORT_YEAR_CENTURY = "20"  # every two-digit year is placed in the 2000s
+
+# Hours, months and days are left-padded with zeros to this width.
+PADDED_WIDTH = 2
+
+
+def to_24h(text: str) -> str:
+    """Convert an old-system time such as "1:30 PM" to "HH:MM" text.
+
+    Only the first word, split on single spaces, holds the time. The hour is read
+    with int() and zero-padded; the minutes are copied as written, without padding
+    or checks. If the second word is exactly "PM", 12 is added to the hour.
+
+    Raises ValueError if the hour is not an integer, and IndexError if the first
+    word has no colon.
+    """
+    words = text.strip().split(WORD_SEPARATOR)
+    clock = words[0].split(TIME_SEPARATOR)
 ESCOC













parators

















read
dding


rst





 ESCOD
index 68fac2d..8c765a9 100644
--- a/legacy/old_format.py
+++ b/legacy/old_format.py
@@ -9,27 +9,71 @@ Run it on the sample export:
     python -m legacy.old_format legacy/old_bookings.csv
 """

+from collections.abc import Mapping
+
 ROOMS = {"Room A": 1, "Room B": 2, "Room C": 3, "Room D": 4}

+# Time text, for example "1:30 PM".
+WORD_SEPARATOR = " "  # exactly one space: tabs and runs of spaces are not separators
+TIME_SEPARATOR = ":"
+PM_SUFFIX = "PM"  # matched exactly: "pm" or "Pm" is not recognized
+PM_HOUR_OFFSET = 12  # added to every PM hour, 12 PM included
+
+# Date text, month first, for example "3/14/2031" or "12/1/31".
+DATE_SEPARATOR = "/"
+ISO_SEPARATOR = "-"
+SHORT_YEAR_LENGTH = 2
+SHORT_YEAR_CENTURY = "20"  # every two-digit year is placed in the 2000s
+
+# Hours, months and days are left-padded with zeros to this width.
+PADDED_WIDTH = 2
+
+
+def to_24h(text: str) -> str:
+    """Convert an old-system time such as "1:30 PM" to "HH:MM" text.
+
+    Only the first word, split on single spaces, holds the time. The hour is read
+    with int() and zero-padded; the minutes are copied as written, without padding
+    or checks. If the second word is exactly "PM", 12 is added to the hour.
+
+    Raises ValueError if the hour is not an integer, and IndexError if the first
+    word has no colon.
+    """
+    words = text.strip().split(WORD_SEPARATOR)
+    clock = words[0].split(TIME_SEPARATOR)
+    hour = int(clock[0])
+    minutes = clock[1]
+    if len(words) > 1 and words[1] == PM_SUFFIX:
+        hour = hour + PM_HOUR_OFFSET
+    return str(hour).zfill(PADDED_WIDTH) + TIME_SEPARATOR + minutes
+

-def to_24h(text):
-    parts = text.strip().split(" ")
-    h = int(parts[0].split(":")[0])
-    m = parts[0].split(":")[1]
-    if len(parts) > 1 and parts[1] == "PM":
-        h = h + 12
-    return str(h).zfill(2) + ":" + m
+def parse_old_row(row: Mapping[str, str]) -> dict[str, int | str]:
+    """Convert one row of the old export into a booking dict for the new backend.

+    The row needs the keys "room", "day", "from", "to" and "who". The room name is
+    looked up exactly, after trimming. The day is read as month/day/year; any parts
+    after the year are ignored, and nothing is checked against the calendar. The
+    name is trimmed, and its first character is upper-cased with str.upper().

-def parse_old_row(row):
+    Raises KeyError for a missing key or an unknown room, and IndexError for a day
+    with fewer than three parts or an empty name.
+    """
     room = ROOMS[row["room"].strip()]
     day = row["day"].strip()
-    month = day.split("/")[0]
-    d = day.split("/")[1]
-    year = day.split("/")[2]
-    if len(year) == 2:
-        year = "20" + year
-    date = year + "-" + month.zfill(2) + "-" + d.zfill(2)
+    date_parts = day.split(DATE_SEPARATOR)
+    month = date_parts[0]
+    day_of_month = date_parts[1]
+    year = date_parts[2]
+    if len(year) == SHORT_YEAR_LENGTH:
+        year = SHORT_YEAR_CENTURY + year
+    date = (
+        year
+        + ISO_SEPARATOR
+        + month.zfill(PADDED_WIDTH)
+        + ISO_SEPARATOR
+        + day_of_month.zfill(PADDED_WIDTH)
+    )
     name = row["who"].strip()
     name = name[0].upper() + name[1:]
     return {
 M legacy/old_format.py
?? prompts/10-legacy-refactor.txt
(.venv) garsande@Garg:~/Assignment-5$
````

