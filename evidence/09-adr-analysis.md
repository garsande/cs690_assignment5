# Part 9 — Architecture decision analysis

## Objective

Evaluate whether the existing SQLite implementation prevents concurrent booking requests from violating R7 and R11, compare architectural alternatives, and determine whether an implementation change is necessary.

## Tool

Claude Code, 2.1.332, Opus 5.5

Date: 2026-11-28

Agent: Main agent

## Prompt

`prompts/09-adr-analysis.txt`

## Agent response

 Ran 2 shell commands

Both concurrency tests passed across all 20 runs. I'm now writing a small standalone scratch demo to compare three transaction styles and show what BEGIN IMMEDIATE protects against. · summary

  Ran 1 shell command

Short answer: no. Two requests that arrive at the same moment cannot both pass the check. BEGIN IMMEDIATE already prevents the R7 race and the R11 race, both concurrency tests pass, and I don't think a code change is needed for correctness. There is one real limitation: under extreme lock contention a request can end in a plain 500 instead of an R9 error. Fixing that would need a spec decision, so the choice is yours. I made no edits and nothing is committed.

How the current code works

- Outside the transaction (service.py:161-165): checks R3 to R5, then R6 (room_exists, its own connection). Running R6 outside is safe because rooms never change.
- Inside one transaction (insert_booking_if_allowed, repository.py:112-158): one fresh connection (timeout=30, autocommit), then:
  a. BEGIN IMMEDIATE
  b. R7: overlap check on the same room and date. A clash rolls back with CLASH.
  c. R11: read every booked_by on that date, across all rooms, and count those where the service's _person_key(name) == person, i.e. strip().casefold(). If the count is 2 or more, roll back with PERSON_AT_LIMIT.
  d. INSERT, then COMMIT.
- Back in the service: CLASH becomes overlap and PERSON_AT_LIMIT becomes daily_limit.

Does BEGIN IMMEDIATE prevent the R7 race? Yes

The database is in SQLite's default rollback-journal mode, and BEGIN IMMEDIATE takes the write lock before the first read.
- Only one connection can hold that lock. A second request's BEGIN IMMEDIATE waits, for up to 30 seconds.
- When the first request commits, the second gets the lock and only then runs its overlap check, so it sees the new row and returns 409.
- The check and the insert are never interleaved with another writer.

Taking the lock before the read is what matters. I ran a standalone demo in the scratchpad: 8 threads, one identical booking each, with a 50 ms pause between check and insert. It doesn't use the app code.

┌─────────────────────────────┬─────────────┬───────────────────────────────────────────────────────────────────┐
│      Transaction style      │ Rows stored │                             Outcomes                              │
├─────────────────────────────┼─────────────┼───────────────────────────────────────────────────────────────────┤
│ autocommit (no transaction) │ 8           │ 8 × 201: double booking                                           │
├─────────────────────────────┼─────────────┼───────────────────────────────────────────────────────────────────┤
│ deferred BEGIN              │ 1           │ 1 × 201, 7 × "database is locked", which in the app would be 500s │
├─────────────────────────────┼─────────────┼───────────────────────────────────────────────────────────────────┤
│ BEGIN IMMEDIATE (current)   │ 1           │ 1 × 201, 7 × 409                                                  │
└─────────────────────────────┴─────────────┴───────────────────────────────────────────────────────────────────┘

How the same transaction protects R11

The count of a person's bookings and the insert happen under the same write lock.
- Two requests for "Ana" on a date where she has one booking can't both count 1 and then both insert.
- The second one waits for the lock, then counts 2 and gets daily_limit.
- The order is fixed inside the transaction, overlap check first, so a request that breaks both rules always gets overlap. That's what R9 and your earlier instruction ask for.
- A cancel is an autocommit DELETE, which takes the same write lock. So a cancel followed by a new booking happens strictly one after the other, and the freed place is counted correctly.

Alternatives

#: 1
Approach: Current: BEGIN IMMEDIATE, then check, then insert
Advantage: Simple and in one place. Handles R7 and R11, including the Python-only casefold() matching. File locks also work across separate processes.
Cost: Every write to the database waits in one queue. Under heavy contention, a 30-second wait ends in database is locked, which becomes a 500.
────────────────────────────────────────
#: 2
Approach: Deferred BEGIN plus retry on busy
Advantage: Holds a lock only for reading until it's about to write.
Cost: Two requests can both read, then fail when they try to write (demo: 7 of 8 failed). It needs a retry loop with backoff, which is more code and can
  starve some requests.
────────────────────────────────────────
#: 3
Approach: Database triggers (a BEFORE INSERT trigger rejects an overlap or a third booking)
Advantage: The rules hold for every writer, even code or manual SQL that bypasses the service.
Cost: Booking rules move into SQL, against AGENTS.md's "rules in service.py". SQLite's lower() handles only ASCII, so casefold() would need a stored
  name-key column and a migration. Turning trigger errors into the correct R9 codes is fragile.
────────────────────────────────────────
#: 4
Approach: Uniqueness constraints (one row per room, date and 30-minute slot, plus one row per person, date and place 1 or 2, each UNIQUE)
Advantage: Breaking a rule becomes impossible at the constraint level, so correctness doesn't depend on lock timing.
Cost: Needs new tables and a migration. One booking writes several rows, cancel must remove them too, and the extra tables are harder to keep in sync
  with the bookings.
────────────────────────────────────────
#: 5
Approach: One INSERT … SELECT … WHERE NOT EXISTS(overlap) AND (count) < 2 statement
Advantage: A single statement is atomic in SQLite, with no explicit transaction.
Cost: When nothing is inserted, you can't tell whether it was overlap or daily_limit without a second, racy read. It has the same ASCII-only lower()
  problem as #3.
