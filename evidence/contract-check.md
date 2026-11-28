## RoomBook contract check: frontend, spec and backend

Out of 30 items, 29 match and 1 does not. The one mismatch is the `daily_limit` error code: the frontend handles it, but the spec does not define it and the backend does not have it. The spec already lists this under section 7, "Proposed, not built" (Q1). So the backend is right not to build it, and I am not suggesting any change. Nothing was edited and I did not run any tests.

Files read: `/home/garsande/Assignment-5/frontend/app.js`, `/home/garsande/Assignment-5/frontend/index.html`, `/home/garsande/Assignment-5/docs/spec.md` (sections 2 to 7), `/home/garsande/Assignment-5/app/routes.py` and `/home/garsande/Assignment-5/app/main.py`. To confirm the response shapes and the validation order I also read `/home/garsande/Assignment-5/app/service.py` and `/home/garsande/Assignment-5/app/repository.py`.

### Comparison table

| # | Item | Frontend | Specification | Backend | Result |
|---|------|----------|---------------|---------|--------|
| 1 | Static `GET /` | Page loads from `/` | Section 3: returns `frontend/index.html` | `main.py` index route returns that file (D7: path resolved relative to the repo) | Match |
| 2 | Static `GET /app.js`, `GET /styles.css` | index.html loads `app.js` and `styles.css` by relative path | Section 3 | `main.py` routes for both | Match |
| 3 | List rooms: method and path | `GET /api/rooms`, no body | Section 4, R1: `GET /api/rooms` | `@router.get("/api/rooms")` | Match |
| 4 | List rooms: status | Expects a 2xx JSON array; 404 treated as "backend not built" | 200 | FastAPI default 200 | Match |
| 5 | Room fields read | `id`, `name`, `capacity` | Room has exactly `id`, `name`, `capacity` | `SELECT id, name, capacity`, ordered by id | Match |
| 6 | List bookings: method and path | `GET /api/bookings?date=...` | Section 4, R2 | `@router.get("/api/bookings")` | Match |
| 7 | `date` query parameter | Always sent; value from `<input type=date>` (`YYYY-MM-DD`, or empty) | Required, `YYYY-MM-DD`, real day, otherwise 422 `invalid_request` | `service.list_bookings` checks the date first (D4); missing or invalid gives `invalid_request` | Match |
| 8 | `room_id` query parameter | Never sent | Optional; non-integer gives 422 `invalid_request`, unknown room gives 404 `room_not_found` | Supported as specified, including D2 out-of-range handling | Match (frontend does not use it) |
| 9 | List bookings: status and shape | Expects a JSON array | 200, list of bookings ordered by `room_id`, then `start` | Returns the list, `ORDER BY room_id, start` | Match |
| 10 | Booking fields read in list | `id`, `room_id`, `start`, `end`, `booked_by` | Booking has exactly `id`, `room_id`, `date`, `start`, `end`, `booked_by` | `SELECT id, room_id, date, start, "end", booked_by` | Match |
| 11 | Create booking: method and path | `POST /api/bookings` with `Content-Type: application/json` | Section 4: `POST /api/bookings` | `@router.post("/api/bookings")`, body decoded as strict JSON | Match |
| 12 | Body field `room_id` | `Number(roomEl.value)`, a JSON integer | Integer (R3, D1) | `type(room_id) is int`, so booleans, floats and strings are rejected | Match |
| 13 | Body field `date` | `dayEl.value` string | String, `YYYY-MM-DD` | `_is_valid_date` | Match |
| 14 | Body fields `start`, `end` | `HH:MM` strings from 08:00 to 22:00 in 30-minute steps | String `HH:MM`, 00:00 to 23:59, plus R5 | `_is_valid_time`, then R5 checks | Match |
| 15 | Body field `booked_by` | Raw text from the input (HTML `maxlength=60`) | String; trimmed length 1 to 40, otherwise `invalid_name` (R4, D3) | `strip()`, `len()` from 1 to 40 | Match (backend enforces 40; the 60 limit in HTML is only a UI cap) |
| 16 | Body field set | Exactly the 5 fields | Exactly 5 fields; extra fields ignored | `_REQUIRED_FIELDS` has the 5; extras ignored | Match |
| 17 | Create booking: status | Treats any 2xx as success and parses JSON | 201, the new booking | `JSONResponse(status_code=201, content=booking)` | Match |
| 18 | Create booking: response fields read | `start`, `end`, `booked_by` | Booking object with 6 fields | Repository returns the 6-field dict with the trimmed name | Match |
| 19 | Cancel booking: method and path | `DELETE /api/bookings/{id}`, no body, integer id from the list | Section 4, R8 | `@router.delete("/api/bookings/{booking_id}")` | Match |
| 20 | Cancel booking: status | `204` handled explicitly as an empty body | 204, empty body | `Response(status_code=204)` | Match |
| 21 | Error body shape | Reads `data.error` and `data.message` as strings | R9: exactly `{"error", "message"}` | `error()` returns exactly these two keys | Match |
| 22 | Error `invalid_request` | Handled; also shows the server's message | 422 (R2, R3, R8) | 422 | Match |
| 23 | Error `invalid_name` | Handled | 422 (R4) | 422 | Match |
| 24 | Error `invalid_time` | Handled; the text describes the R5 rules | 422 (R5) | 422; checks match R5 | Match |
| 25 | Error `room_not_found` | Handled | 404 (R2, R6) | 404 | Match |
| 26 | Error `booking_not_found` | Handled ("already cancelled") | 404 (R8) | 404 | Match |
| 27 | Error `overlap` | Handled | 409 (R7) | 409; check and insert done in one transaction (D6) | Match |
| 28 | Error `daily_limit` | Handled: "You already have 2 bookings on that day" | Not in sections 4 to 6; listed in section 7 "Proposed, not built" (Q1) | Not in `ERROR_STATUS`; no such rule in the service | **Mismatch** (frontend vs spec; backend correctly follows the spec) |
| 29 | Unknown error codes and non-JSON errors | Falls back to "The server answered <status>"; network failure gives "Cannot reach the server" | D8: undefined routes use FastAPI defaults | FastAPI defaults | Match |
| 30 | Rule order for a POST that breaks several rules | Shows whichever code comes back | R9: R3, R4, R5, R6, R7 | `_check_request` (R3, R4, R5), then room check (R6), then overlap (R7) | Match |

### Summary
- **Total items checked:** 30
- **Matching:** 29
- **Mismatching:** 1 (#28, `daily_limit`). The "two bookings per day" message can never appear, because no backend response will trigger it. Adding the rule would need a formal spec change by the product owner.
- **Gaps that don't break anything:**
  - The frontend never uses the optional `room_id` filter on `GET /api/bookings` (#8). The backend supports it, so this is not a mismatch.
  - The frontend reads only some fields: it never reads `date` from bookings. The backend returns all six fields as the spec requires.
  - HTML `maxlength=60` is larger than the 40-character limit in R4. The backend enforces 40 and the frontend shows `invalid_name`, so this is consistent.
- **Missing or unverified implementation details:** No backend files are missing. The check covers only what the code says. Actual runtime behaviour (JSON serialization, ordering, the D6 transaction under concurrent requests) was not exercised.
