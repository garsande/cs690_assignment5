# Part 8 — R11 daily limit evidence

## Commit sequence

- `091d96a` — Spec: R11 daily limit
- `4671556` — Test: R11
- `328eb4e` — R11: daily limit

The failing-test run supplied for review occurred after the test commit and before implementation. It must not be represented as a pre-commit run.

## Review and decisions

Accepted `strip().casefold()` for caseless comparison, preserving D3 stored names. The repository checks overlap before the daily limit and inserts within a single BEGIN IMMEDIATE transaction. The service supplies the matching predicate and maximum of two; routes maps daily_limit to 409. No schema migration is required. The previous surrogate rejection remains in place. Reviewed the three uploaded source files statically, not by independently executing the backend.

## Verification summary

| Check | Result |
|---|---|
| Before implementation | 7 failed, 8 passed in 2.36s |
| R11 after implementation | 15 passed in 3.02s |
| Acceptance suite | 4 failed, 261 passed in 30.26s |
| Full suite | 4 failed, 261 passed in 29.93s |
| Layers | L1–L5 hold |
| Implementation diff | 3 files, 52 insertions, 12 deletions |
| Protected file and locked test diffs | No output in supplied local verification |
| Whitespace check | No output |

## Remaining conflicts

- `test_r02_list_bookings.py::test_r2_ordered_by_room_id_then_start`
- `test_r02_list_bookings.py::test_r2_room_filter_returns_only_that_room`
- `test_r07_overlap.py::test_r7_gap_filled_between_two_bookings_is_allowed`
- `test_r07_overlap.py::test_r7_overlap_with_one_of_several_bookings_is_overlap`

These original tests attempt a third booking for the same default person on the same date. Three fail during setup; the gap-filling test expects 201 but receives 409. Preserve the locked tests and R11. The all-tests-pass requirement remains unmet; instructor clarification is needed. Record these conflicts in REPORT.md. The original plan and historical specification decisions remain unchanged; the latter still contains potentially confusing Version 1 wording.

## Browser evidence

Both supplied screenshots were visually reviewed. On March 14, 2031, Quiet Room A shows Ana 09:00–10:00 and Quiet Room B shows ANA 11:00–12:00. The attempted Group Room C booking for ana 13:00–14:00 is rejected with “You already have 2 bookings on that day. Cancel one to book another.” In the second screenshot Room A is free, Room B remains booked, and Room C shows ana 13:00–14:00 with “Booked 13:00 to 14:00 for ana.”

- `evidence/page-daily-limit.png`
- `evidence/page-daily-limit-after-cancel.png`

Screenshots establish visible UI behavior, not raw HTTP responses or database atomicity.

## Transcripts

### Pre-implementation test run