────────────────────────────────────────
#: 6
Approach: A Python lock (threading.Lock) around check and insert
Advantage: No "database is locked" errors between threads, and requests queue cheaply in memory.
Cost: It only protects one process. Two uvicorn workers, or two apps on the same file (which the R10 restart tests create), are not protected. It's
  redundant with the database lock.
────────────────────────────────────────
#: 7
Approach: WAL journal mode added to #1
Advantage: Reads such as GET /api/bookings no longer wait behind a commit.
Cost: It changes the database file permanently and adds -wal/-shm files. It doesn't work on network file systems. Writes are still queued one at a time,
  so it's a performance tweak, not an alternative fix for the race.

Remaining limitations

1. Lock timeout gives a 500. If a connection waits more than 30 seconds for the write lock, sqlite3.OperationalError: database is locked reaches the client as a plain-text 500, which breaks R9's error format. No §6 code fits this case, so handling it needs a spec decision. It's unlikely at library traffic, and no test covers it.
2. The rules are only enforced by this code path. There is no database constraint behind them, so a future endpoint, script or manual SQL that writes bookings directly can break R7 or R11.
3. One write queue for the whole database. All bookings and cancels, even in different rooms, take turns. That's fine at this scale but it limits throughput.
4. The R11 check reads every booking on that date while holding the lock. That's small for four rooms in 30-minute steps.
5. Network file systems. SQLite's locking isn't reliable on NFS or SMB. The repo is on WSL's own Linux disk, so it's fine here, but a deployment note may be worth adding.
6. Only threads in one process are tested. The acceptance tests use threads inside a single TestClient. File locks are supposed to cover multiple processes, but no test checks that.

Acceptance tests that exercise concurrency

- tests/acceptance/test_r07_overlap.py::test_r7_concurrent_identical_requests_create_one_booking: 8 threads send the same booking, and exactly one 201 and seven 409 overlap are expected.
- tests/acceptance/test_r11_daily_limit.py::test_r11_concurrent_requests_cannot_exceed_limit: 4 threads send the same name for rooms 1 to 4, and exactly two 201 and two 409 daily_limit are expected.

I ran both tests 20 times in a row (SQLite 3.45.1): 2 passed every time, 0.36 to 1.00 seconds per run.

Recommendation

- No code change is needed. Option 1, the current approach, already makes R7 and R11 atomic, follows the layer rules, and passes both concurrency tests repeatedly.
- If you want more robustness, two separate follow-ups to decide on:
  - a spec decision on how a lock timeout should be reported, which is limitation 1;
  - optionally WAL mode, if read latency ever matters.
- Options 3 and 4 only make sense if other writers to the database are expected.

I haven't written the ADR; that decision is yours. Nothing else in the repo changed except the untracked prompts/09-adr-analysis.txt, which I didn't create. I've stopped here for your review.

Churned for 1m 53s · done 8:18 PM

────────────────────────────────────────────────────────────────────── 1 new message ───────────────────────────────────────────────────────────────────────

recap: You're building the RoomBook backend to match the spec. I finished the read-only concurrency analysis, which found BEGIN IMMEDIATE already protects R7 and R11. Next, you choose the approach for the ADR so I can write it.



## Review

I reviewed the agent's explanation of the transaction boundaries, overlap detection, daily booking limit, validation precedence, architectural alternatives, and remaining concurrency limitations.

I accepted the recommendation to retain BEGIN IMMEDIATE because the existing transaction already implements D6 and protects both R7 and R11.

The agent reported that both concurrency acceptance tests passed in all 20 repeated runs, resulting in 40 successful test executions. The standalone SQLite experiment provided additional evidence supporting the current transaction strategy.

I also reviewed the limitations identified by the agent, including SQLite write serialization, the 30-second lock timeout, direct database writes that bypass the repository, and the absence of cross-process concurrency tests.

I chose not to introduce a new database-lock error code because the current specification does not define one. I also rejected unnecessary schema changes, database triggers, and application-level locking.

## Decision

Retain the existing SQLite BEGIN IMMEDIATE implementation.

No backend code changes are required.

The architectural decision is recorded in:

`docs/adr/0001-atomic-booking-transactions.md`

## Remaining risks

- SQLite serializes all database writes.
- Extreme lock contention may produce an unhandled database locking error.
- Cross-process concurrency has not been directly tested.
- The four previously documented locked acceptance test conflicts following R11 remain unchanged.

## Verification

(.venv) garsande@Garg:~/Assignment-5$ git status --short
?? docs/adr/0001-atomic-booking-transactions.md
?? evidence/09-adr-analysis.md
?? prompts/09-adr-analysis.txt
(.venv) garsande@Garg:~/Assignment-5$ python3 tools/check_layers.py
Layer check passed: L1 to L5 hold.
(.venv) garsande@Garg:~/Assignment-5$
(.venv) garsande@Garg:~/Assignment-5$ python3 -m pytest \
  tests/acceptance/test_r07_overlap.py::test_r7_concurrent_identical_requests_create_one_booking \
  tests/acceptance/test_r11_daily_limit.py::test_r11_concurrent_requests_cannot_exceed_limit \
  -q
..                                                                                                                                                   [100%]
2 passed in 0.58s
(.venv) garsande@Garg:~/Assignment-5$ git diff a5-tests-locked -- tests/acceptance/ \
  ':!tests/acceptance/test_r11_daily_limit.py'
(.venv) garsande@Garg:~/Assignment-5$ git diff HEAD -- app/ tests/ frontend/ docs/spec.md
(.venv) garsande@Garg:~/Assignment-5$ git diff --check	
