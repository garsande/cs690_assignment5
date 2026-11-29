"""Characterization tests for legacy/old_format.py (HANDOUT Part 10).

These tests pin what the code does today, right or wrong. Every expected value is a
literal copied from running the original, unchanged implementation; none comes from a
specification. A test that pins a clearly wrong result carries the comment
"# BUG: pinned, not fixed". Behavior that is odd but not clearly wrong (for example,
ignored extra parts or first-letter capitalization) is pinned without that comment.
Exceptions on malformed input are pinned with their exact class.
"""

import subprocess
import sys
from pathlib import Path

import pytest

from legacy.old_format import parse_old_row, to_24h

REPO = Path(__file__).resolve().parents[2]


def row(**overrides):
    """A well-formed export row, with optional field overrides."""
    data = {
        "room": "Room A",
        "day": "3/14/2031",
        "from": "9:00 AM",
        "to": "10:30 AM",
        "who": "ana",
    }
    data.update(overrides)
    return data


def booking(**overrides):
    """The dict parse_old_row returns for row(), with optional field overrides."""
    data = {
        "room_id": 1,
        "date": "2031-03-14",
        "start": "09:00",
        "end": "10:30",
        "booked_by": "Ana",
    }
    data.update(overrides)
    return data


# =====================================================================================
# to_24h: normal behavior
# =====================================================================================


@pytest.mark.parametrize(
    "text, expected",
    [("9:00 AM", "09:00"), ("10:30 AM", "10:30"), ("9:05 AM", "09:05"), (" 9:00 AM ", "09:00")],
)
def test_legacy_to_24h_am_time(text, expected):
    assert to_24h(text) == expected


@pytest.mark.parametrize(
    "text, expected",
    [("1:00 PM", "13:00"), ("2:00 PM", "14:00"), ("11:30 PM", "23:30")],
)
def test_legacy_to_24h_pm_time(text, expected):
    assert to_24h(text) == expected


@pytest.mark.parametrize(
    "text, expected",
    [("8:30", "08:30"), ("22:00", "22:00"), ("09:00", "09:00"), ("0:00 AM", "00:00")],
)
def test_legacy_to_24h_24_hour_input_without_suffix(text, expected):
    assert to_24h(text) == expected


# =====================================================================================
# to_24h: unspecified legacy behavior (odd, but not clearly wrong)
# =====================================================================================


@pytest.mark.parametrize(
    "text, expected",
    [("9:00:00 AM", "09:00"), ("1:30:45 PM", "13:30")],
)
def test_legacy_to_24h_extra_colon_components_dropped(text, expected):
    # Only the first two colon-separated parts are used; seconds are discarded.
    assert to_24h(text) == expected


@pytest.mark.parametrize(
    "text, expected",
    [("9:00 PM extra", "21:00"), ("9:00 PM PM", "21:00"), ("9:00 A.M.", "09:00")],
)
def test_legacy_to_24h_extra_words_after_suffix_ignored(text, expected):
    # Only the second space-separated word is inspected, and only for exactly "PM".
    assert to_24h(text) == expected


@pytest.mark.parametrize(
    "text, expected",
    [("+9:00", "09:00"), ("١:00", "01:00")],
)
def test_legacy_to_24h_hour_parsed_with_int_semantics(text, expected):
    # int() accepts a sign and Unicode decimal digits in the hour.
    assert to_24h(text) == expected


# =====================================================================================
# to_24h: incorrect results
# =====================================================================================


# BUG: pinned, not fixed
@pytest.mark.parametrize(
    "text, expected",
    [("12:30 PM", "24:30"), ("12:00 PM", "24:00")],
)
def test_legacy_to_24h_noon_pm_adds_12(text, expected):
    assert to_24h(text) == expected


# BUG: pinned, not fixed
@pytest.mark.parametrize(
    "text, expected",
    [("12:00 AM", "12:00"), ("12:30 AM", "12:30")],
)
def test_legacy_to_24h_midnight_am_not_converted(text, expected):
    assert to_24h(text) == expected


# BUG: pinned, not fixed
@pytest.mark.parametrize(
    "text, expected",
    [("3:00 pm", "03:00"), ("4:00 Pm", "04:00")],
)
def test_legacy_to_24h_lowercase_pm_ignored(text, expected):
    assert to_24h(text) == expected


# BUG: pinned, not fixed
def test_legacy_to_24h_single_digit_minute_not_padded():
    assert to_24h("9:5 AM") == "09:5"