```text
 python3 -m pytest tests/acceptance/test_r11_daily_limit.py --collect-only -q

python3 -m pytest tests/acceptance/test_r11_daily_limit.py -q

python3 tools/check_layers.py

git diff a5-tests-locked -- tests/acceptance/ ':!tests/acceptance/test_r11_daily_limit.py'

git status --short
tests/acceptance/test_r11_daily_limit.py::test_r11_first_two_bookings_are_allowed
tests/acceptance/test_r11_daily_limit.py::test_r11_third_booking_across_rooms_is_rejected
tests/acceptance/test_r11_daily_limit.py::test_r11_name_comparison_ignores_case
tests/acceptance/test_r11_daily_limit.py::test_r11_name_comparison_ignores_surrounding_spaces
tests/acceptance/test_r11_daily_limit.py::test_r11_cancellation_frees_a_booking_place
tests/acceptance/test_r11_daily_limit.py::test_r11_same_person_on_another_date_is_allowed
tests/acceptance/test_r11_daily_limit.py::test_r11_different_person_on_same_date_is_allowed
tests/acceptance/test_r11_daily_limit.py::test_r11_third_booking_in_same_room_is_rejected
tests/acceptance/test_r11_daily_limit.py::test_r11_earlier_validation_rules_take_precedence[overrides0-422-invalid_request]
tests/acceptance/test_r11_daily_limit.py::test_r11_earlier_validation_rules_take_precedence[overrides1-422-invalid_name]
tests/acceptance/test_r11_daily_limit.py::test_r11_earlier_validation_rules_take_precedence[overrides2-422-invalid_time]
tests/acceptance/test_r11_daily_limit.py::test_r11_earlier_validation_rules_take_precedence[overrides3-404-room_not_found]
tests/acceptance/test_r11_daily_limit.py::test_r11_earlier_validation_rules_take_precedence[overrides4-409-overlap]
tests/acceptance/test_r11_daily_limit.py::test_r11_limit_survives_application_restart
tests/acceptance/test_r11_daily_limit.py::test_r11_concurrent_requests_cannot_exceed_limit

15 tests collected in 0.02s
.FFFF..F.....FF                                                                                                                                      [100%]
========================================================================= FAILURES =========================================================================
_____________________________________________________ test_r11_third_booking_across_rooms_is_rejected ______________________________________________________

client = <starlette.testclient.TestClient object at 0x708928a1dbe0>

    def test_r11_third_booking_across_rooms_is_rejected(client):
        _two_bookings(client)

>       assert_post_error(
            client,
            body(
                room_id=3,
                start="13:00",
                end="14:00",
                booked_by="Ana",
            ),
            409,
            "daily_limit",
        )

tests/acceptance/test_r11_daily_limit.py:49:
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
tests/acceptance/_rb_helpers.py:140: in assert_post_error
    assert_error(r, status, code)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

response = <Response [201 Created]>, status = 409, code = 'daily_limit'

    def assert_error(response, status, code):
        """R9: status, error code, and a body with exactly `error` and `message`."""
>       assert response.status_code == status, response.text
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
E       AssertionError: {"id":3,"room_id":3,"date":"2031-03-14","start":"13:00","end":"14:00","booked_by":"Ana"}

tests/acceptance/_rb_helpers.py:119: AssertionError
__________________________________________________________ test_r11_name_comparison_ignores_case ___________________________________________________________

client = <starlette.testclient.TestClient object at 0x708928a61010>

    def test_r11_name_comparison_ignores_case(client):
        book(client, room_id=1, booked_by="Ana")
        book(client, room_id=2, booked_by="ANA")

>       assert_post_error(
            client,
            body(room_id=3, booked_by="ana"),
            409,
            "daily_limit",
        )

tests/acceptance/test_r11_daily_limit.py:66:
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
tests/acceptance/_rb_helpers.py:140: in assert_post_error
    assert_error(r, status, code)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

response = <Response [201 Created]>, status = 409, code = 'daily_limit'

    def assert_error(response, status, code):
        """R9: status, error code, and a body with exactly `error` and `message`."""
>       assert response.status_code == status, response.text
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
E       AssertionError: {"id":3,"room_id":3,"date":"2031-03-14","start":"09:00","end":"10:30","booked_by":"ana"}

tests/acceptance/_rb_helpers.py:119: AssertionError
___________________________________________________ test_r11_name_comparison_ignores_surrounding_spaces ____________________________________________________

client = <starlette.testclient.TestClient object at 0x708928a63c20>

    def test_r11_name_comparison_ignores_surrounding_spaces(client):
        first = book(
            client, room_id=1, booked_by="  Ana  "
        )
        second = book(
            client, room_id=2, booked_by="ANA"
        )

        assert first["booked_by"] == "Ana"
        assert second["booked_by"] == "ANA"

>       assert_post_error(
            client,
            body(room_id=3, booked_by="  aNa  "),
            409,
            "daily_limit",
        )

tests/acceptance/test_r11_daily_limit.py:85:
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
tests/acceptance/_rb_helpers.py:140: in assert_post_error
    assert_error(r, status, code)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

response = <Response [201 Created]>, status = 409, code = 'daily_limit'

    def assert_error(response, status, code):
        """R9: status, error code, and a body with exactly `error` and `message`."""
>       assert response.status_code == status, response.text
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
E       AssertionError: {"id":3,"room_id":3,"date":"2031-03-14","start":"09:00","end":"10:30","booked_by":"aNa"}

tests/acceptance/_rb_helpers.py:119: AssertionError
_______________________________________________________ test_r11_cancellation_frees_a_booking_place ________________________________________________________

client = <starlette.testclient.TestClient object at 0x708928a1eea0>

    def test_r11_cancellation_frees_a_booking_place(client):
        first, second = _two_bookings(client)

        replacement = body(
            room_id=3,
            start="13:00",
            end="14:00",
            booked_by="Ana",
        )

>       assert_post_error(
            client, replacement, 409, "daily_limit"
        )

tests/acceptance/test_r11_daily_limit.py:103:
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
tests/acceptance/_rb_helpers.py:140: in assert_post_error
    assert_error(r, status, code)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

response = <Response [201 Created]>, status = 409, code = 'daily_limit'

    def assert_error(response, status, code):
        """R9: status, error code, and a body with exactly `error` and `message`."""
>       assert response.status_code == status, response.text
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
E       AssertionError: {"id":3,"room_id":3,"date":"2031-03-14","start":"13:00","end":"14:00","booked_by":"Ana"}

tests/acceptance/_rb_helpers.py:119: AssertionError
_____________________________________________________ test_r11_third_booking_in_same_room_is_rejected ______________________________________________________

client = <starlette.testclient.TestClient object at 0x708928a1f500>

    def test_r11_third_booking_in_same_room_is_rejected(client):
        book(
            client,
            room_id=1,
            start="09:00",
            end="10:00",
            booked_by="Ana",
        )
        book(
            client,
            room_id=1,
            start="10:00",
            end="11:00",
            booked_by="Ana",
        )

>       assert_post_error(
            client,
            body(
                room_id=1,
                start="11:00",
                end="12:00",
                booked_by="Ana",
            ),
            409,
            "daily_limit",
        )

tests/acceptance/test_r11_daily_limit.py:169:
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
tests/acceptance/_rb_helpers.py:140: in assert_post_error
    assert_error(r, status, code)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

response = <Response [201 Created]>, status = 409, code = 'daily_limit'

    def assert_error(response, status, code):
        """R9: status, error code, and a body with exactly `error` and `message`."""
>       assert response.status_code == status, response.text
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
E       AssertionError: {"id":3,"room_id":1,"date":"2031-03-14","start":"11:00","end":"12:00","booked_by":"Ana"}

tests/acceptance/_rb_helpers.py:119: AssertionError
_______________________________________________________ test_r11_limit_survives_application_restart ________________________________________________________

new_client = <function new_client.<locals>.make at 0x708928a28b80>

    def test_r11_limit_survives_application_restart(new_client):
        original = new_client("daily_limit.db")
        first, second = _two_bookings(original)

        restarted = new_client("daily_limit.db")

        assert list_bookings(restarted) == [first, second]

>       assert_post_error(
            restarted,
            body(room_id=3, booked_by="ANA"),
            409,
            "daily_limit",
        )

tests/acceptance/test_r11_daily_limit.py:224:
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
tests/acceptance/_rb_helpers.py:140: in assert_post_error
    assert_error(r, status, code)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

response = <Response [201 Created]>, status = 409, code = 'daily_limit'

    def assert_error(response, status, code):
        """R9: status, error code, and a body with exactly `error` and `message`."""
>       assert response.status_code == status, response.text
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
E       AssertionError: {"id":3,"room_id":3,"date":"2031-03-14","start":"09:00","end":"10:30","booked_by":"ANA"}

tests/acceptance/_rb_helpers.py:119: AssertionError
_____________________________________________________ test_r11_concurrent_requests_cannot_exceed_limit _____________________________________________________

client = <starlette.testclient.TestClient object at 0x708928a1cc20>

    def test_r11_concurrent_requests_cannot_exceed_limit(client):
        workers = 4
        timeout = 30

        barrier = threading.Barrier(
            workers, timeout=timeout
        )

        def worker(room_id):
            barrier.wait()

            return client.post(
                "/api/bookings",
                json=body(
                    room_id=room_id,
                    booked_by="Ana",
                ),
            )

        pool = ThreadPoolExecutor(max_workers=workers)

        try:
            futures = [
                pool.submit(worker, room_id)
                for room_id in range(1, workers + 1)
            ]

            responses = [
                future.result(timeout=timeout)
                for future in futures
            ]

        finally:
            barrier.abort()
            pool.shutdown(
                wait=False,
                cancel_futures=True,
            )

        created = [
            response for response in responses
            if response.status_code == 201
        ]
        rejected = [
            response for response in responses
            if response.status_code != 201
        ]

>       assert len(created) == 2, [
            response.status_code
            for response in responses
        ]
E       AssertionError: [201, 201, 201, 201]
E       assert 4 == 2
E        +  where 4 = len([<Response [201 Created]>, <Response [201 Created]>, <Response [201 Created]>, <Response [201 Created]>])

tests/acceptance/test_r11_daily_limit.py:280: AssertionError
================================================================= short test summary info ==================================================================
FAILED tests/acceptance/test_r11_daily_limit.py::test_r11_third_booking_across_rooms_is_rejected - AssertionError: {"id":3,"room_id":3,"date":"2031-03-14","start":"13:00","end":"14:00","booked_by":"Ana"}
FAILED tests/acceptance/test_r11_daily_limit.py::test_r11_name_comparison_ignores_case - AssertionError: {"id":3,"room_id":3,"date":"2031-03-14","start":"09:00","end":"10:30","booked_by":"ana"}
FAILED tests/acceptance/test_r11_daily_limit.py::test_r11_name_comparison_ignores_surrounding_spaces - AssertionError: {"id":3,"room_id":3,"date":"2031-03-14","start":"09:00","end":"10:30","booked_by":"aNa"}
FAILED tests/acceptance/test_r11_daily_limit.py::test_r11_cancellation_frees_a_booking_place - AssertionError: {"id":3,"room_id":3,"date":"2031-03-14","start":"13:00","end":"14:00","booked_by":"Ana"}
FAILED tests/acceptance/test_r11_daily_limit.py::test_r11_third_booking_in_same_room_is_rejected - AssertionError: {"id":3,"room_id":1,"date":"2031-03-14","start":"11:00","end":"12:00","booked_by":"Ana"}
FAILED tests/acceptance/test_r11_daily_limit.py::test_r11_limit_survives_application_restart - AssertionError: {"id":3,"room_id":3,"date":"2031-03-14","start":"09:00","end":"10:30","booked_by":"ANA"}
FAILED tests/acceptance/test_r11_daily_limit.py::test_r11_concurrent_requests_cannot_exceed_limit - AssertionError: [201, 201, 201, 201]
7 failed, 8 passed in 2.36s
Layer check passed: L1 to L5 hold.
```

