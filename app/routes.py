"""HTTP translation for the section 4 API. No booking decisions are made here.

Each handler passes the raw request data to the service and turns the result, or a
RuleViolation, into an HTTP response.
"""

from __future__ import annotations

import json

from fastapi import APIRouter, Request, Response
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import JSONResponse

from .service import BookingService, RuleViolation

router = APIRouter()

# Section 6: the status for each error code.
ERROR_STATUS = {
    "invalid_request": 422,
    "invalid_name": 422,
    "invalid_time": 422,
    "room_not_found": 404,
    "booking_not_found": 404,
    "overlap": 409,
    "daily_limit": 409,
}

# Any JSON integer at or past these bounds is outside SQLite's 64-bit range (D2).
_TOO_BIG = 2**63
_TOO_SMALL = -(2**63) - 1


def error(code: str, message: str) -> JSONResponse:
    """R9: a body with exactly `error` and `message`."""
    return JSONResponse(status_code=ERROR_STATUS[code], content={"error": code, "message": message})


def _service(request: Request) -> BookingService:
    return request.app.state.service


def _reject_constant(name: str) -> None:
    """IC3: NaN, Infinity and -Infinity are not JSON."""
    raise ValueError(f"{name} is not valid JSON")


def _parse_int(text: str) -> int:
    """IC2: a JSON integer too long for int() is out of range; keep only its sign."""
    try:
        return int(text)
    except ValueError:
        return _TOO_SMALL if text.startswith("-") else _TOO_BIG


def _decode_json(raw: bytes) -> object:
    """Strict JSON decoding (IC3). Raises ValueError for anything that is not valid JSON."""
    try:
        return json.loads(
            raw.decode("utf-8"), parse_constant=_reject_constant, parse_int=_parse_int
        )
    except RecursionError as exc:  # nesting too deep for the decoder
        raise ValueError("JSON nested too deeply") from exc


@router.get("/api/rooms")
def list_rooms(request: Request):
    return _service(request).list_rooms()


@router.get("/api/bookings")
def list_bookings(request: Request):
    params = request.query_params
    try:
        return _service(request).list_bookings(params.get("date"), params.get("room_id"))
    except RuleViolation as v:
        return error(v.code, v.message)


@router.post("/api/bookings")
async def create_booking(request: Request):
    try:
        payload = _decode_json(await request.body())
    except ValueError:
        return error("invalid_request", "The body must be valid JSON.")
    try:
        booking = await run_in_threadpool(_service(request).create_booking, payload)
    except RuleViolation as v:
        return error(v.code, v.message)
    return JSONResponse(status_code=201, content=booking)


@router.delete("/api/bookings/{booking_id}")
def cancel_booking(booking_id: str, request: Request):
    try:
        _service(request).cancel_booking(booking_id)
    except RuleViolation as v:
        return error(v.code, v.message)
    return Response(status_code=204)
