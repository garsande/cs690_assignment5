"""R11. Daily booking limit."""

import threading
from concurrent.futures import ThreadPoolExecutor

import pytest

from _rb_helpers import (
    DATE,
    OTHER_DATE,
    assert_error,
    assert_post_error,
    body,
    book,
    list_bookings,
    snapshot,
)


def _two_bookings(client, name="Ana"):
    """Create two valid bookings for one person."""
    first = book(
        client,
        room_id=1,
        start="09:00",
        end="10:00",
        booked_by=name,
    )
    second = book(
        client,
        room_id=2,
        start="11:00",
        end="12:00",
        booked_by=name,
    )
    return first, second


def test_r11_first_two_bookings_are_allowed(client):
    first, second = _two_bookings(client)

    assert first["id"] != second["id"]
    assert list_bookings(client) == [first, second]


def test_r11_third_booking_across_rooms_is_rejected(client):
    _two_bookings(client)

    assert_post_error(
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


def test_r11_name_comparison_ignores_case(client):
    book(client, room_id=1, booked_by="Ana")
    book(client, room_id=2, booked_by="ANA")

    assert_post_error(
        client,
        body(room_id=3, booked_by="ana"),
        409,
        "daily_limit",
    )


def test_r11_name_comparison_ignores_surrounding_spaces(client):
    first = book(
        client, room_id=1, booked_by="  Ana  "
    )
    second = book(
        client, room_id=2, booked_by="ANA"
    )

    assert first["booked_by"] == "Ana"
    assert second["booked_by"] == "ANA"

    assert_post_error(
        client,
        body(room_id=3, booked_by="  aNa  "),
        409,
        "daily_limit",
    )


def test_r11_cancellation_frees_a_booking_place(client):
    first, second = _two_bookings(client)

    replacement = body(
        room_id=3,
        start="13:00",
        end="14:00",
        booked_by="Ana",
    )

    assert_post_error(
        client, replacement, 409, "daily_limit"
    )

    response = client.delete(
        f"/api/bookings/{first['id']}"
    )
    assert response.status_code == 204
    assert response.content == b""

    third = book(client, **replacement)

    assert list_bookings(client) == [second, third]

    assert_post_error(
        client,
        body(room_id=4, booked_by="ANA"),
        409,
        "daily_limit",
    )


def test_r11_same_person_on_another_date_is_allowed(client):
    _two_bookings(client)

    third = book(
        client,
        room_id=3,
        date=OTHER_DATE,
        booked_by="Ana",
    )

    assert len(list_bookings(client, DATE)) == 2
    assert list_bookings(client, OTHER_DATE) == [third]


def test_r11_different_person_on_same_date_is_allowed(client):
    first, second = _two_bookings(client)

    third = book(
        client,
        room_id=3,
        booked_by="Ben",
    )

    assert list_bookings(client) == [
        first, second, third
    ]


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

    assert_post_error(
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


@pytest.mark.parametrize(
    "overrides,status,code",
    [
        ({"date": "2031-02-30"}, 422, "invalid_request"),
        ({"booked_by": " "}, 422, "invalid_name"),
        ({"start": "07:00"}, 422, "invalid_time"),
        ({"room_id": 99}, 404, "room_not_found"),
        (
            {
                "room_id": 1,
                "start": "09:30",
                "end": "10:30",
            },
            409,
            "overlap",
        ),
    ],
)
def test_r11_earlier_validation_rules_take_precedence(
    client, overrides, status, code
):
    _two_bookings(client)

    payload = body(
        room_id=3,
        start="13:00",
        end="14:00",
        booked_by="Ana",
    )
    payload.update(overrides)

    assert_post_error(client, payload, status, code)


def test_r11_limit_survives_application_restart(new_client):
    original = new_client("daily_limit.db")
    first, second = _two_bookings(original)

    restarted = new_client("daily_limit.db")

    assert list_bookings(restarted) == [first, second]

    assert_post_error(
        restarted,
        body(room_id=3, booked_by="ANA"),
        409,
        "daily_limit",
    )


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

    assert len(created) == 2, [
        response.status_code
        for response in responses
    ]
    assert len(rejected) == 2

    for response in rejected:
        assert_error(response, 409, "daily_limit")

    expected = sorted(
        [response.json() for response in created],
        key=lambda booking: (
            booking["room_id"],
            booking["start"],
        ),
    )

    assert snapshot(client) == {
        DATE: expected,
        OTHER_DATE: [],
    }