## RoomBook backend review: one minor finding, no blocking findings

I read every file in `app/` and checked it against `docs/spec.md` (sections 1 to 7, D1 to D8), `AGENTS.md`, layer rules L1 to L5 in `tools/check_layers.py`, and IC1 to IC4 in `docs/plan.md`. This was a read-only review: I did not edit anything, and I did not run pytest or the layer checker.

**Rule IDs:** the spec defines only R1 to R10. There is no R11, so I checked nothing against it.

| File | Line | Rule ID | Severity | Problem |
|------|------|---------|----------|---------|
| /home/garsande/Assignment-5/app/repository.py | 126-130 (reached from /home/garsande/Assignment-5/app/service.py:194-214 and /home/garsande/Assignment-5/app/routes.py:56-63, 86-89) | R9 | minor | A `booked_by` containing a lone surrogate escape, such as `{"room_id":1,"date":"2031-03-14","start":"09:00","end":"10:00","booked_by":"\ud800"}`, gets a non-R9 error. `json.loads` accepts it, `str.strip()` and `len()` pass it (length 1), and R5 and R6 pass. The insert then binds the string, and Python's `sqlite3` raises `UnicodeEncodeError` because it cannot encode the surrogate as UTF-8. The transaction rolls back, so no booking is created and R9's "changes nothing" still holds. But the exception is re-raised, nothing in `routes.py` catches it, and the client gets a plain `500 Internal Server Error`. That breaks R9's requirement that every error from a section 4 endpoint has exactly `{"error","message"}` with a section 6 code. This conclusion comes from reading the code; I did not run it. No acceptance test covers it (a search of `tests/` for `ud800`/`surrogate` found nothing). The spec does not say whether such a body should be accepted or get `422 invalid_request`, so this edge case may need a spec decision. |

## Areas checked with no violations

- **Layers L1 to L5**
  - `sqlite3` and all SQL are only in `repository.py`.
  - `fastapi` is imported only in `routes.py` and `main.py`.
  - `routes.py` imports only `service`, not `repository`.
  - All five modules exist, and `create_app` is defined.
  - There is no ORM or other database library.
  - `main.py` importing `repository` for `init_db` is allowed, because L3 restricts only `routes.py`.
- **Separation of layers**
  - `routes.py` only decodes JSON, calls the service and maps error codes to statuses.
  - All section 5 decisions, including the R3, R4, R5, R6, R7 order, are in `service.py`.
  - `models.py` holds only the `NewBooking` dataclass.
  - One observation, not a defect: `routes.py:29-31,48-53` contains the 2**63 out-of-range sentinel. This is the IC2 JSON decoding step the plan approved, and it makes no booking decision.
- **Errors (R9)**
  - Every `RuleViolation` goes through `error()`, which returns exactly `error` and `message` with the section 6 status.
  - No pydantic models, path types or query types are declared, so FastAPI's own 422 bodies never appear.
  - Bad JSON, bad UTF-8, NaN/Infinity and nesting that is too deep all return `422 invalid_request`.
- **Validation order**
  - D4 holds: the date is checked before `room_id` (`service.py:132-140`).
  - For POST, the order is R3 (D1 strict `type(...) is int`, string types, date, `HH:MM` format) → R4 (`strip`/`len`, as D3 requires) → R5 → R6 → R7.
  - IC1 and IC2 textual integer parsing gives 422 for non-integers and the correct 404 for out-of-range values (D2). The repository checks the range before any SQL runs.
- **Database connections**
  - Every repository function opens its own connection (`timeout=30`, autocommit) and closes it in `finally`. No connection is shared across threads.
- **Persistence**
  - Tables are created if missing, and the rooms are seeded only when none exist (section 3).
  - `AUTOINCREMENT` means booking ids are never reused (D5).
  - The overlap check and insert happen inside one `BEGIN IMMEDIATE` transaction (D6), using the half-open overlap condition `start < end AND end > start` (R7).
  - R1 orders by `id`, and R2 orders by `room_id, start`.
  - Response objects have exactly 3 room fields or 6 booking fields.
  - Cancel returns 204 with an empty body, and 404/422 as R8 requires.
- **Application (R10, D7, D8, IC4)**
  - `create_app(db_path: str = "roombook.db")` keeps all data in the one file at `db_path`.
  - The frontend directory is resolved from `__file__`, not the working directory.
  - Only `/`, `/app.js` and `/styles.css` are added beyond the section 4 API.
  - docs, redoc and openapi are turned off, and unknown routes get FastAPI's default response, as D8 allows.
  - No check uses today's date, capacity or ownership, as P1 to P3 require.

Files reviewed (all in /home/garsande/Assignment-5/app/): `__init__.py` (empty), `main.py`, `routes.py`, `service.py`, `repository.py`, `models.py`.