### Claude implementation response

```text
Ran 2 shell commands

I'm proceeding with R11 as you asked; two stale docs (§7 and docs/plan.md still list the daily limit as not built) I'll flag at the end without editing them. The name-matching rule and the limit of 2 live in the service, and the repository does the overlap check and same-person count in one BEGIN IMMEDIATE transaction with no schema change. · summary

  Read 1 file

● Update(app/repository.py)
Added 28 lines, removed 6 lines
    return [dict(row) for row in rows]


def insert_booking_if_free(
    db_path: str, room_id: int, date: str, start: str, end: str, booked_by: str
) -> dict | None:
    """D6: check for overlap and insert in one write-serialized transaction.
# Why insert_booking_if_allowed did not insert.
CLASH = "clash"
PERSON_AT_LIMIT = "person_at_limit"

    Returns the new booking, or None when it would overlap an existing one.

def insert_booking_if_allowed(
    db_path: str,
    room_id: int,
    date: str,
    start: str,
    end: str,
    booked_by: str,
    *,
    is_same_person: Callable[[str], bool],
    max_per_person: int,
) -> dict | str:
    """D6 and R11: check, then insert, in one write-serialized transaction.

    In order: an overlapping booking in the same room and date gives CLASH; then,
    if `max_per_person` bookings on that date already have a `booked_by` for which
    `is_same_person` is true, PERSON_AT_LIMIT. Otherwise the booking is inserted and
    returned. The caller decides who counts as the same person.
    """
    with _connect(db_path) as conn:
        conn.execute("BEGIN IMMEDIATE")

            ).fetchone()
            if clash is not None:
                conn.execute("ROLLBACK")
                return None
                return CLASH
            names = conn.execute(
                "SELECT booked_by FROM bookings WHERE date = ?", (date,)
            ).fetchall()
            if sum(1 for (name,) in names if is_same_person(name)) >= max_per_person:
                conn.execute("ROLLBACK")
                return PERSON_AT_LIMIT
            cur = conn.execute(
                'INSERT INTO bookings (room_id, date, start, "end", booked_by)'
                " VALUES (?, ?, ?, ?, ?)",

● Update(app/repository.py)
Added 1 line, removed 1 line
from __future__ import annotations

import sqlite3
from collections.abc import Iterator
from collections.abc import Callable, Iterator
from contextlib import contextmanager

# Section 2: the four rooms. They never change.

  Read 1 file

● Update(app/service.py)
Added 4 lines
ROOM_NOT_FOUND = "room_not_found"
BOOKING_NOT_FOUND = "booking_not_found"
OVERLAP = "overlap"
DAILY_LIMIT = "daily_limit"

# R11: at most this many bookings per person per date, across all rooms.
_MAX_BOOKINGS_PER_PERSON_PER_DATE = 2

_REQUIRED_FIELDS = ("room_id", "date", "start", "end", "booked_by")

# ASCII digits only: "\d" would also match other Unicode decimal digits.

● Update(app/service.py)
Added 11 lines, removed 3 lines
        booking = self._check_request(payload)
        if not repository.room_exists(self.db_path, booking.room_id):
            raise RuleViolation(ROOM_NOT_FOUND, "That room does not exist.")
        created = repository.insert_booking_if_free(
        # R7 then R11, checked and inserted in one transaction (D6).
        person = _person_key(booking.booked_by)
        result = repository.insert_booking_if_allowed(
            self.db_path,
            booking.room_id,
            booking.date,
            booking.start,
            booking.end,
            booking.booked_by,
            is_same_person=lambda name: _person_key(name) == person,
            max_per_person=_MAX_BOOKINGS_PER_PERSON_PER_DATE,
        )
        if created is None:
        if result == repository.CLASH:
            raise RuleViolation(OVERLAP, "That room is already booked at that time.")
        return created
        if result == repository.PERSON_AT_LIMIT:
            raise RuleViolation(
                DAILY_LIMIT, "That person already has 2 bookings on that date."
            )
        return result

    def cancel_booking(self, id_raw: str) -> None:
        """R8."""

● Update(app/service.py)
Added 5 lines
    return any("\ud800" <= ch <= "\udfff" for ch in value)


def _person_key(booked_by: str) -> str:
    """R11: names match after trimming and ignoring upper and lower case."""
    return booked_by.strip().casefold()


def _minutes(value: str) -> int:
    return int(value[0:2]) * 60 + int(value[3:5])


● Update(app/routes.py)
Added 1 line
    "room_not_found": 404,
    "booking_not_found": 404,
    "overlap": 409,
    "daily_limit": 409,
}

# Any JSON integer at or past these bounds is outside SQLite's 64-bit range (D2).

● Update(app/service.py)
Added 1 line, removed 1 line
        return repository.list_bookings(self.db_path, date_raw, room_id)

    def create_booking(self, payload: object) -> dict:
        """R3 to R7, reported in that order (R9)."""
        """R3 to R7 and R11, reported in that order (R9)."""
        booking = self._check_request(payload)
        if not repository.room_exists(self.db_path, booking.room_id):
            raise RuleViolation(ROOM_NOT_FOUND, "That room does not exist.")

  Ran 1 shell command

Four Version 1 tests fail. Let me confirm each is the R11 conflict and not a bug.

  Ran 1 shell command

All four failures are the expected Version 1 vs R11 conflict. A quick extra check of the points the tests don't cover directly:

  Ran 1 shell command

I've implemented R11, and all 15 new R11 tests pass. Four of the original Version 1 tests now fail, and they fail because of R11 itself: each one books three times for the same person on the same date. The layer check passes. Nothing is committed and no test was edited.

Implementation (3 files):
- app/service.py:
  - Adds the daily_limit code and a limit of 2 bookings per person per date.
  - Adds a name-matching helper, _person_key(name) = name.strip().casefold().
  - create_booking now asks the repository to check overlap first, then the daily limit, then insert. overlap beats daily_limit, which gives the order R3, R4, R5, R6, R7, R11.
  - Names are still stored and returned as typed after trimming (D3), and the lone-surrogate check from 1ed204e is unchanged.
- app/repository.py: insert_booking_if_free is replaced by insert_booking_if_allowed. Inside one BEGIN IMMEDIATE transaction it:
  a. checks for an overlap in the same room and date;
  b. counts that date's bookings, across all rooms, whose name matches according to the service's matching function;
  c. inserts only if both checks pass.

  Any rejection rolls back, so the bookings and the id counter stay unchanged. Cancelling a booking deletes its row, so it no longer counts.
- app/routes.py: one line maps daily_limit to 409.

Design choices:
- Where the rule lives: who counts as the same person, and the limit of 2, are decided in the service. The repository only runs the SQL and applies the matching function inside the transaction, so SQL stays only in repository.py.
- No schema change: names are compared in Python rather than through a stored lower-case column, so existing database files work without a migration.
- One decision for you to check: I used casefold(), Python's standard case-insensitive comparison, for "ignoring upper and lower case". It differs from lower() only for rare characters such as ß, which casefold treats as equal to ss. If you'd rather use lower(), it's a one-word change.

Results:
- python tools/check_layers.py: Layer check passed: L1 to L5 hold. (exit 0)
- pytest tests/acceptance/test_r11_daily_limit.py -q: 15 passed, including the 4-thread concurrency test.
- pytest tests/acceptance -q: 4 failed, 261 passed
- pytest -q: 4 failed, 261 passed
- git diff --stat: app/repository.py | 38 +++--, app/routes.py | 1 +, app/service.py | 25 ++++-; 3 files changed, 52 insertions(+), 12 deletions(-)
- git diff --check: no output (exit 0)

An extra disposable-database check also passed:
- trimmed names keep their capitals and inner spaces;
- a non-ASCII name typed in different case (ÉmIly   Rose, ÉMILY   rose) counts as the same person;
- a booking that breaks both rules returns overlap;
- a lone surrogate still returns 422 invalid_request.

The four failing tests. Each books with the default name booked_by="Ana" on 2031-03-14, three or more times. Under R11 the third booking returns 409 daily_limit:

┌──────────────────────────────────────────────────────────────────────────────┬────────────────────────┬─────────────────────────────────────────────┐
│                                     Test                                     │ Bookings for "Ana" on  │               Where it fails                │
│                                                                              │       that date        │                                             │
├──────────────────────────────────────────────────────────────────────────────┼────────────────────────┼─────────────────────────────────────────────┤
│ test_r02_list_bookings.py::test_r2_ordered_by_room_id_then_start             │ 5                      │ 3rd setup booking (daily_limit)             │
├──────────────────────────────────────────────────────────────────────────────┼────────────────────────┼─────────────────────────────────────────────┤
│ test_r02_list_bookings.py::test_r2_room_filter_returns_only_that_room        │ 4                      │ 3rd setup booking (daily_limit)             │
├──────────────────────────────────────────────────────────────────────────────┼────────────────────────┼─────────────────────────────────────────────┤
│ test_r07_overlap.py::test_r7_gap_filled_between_two_bookings_is_allowed      │ 3                      │ assert 409 == 201 on the gap-filling        │
│                                                                              │                        │ booking                                     │
├──────────────────────────────────────────────────────────────────────────────┼────────────────────────┼─────────────────────────────────────────────┤
│ test_r07_overlap.py::test_r7_overlap_with_one_of_several_bookings_is_overlap │ 3, then a 4th          │ 3rd setup booking (daily_limit), before its │
│                                                                              │                        │  overlap check runs                         │
└──────────────────────────────────────────────────────────────────────────────┴────────────────────────┴─────────────────────────────────────────────┘

Only the R7 gap-filling test was on your list of expected conflicts; the other three are the same conflict. I haven't edited these tests or weakened R11. Fixing them needs a test change under your control, for example giving them different names.

Stale documents: two places still describe the daily limit as not built.
- docs/spec.md §7 still lists it under "Proposed, not built" (Q1), which contradicts the new R11 and the §6 row.
- docs/plan.md lists it under "Not in this change".

I left both untouched, as you asked.

git status shows only the three modified app/ files and your untracked prompts/08-r11-implementation.txt. I've stopped here for your review.

```