# BUG: pinned, not fixed
def test_legacy_to_24h_suffix_without_space_kept():
    assert to_24h("9:00AM") == "09:00AM"


# BUG: pinned, not fixed
def test_legacy_to_24h_hour_13_pm_gives_25():
    assert to_24h("13:00 PM") == "25:00"


# BUG: pinned, not fixed
@pytest.mark.parametrize(
    "text, expected",
    [("9:00\tPM", "09:00\tPM"), ("\t9:00\tPM", "09:00\tPM")],
)
def test_legacy_to_24h_tab_before_pm_not_split(text, expected):
    # split(" ") does not split on tabs, so the tab and "PM" end up in the minutes.
    assert to_24h(text) == expected


# BUG: pinned, not fixed
@pytest.mark.parametrize(
    "text, expected",
    [("9:00  PM", "09:00"), ("9:00   PM", "09:00"), ("1:00  PM", "01:00")],
)
def test_legacy_to_24h_repeated_spaces_before_pm_lose_pm(text, expected):
    # split(" ") yields an empty second word, so "PM" is never seen.
    assert to_24h(text) == expected


# BUG: pinned, not fixed
@pytest.mark.parametrize(
    "text, expected",
    [("9:xx AM", "09:xx"), ("9:ab", "09:ab")],
)
def test_legacy_to_24h_non_numeric_minutes_kept(text, expected):
    assert to_24h(text) == expected


# BUG: pinned, not fixed
@pytest.mark.parametrize(
    "text, expected",
    [("-1:00", "-1:00"), ("-1:00 PM", "11:00")],
)
def test_legacy_to_24h_negative_hour_accepted(text, expected):
    assert to_24h(text) == expected


# =====================================================================================
# to_24h: exceptions
# =====================================================================================


@pytest.mark.parametrize("text", ["9", " 9 :00"])
def test_legacy_to_24h_no_colon_raises_index_error(text):
    with pytest.raises(IndexError):
        to_24h(text)


@pytest.mark.parametrize("text", ["x:00 AM", ""])
def test_legacy_to_24h_non_numeric_hour_raises_value_error(text):
    with pytest.raises(ValueError):
        to_24h(text)


@pytest.mark.parametrize("value", [None, 900, 9.5, ["9:00"]])
def test_legacy_to_24h_non_string_raises_attribute_error(value):
    with pytest.raises(AttributeError):
        to_24h(value)


def test_legacy_to_24h_bytes_raises_type_error():
    with pytest.raises(TypeError):
        to_24h(b"9:00")


# =====================================================================================
# parse_old_row: normal behavior
# =====================================================================================


def test_legacy_parse_old_row_normal_row():
    assert parse_old_row(row()) == booking()


def test_legacy_parse_old_row_trims_and_capitalizes_first_letter():
    assert parse_old_row(row(room=" Room B ", who="  bo chen")) == booking(
        room_id=2, booked_by="Bo chen"
    )


@pytest.mark.parametrize(
    "day, expected_date",
    [("12/1/31", "2031-12-01"), ("03/02/2031", "2031-03-02"), (" 3/14/2031 ", "2031-03-14")],
)
def test_legacy_parse_old_row_two_digit_year_and_padding(day, expected_date):
    assert parse_old_row(row(day=day)) == booking(date=expected_date)


def test_legacy_parse_old_row_extra_keys_ignored():
    assert parse_old_row(row(extra="x")) == booking()


# =====================================================================================
# parse_old_row: unspecified legacy behavior (odd, but not clearly wrong)
# =====================================================================================


def test_legacy_parse_old_row_two_digit_year_99_becomes_2099():
    # Every two-digit year is placed in the 2000s.
    assert parse_old_row(row(day="3/14/99")) == booking(date="2099-03-14")


@pytest.mark.parametrize("day", ["3/14/2031/9", "3/14/2031/9/x"])
def test_legacy_parse_old_row_extra_date_components_ignored(day):
    assert parse_old_row(row(day=day)) == booking()


@pytest.mark.parametrize(
    "who, expected_name",
    [("ANA lee", "ANA lee"), ("élodie", "Élodie"), ("1ana", "1ana"), ("ǆeljko", "Ǆeljko")],
)
def test_legacy_parse_old_row_only_first_character_upper_cased(who, expected_name):
    # str.upper() on the first character only; the rest is left as typed.
    assert parse_old_row(row(who=who)) == booking(booked_by=expected_name)


