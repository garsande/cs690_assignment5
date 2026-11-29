# ADR 0001: Atomic booking transactions using SQLite BEGIN IMMEDIATE

Status: Accepted

Date: 2026-11-28

## Context

RoomBook must prevent overlapping bookings for the same room and date under R7 and enforce a maximum of two bookings per person per date under R11.

Concurrent requests may otherwise read the same database state, independently determine that a booking is allowed, and insert conflicting bookings. This creates a race condition between validation and insertion.

Decision D6 already requires the overlap check and insertion to occur within an atomic database transaction. Following the introduction of R11, the daily booking limit must also be enforced within that transaction.

The current implementation uses SQLite BEGIN IMMEDIATE in `app/repository.py` to serialize write transactions before performing the overlap check, daily limit check, and booking insertion.

## Options considered

1. **SQLite BEGIN IMMEDIATE transaction (current implementation).**

   Acquire the SQLite write lock before checking existing bookings. Perform the R7 overlap check, R11 daily limit check, and insertion within one transaction.

   Advantage: Prevents concurrent writers from independently validating against the same outdated database state and preserves the required error precedence.

   Cost: SQLite serializes database writes, which may increase waiting time under heavy contention.

2. **Deferred transaction with retry handling.**

   Begin a deferred transaction, perform validation, and acquire the write lock when inserting. Retry the transaction if SQLite reports a locking conflict.

   Advantage: Avoids acquiring the write lock until a write is required.

   Cost: Requires additional retry and backoff logic and may produce lock-upgrade failures under concurrent requests.

3. **Database triggers.**

   Define database triggers that reject overlapping bookings and bookings exceeding the daily limit.

   Advantage: Enforces booking constraints even when another writer bypasses the application service.

   Cost: Moves business rules into SQL, complicates Unicode name comparison and API error mapping, and conflicts with the existing separation of responsibilities.

4. **Database uniqueness constraints with materialized booking slots.**

   Represent bookings as individual 30-minute slots and introduce uniqueness constraints for room occupancy and daily booking allowances.

   Advantage: Enforces important booking constraints at the database level.

   Cost: Requires schema changes, additional tables, migration work, and more complicated booking and cancellation operations.

5. **Application-level Python lock.**

   Use a threading lock to serialize booking validation and insertion within the application.

   Advantage: Simple to implement for a single application process.

   Cost: Does not protect independent application processes accessing the same database and duplicates existing SQLite locking functionality.

## Decision

I chose to retain the existing SQLite BEGIN IMMEDIATE transaction approach.

The current implementation already performs the overlap check, daily limit check, and insertion within one atomic transaction. The write lock is acquired before reading the existing bookings, preventing another writer from changing the relevant database state between validation and insertion.

The overlap check remains before the daily limit check, preserving the error precedence required by R9.

Both existing concurrency acceptance tests passed in all 20 repeated runs reported by Claude Code, providing 40 successful test executions. A separate SQLite experiment also demonstrated the difference between autocommit, deferred transactions, and immediate transactions.

No implementation change is necessary because the current approach satisfies the architectural objective without introducing additional complexity.

## Consequences

### Positive consequences

- Concurrent requests cannot create overlapping bookings through the existing transactional booking path.
- Concurrent requests cannot exceed the R11 daily booking limit through that path.
- The existing R9 validation precedence is preserved.
- No new dependencies, database migrations, or API changes are required.
- The existing architecture and layer boundaries remain unchanged.

### Negative consequences and accepted limitations

- SQLite permits only one writer at a time, even when requests concern different rooms.
- Heavy contention may exceed the configured 30-second connection timeout and result in an unhandled database locking error.
- The current specification does not define an appropriate API error code for database lock timeouts.
- Direct database writes that bypass the repository transaction may violate booking rules.
- The daily limit check reads existing bookings for the requested date while holding the write lock.
- Concurrent requests across separate processes have not been directly tested by the existing acceptance tests.

### Future considerations

If contention becomes significant, evaluate transaction retry handling, WAL journal mode, and a formally specified database-lock error response.

Any future change must preserve R7, R9, R11, the architecture layer rules, and the locked acceptance tests.

## Supporting evidence

- `docs/spec.md` — D6, R7, R9 and R11.
- `app/service.py` — Booking validation and error mapping.
- `app/repository.py` — Atomic booking transaction.
- `tests/acceptance/test_r07_overlap.py` — Concurrent overlap verification.
- `tests/acceptance/test_r11_daily_limit.py` — Concurrent daily limit verification.
- `evidence/09-adr-analysis.md` — Agent analysis and human review.
- Commit `328eb4e` — R11: daily limit.