### Post-implementation verification

```text
 git status --short

git diff --stat

git diff HEAD -- tests/ frontend/ docs/ AGENTS.md .claude/

git diff HEAD -- app/models.py app/main.py

git diff a5-tests-locked -- \
    tests/acceptance/ \
    ':!tests/acceptance/test_r11_daily_limit.py'

git diff 4671556 -- \
    tests/acceptance/test_r11_daily_limit.py

python3 tools/check_layers.py

python3 -m pytest tests/acceptance/test_r11_daily_limit.py -q

python3 -m pytest tests/acceptance -q

python3 -m pytest -q

git diff --check
 M app/repository.py
 M app/routes.py
 M app/service.py
?? prompts/08-r11-implementation.txt
 app/repository.py | 38 ++++++++++++++++++++++++++++++--------
 app/routes.py     |  1 +
 app/service.py    | 25 +++++++++++++++++++++----
 3 files changed, 52 insertions(+), 12 deletions(-)
Layer check passed: L1 to L5 hold.
...............                                                                                                                                      [100%]
15 passed in 3.02s
......FF............................................................................................................................................ [ 55%]
..........................................F..F.......................................................................                                [100%]
========================================================================= FAILURES =========================================================================
__________________________________________________________ test_r2_ordered_by_room_id_then_start ___________________________________________________________

client = <starlette.testclient.TestClient object at 0x77a4b6e3bb90>

    def test_r2_ordered_by_room_id_then_start(client):
        b1 = book(client, room_id=3, start="14:00", end="15:00")
        b2 = book(client, room_id=1, start="16:00", end="17:00")
>       b3 = book(client, room_id=3, start="09:00", end="10:00")
             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests/acceptance/test_r02_list_bookings.py:32:
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

client = <starlette.testclient.TestClient object at 0x77a4b6e3bb90>, overrides = {'room_id': 3, 'start': '09:00', 'end': '10:00'}

    def book(client, **overrides):
        """Create a booking that must succeed; return the booking object."""
        r = client.post("/api/bookings", json=body(**overrides))
>       assert r.status_code == 201, r.text
               ^^^^^^^^^^^^^^^^^^^^
E       AssertionError: {"error":"daily_limit","message":"That person already has 2 bookings on that date."}

tests/acceptance/_rb_helpers.py:54: AssertionError
________________________________________________________ test_r2_room_filter_returns_only_that_room ________________________________________________________

client = <starlette.testclient.TestClient object at 0x77a4b6e3aa20>

    def test_r2_room_filter_returns_only_that_room(client):
        a = book(client, room_id=2, start="10:00", end="11:00")
        b = book(client, room_id=2, start="08:00", end="09:00")
>       book(client, room_id=1)

tests/acceptance/test_r02_list_bookings.py:43:
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

client = <starlette.testclient.TestClient object at 0x77a4b6e3aa20>, overrides = {'room_id': 1}

    def book(client, **overrides):
        """Create a booking that must succeed; return the booking object."""
        r = client.post("/api/bookings", json=body(**overrides))
>       assert r.status_code == 201, r.text
               ^^^^^^^^^^^^^^^^^^^^
E       AssertionError: {"error":"daily_limit","message":"That person already has 2 bookings on that date."}

tests/acceptance/_rb_helpers.py:54: AssertionError
____________________________________________________ test_r7_gap_filled_between_two_bookings_is_allowed ____________________________________________________

client = <starlette.testclient.TestClient object at 0x77a4b6e957f0>

    def test_r7_gap_filled_between_two_bookings_is_allowed(client):
        book(client, room_id=1, start="09:00", end="10:00")
        book(client, room_id=1, start="11:00", end="12:00")
        r = client.post("/api/bookings", json=body(room_id=1, start="10:00", end="11:00"))
>       assert r.status_code == 201
E       assert 409 == 201
E        +  where 409 = <Response [409 Conflict]>.status_code

tests/acceptance/test_r07_overlap.py:62: AssertionError
_________________________________________________ test_r7_overlap_with_one_of_several_bookings_is_overlap __________________________________________________

client = <starlette.testclient.TestClient object at 0x77a4b6e99a30>

    def test_r7_overlap_with_one_of_several_bookings_is_overlap(client):
        book(client, room_id=3, start="08:00", end="09:00")
        book(client, room_id=3, start="12:00", end="13:00")
>       book(client, room_id=4, start="10:00", end="11:00")

tests/acceptance/test_r07_overlap.py:81:
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

client = <starlette.testclient.TestClient object at 0x77a4b6e99a30>, overrides = {'room_id': 4, 'start': '10:00', 'end': '11:00'}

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
4 failed, 261 passed in 30.26s
......FF............................................................................................................................................ [ 55%]
..........................................F..F............................................      ...........................                                [100%]
========================================================================= FAILURES =========================================================================
__________________________________________________________ test_r2_ordered_by_room_id_then_start ___________________________________________________________

client = <starlette.testclient.TestClient object at 0x74cb6da38cb0>

    def test_r2_ordered_by_room_id_then_start(client):
        b1 = book(client, room_id=3, start="14:00", end="15:00")
        b2 = book(client, room_id=1, start="16:00", end="17:00")
>       b3 = book(client, room_id=3, start="09:00", end="10:00")
             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests/acceptance/test_r02_list_bookings.py:32:
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

client = <starlette.testclient.TestClient object at 0x74cb6da38cb0>, overrides = {'room_id': 3, 'start': '09:00', 'end': '10:00'}

    def book(client, **overrides):
        """Create a booking that must succeed; return the booking object."""
        r = client.post("/api/bookings", json=body(**overrides))
>       assert r.status_code == 201, r.text
               ^^^^^^^^^^^^^^^^^^^^
E       AssertionError: {"error":"daily_limit","message":"That person already has 2 bookings on that date."}

tests/acceptance/_rb_helpers.py:54: AssertionError
________________________________________________________ test_r2_room_filter_returns_only_that_room ________________________________________________________

client = <starlette.testclient.TestClient object at 0x74cb6da31ca0>

    def test_r2_room_filter_returns_only_that_room(client):
        a = book(client, room_id=2, start="10:00", end="11:00")
        b = book(client, room_id=2, start="08:00", end="09:00")
>       book(client, room_id=1)

tests/acceptance/test_r02_list_bookings.py:43:
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

client = <starlette.testclient.TestClient object at 0x74cb6da31ca0>, overrides = {'room_id': 1}

    def book(client, **overrides):
        """Create a booking that must succeed; return the booking object."""
        r = client.post("/api/bookings", json=body(**overrides))
>       assert r.status_code == 201, r.text
               ^^^^^^^^^^^^^^^^^^^^
E       AssertionError: {"error":"daily_limit","message":"That person already has 2 bookings on that date."}

tests/acceptance/_rb_helpers.py:54: AssertionError
____________________________________________________ test_r7_gap_filled_between_two_bookings_is_allowed ____________________________________________________

client = <starlette.testclient.TestClient object at 0x74cb6c910890>

    def test_r7_gap_filled_between_two_bookings_is_allowed(client):
        book(client, room_id=1, start="09:00", end="10:00")
        book(client, room_id=1, start="11:00", end="12:00")
        r = client.post("/api/bookings", json=body(room_id=1, start="10:00", end="11:00"))
>       assert r.status_code == 201
E       assert 409 == 201
E        +  where 409 = <Response [409 Conflict]>.status_code

tests/acceptance/test_r07_overlap.py:62: AssertionError
_________________________________________________ test_r7_overlap_with_one_of_several_bookings_is_overlap __________________________________________________

client = <starlette.testclient.TestClient object at 0x74cb6c853230>

    def test_r7_overlap_with_one_of_several_bookings_is_overlap(client):
        book(client, room_id=3, start="08:00", end="09:00")
        book(client, room_id=3, start="12:00", end="13:00")
>       book(client, room_id=4, start="10:00", end="11:00")

tests/acceptance/test_r07_overlap.py:81:
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

client = <starlette.testclient.TestClient object at 0x74cb6c853230>, overrides = {'room_id': 4, 'start': '10:00', 'end': '11:00'}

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
4 failed, 261 passed in 29.93s
(.venv) garsande@Garg:~/Assignment-5$
```