def test_legacy_parse_old_row_sharp_s_name():
    # "ß".upper() is "SS", so the name grows by one character.
    assert parse_old_row(row(who="ßigrid")) == booking(booked_by="SSigrid")


# =====================================================================================
# parse_old_row: incorrect results
# =====================================================================================


# BUG: pinned, not fixed
def test_legacy_parse_old_row_noon_pm_row():
    assert parse_old_row(
        {"room": "Room A", "day": "3/15/2031", "from": "12:30 PM", "to": "2:00 PM", "who": "sam"}
    ) == {"room_id": 1, "date": "2031-03-15", "start": "24:30", "end": "14:00", "booked_by": "Sam"}


# BUG: pinned, not fixed
def test_legacy_parse_old_row_lowercase_pm_row():
    assert parse_old_row(
        {"room": "Room B", "day": "3/15/2031", "from": "3:00 pm", "to": "4:00 pm", "who": "Mia"}
    ) == {"room_id": 2, "date": "2031-03-15", "start": "03:00", "end": "04:00", "booked_by": "Mia"}


# BUG: pinned, not fixed
def test_legacy_parse_old_row_single_digit_minute_row():
    assert parse_old_row(
        {"room": "Room C", "day": "3/16/2031", "from": "9:5 AM", "to": "10:00 AM", "who": "omar"}
    ) == {"room_id": 3, "date": "2031-03-16", "start": "09:5", "end": "10:00", "booked_by": "Omar"}


# BUG: pinned, not fixed
@pytest.mark.parametrize(
    "day, expected_date",
    [
        ("13/45/2031", "2031-13-45"),
        ("14/3/2031", "2031-14-03"),
        ("3/14/1", "1-03-14"),
        ("3/14/031", "031-03-14"),
    ],
)
def test_legacy_parse_old_row_no_date_validation(day, expected_date):
    assert parse_old_row(row(day=day)) == booking(date=expected_date)


# =====================================================================================
# parse_old_row: exceptions
# =====================================================================================


@pytest.mark.parametrize("room", ["Room E", "room a", "Room  A"])
def test_legacy_parse_old_row_unknown_room_raises_key_error(room):
    with pytest.raises(KeyError):
        parse_old_row(row(room=room))


@pytest.mark.parametrize("who", ["", "   "])
def test_legacy_parse_old_row_empty_name_raises_index_error(who):
    with pytest.raises(IndexError):
        parse_old_row(row(who=who))


@pytest.mark.parametrize("day", ["2031-03-14", "3/14"])
def test_legacy_parse_old_row_bad_date_raises_index_error(day):
    with pytest.raises(IndexError):
        parse_old_row(row(day=day))


@pytest.mark.parametrize("missing", ["room", "day", "from", "to", "who"])
def test_legacy_parse_old_row_missing_field_raises_key_error(missing):
    data = row()
    del data[missing]
    with pytest.raises(KeyError):
        parse_old_row(data)


def test_legacy_parse_old_row_none_name_raises_attribute_error():
    with pytest.raises(AttributeError):
        parse_old_row(row(who=None))


# =====================================================================================
# Command line: the sample export
# =====================================================================================


# BUG: pinned, not fixed
def test_legacy_cli_sample_output():
    # Rows 5, 6 and 7 pin the three known wrong outputs: 24:30, 03:00/04:00, and 09:5.
    result = subprocess.run(
        [sys.executable, "-m", "legacy.old_format", "legacy/old_bookings.csv"],
        cwd=REPO,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )
    assert result.stdout.splitlines() == [
        "{'room_id': 1, 'date': '2031-03-14', 'start': '09:00', 'end': '10:30', 'booked_by': 'Ana'}",
        "{'room_id': 2, 'date': '2031-03-14', 'start': '13:00', 'end': '14:00', 'booked_by': 'Bo chen'}",
        "{'room_id': 3, 'date': '2031-12-01', 'start': '10:00', 'end': '11:30', 'booked_by': 'Priya'}",
        "{'room_id': 4, 'date': '2031-03-02', 'start': '08:30', 'end': '10:00', 'booked_by': 'Lee'}",
        "{'room_id': 1, 'date': '2031-03-15', 'start': '24:30', 'end': '14:00', 'booked_by': 'Sam'}",
        "{'room_id': 2, 'date': '2031-03-15', 'start': '03:00', 'end': '04:00', 'booked_by': 'Mia'}",
        "{'room_id': 3, 'date': '2031-03-16', 'start': '09:5', 'end': '10:00', 'booked_by': 'Omar'}",
    ]
    assert result.stderr == ""
