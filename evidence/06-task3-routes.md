# Task 3 — Routes and application implementation and review

Date: 2026-11-28. 
Tools: Claude Code (main agent, version 2.1.332) Opus 5.5; ChatGPT GPT-6.2 


## Original implementation transcript

The Task 3 portion of the supplied transcript is reproduced below; the preceding Task 2 transcript is excluded.

```text
❯ Do Task 3 of docs/plan.md and nothing else. Follow
  AGENTS.md. When you finish, run python tools/check_layers.py
  and python -m pytest tests/acceptance, and report the
  results. Do not edit any test.

  Ran 2 shell commands

● Write(app/routes.py)
Wrote 99 lines to app/routes.py
"""HTTP translation for the section 4 API. No booking decisions are made here.

Each handler passes the raw request data to the service and turns the result, or a
RuleViolation, into an HTTP response.
"""

from __future__ import annotations

import json
… +90 lines

● Write(app/main.py)
Wrote 38 lines to app/main.py
"""The RoomBook application factory (spec section 3)."""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse

from . import repository
… +28 lines

  Ran 1 shell command

250 passed and layer check clean. Now the spot checks.

  Ran 1 shell command

Spot checks pass. For the browser walkthrough, this session has no browser tool, so per the plan I'll do step 1 (start uvicorn on a disposable DB) and hand steps 2–6 to you.

  Ran 3 shell commands

Task 3's code is done and all 250 acceptance tests pass. The one step left is the browser walkthrough: this session has no browser tool, so as the plan requires, I need you to do steps 2–6.

What I built:
- app/routes.py only translates HTTP to and from the service and never imports repository.
  - Status codes come from an ERROR_STATUS table, and every error body has exactly error and message.
  - POST reads the raw body, decodes it strictly (IC2/IC3) and calls the service in a threadpool.
  - DELETE takes the id as a string and returns 204 with an empty body.
- app/main.py has create_app(db_path: str = "roombook.db"). It sets up the database, turns off /docs, /redoc and /openapi.json (IC4), and serves /, /app.js and /styles.css from a frontend/ path found relative to the code, not the working directory (D7).

Two small choices go beyond the plan's wording, and you may want to check them:
1. I decode the POST body as UTF-8 before parsing. Plain json.loads(bytes) would also accept UTF-16 and UTF-32 bodies; this way invalid UTF-8 gives 422, as IC3 says.
2. JSON nested deeply enough to hit Python's RecursionError gives 422 invalid_request instead of a 500 error, which would break R9's error format. No new code, rule or endpoint is involved.

python tools/check_layers.py (run as .venv/bin/python) exited 0:
Layer check passed: L1 to L5 hold.

python -m pytest tests/acceptance: 250 passed in 68.35s (0:01:08), with no failures or errors. All ten files ran with the counts the plan expects (R1 to R10: 3, 38, 86, 16, 26, 10, 17, 16, 26, 12). I also ran python -m pytest: 250 passed in 28.91s.

Spot checks (TestClient against a temporary database, then deleted): ALL SPOT CHECKS PASSED.
- /docs, /redoc and /openapi.json return 404.
- A valid booking with an extra field set to NaN, Infinity or -Infinity returns 422 invalid_request, and the bookings are unchanged.
- Invalid UTF-8 and very deeply nested JSON also return 422 invalid_request.
- GET /api/bookings?date=2031-03-14&room_id= followed by 5000 zeros and 1 returns 200 with room 1's booking.
- POST with a 5000-digit room_id returns 404 room_not_found, and DELETE with a 5000-digit id returns 404 booking_not_found.
- DELETE returns 204 with an empty body.

Browser walkthrough:
- Step 1 is done. uvicorn is running in the background on port 8000, started from a new empty folder with --app-dir pointing at the repo. Before starting it I confirmed no database file was there and the port was free. The new database is at /tmp/claude-1000/-home-garsande-Assignment-5/6676b898-1558-4954-b1e1-b9ff1fbb95cd/scratchpad/verify-run/roombook.db, not in the repo, and GET / and GET /api/rooms both respond correctly.
- Steps 2–6, for you to do:
  a. Open http://localhost:8000/.
  b. Create booking A, then booking B in a different time slot, and confirm both appear.
  c. Try a booking that overlaps A in the same room and time. The page should show the overlap error, and A should be unchanged.
  d. Cancel B. B should disappear and A should stay.
  e. With A still visible, save a screenshot as evidence/page.png.

Tell me when you're done and I'll stop uvicorn (step 7). I'll only delete the verification database once you say so.

Unchanged files: git status shows only app/main.py and app/routes.py as new, plus your prompts/06-task3-routes.txt. Nothing changed in frontend/, tests/, docs/spec.md or AGENTS.md. Nothing has been committed. I've stopped here for your review.
```

## Independent review

Reviewed uploaded app/routes.py (99 lines) and app/main.py (38 lines) against docs/plan.md Task 3. Routes delegate to service, do not import repository or execute SQL, map six specified errors to correct statuses, return exactly error/message, decode raw JSON with parse_constant and parse_int, run POST service in threadpool, and return empty 204 for DELETE. Factory initializes repository and service using supplied database path, disables documentation endpoints and serves three frontend files relative to source. No blocking findings. Recommend accepting explicit UTF-8 decoding and RecursionError translation, both disclosed by Claude. These are implementation choices, not new business rules.

## Automated verification

| Check | Claude reported | Local output |
|---|---|---|
| Layer checker | L1–L5 hold | L1–L5 hold |
| Acceptance suite | 250 passed in 68.35s | 250 passed in 29.69s |
| Full pytest | 250 passed in 28.91s | 250 passed in 29.22s |

Claude reported all additional HTTP spot checks passed, including disabled documentation endpoints, invalid JSON constants, invalid UTF-8, excessive nesting, long identifiers and empty cancellation response. These were not independently repeated by ChatGPT.

Local Git output: new app/main.py, app/routes.py, three screenshots and prompts/06-task3-routes.txt; modified LEDGER.md. Diffs for repository, models, service, locked acceptance tests against a5-tests-locked, frontend, specification, plan and AGENTS.md were empty. git diff --check produced no warning; staged check still needed for untracked files. Existing ledger modification not yet inspected. Final screenshot listing: 186K, Nov 28 11:17.

## Browser evidence — independent visual review

All screenshots show localhost:8000, date 2031-03-14, four rooms with capacities 2, 2, 6, 8.

- [page-bookings.png](page-bookings.png): 11:13 AM, Alice 09:00–10:00 and Bob 11:00–12:00 in Quiet Room A; confirmation “Booked 11:00 to 12:00 for Bob.” Supports R1, R2, R3, R10.
- [page-overlap.png](page-overlap.png): 11:15 AM, Charlie attempts 09:30–10:30 in same room; visible overlap error; both original bookings remain, Charlie absent. Supports R7 and user-visible error handling.
- [page.png](page.png): 11:16 AM, Bob absent, Alice remains, “Booking cancelled.” Supports R2, R8, R10 and satisfies mandatory screenshot requirement.

Screenshots establish visible behavior, not raw HTTP status or database contents. Automated tests support those guarantees. Server shutdown and disposable database cleanup have not been confirmed.

## Review conclusion and residual risks

No further code changes recommended before formal Part 7 review. Escaped unpaired Unicode surrogates in booking names may cause persistence encoding errors; this was identified by inspection, not reproduced, and remains an open risk. Daily booking limit remains excluded until Part 8. 
