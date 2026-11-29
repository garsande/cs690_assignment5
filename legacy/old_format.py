"""Converts rows from the old booking system's export (legacy/old_bookings.csv)
into the format of the new backend.

Written years ago for the old system. Nobody remembers every case it handles, and it
has no tests. The plan is to import the old bookings next term, so this code has to
be made safe to change first.

Run it on the sample export:
    python -m legacy.old_format legacy/old_bookings.csv
"""

from collections.abc import Mapping

ROOMS = {"Room A": 1, "Room B": 2, "Room C": 3, "Room D": 4}

# Time text, for example "1:30 PM".
WORD_SEPARATOR = " "  # exactly one space: tabs and runs of spaces are not separators
TIME_SEPARATOR = ":"
PM_SUFFIX = "PM"  # matched exactly: "pm" or "Pm" is not recognized
PM_HOUR_OFFSET = 12  # added to every PM hour, 12 PM included

# Date text, month first, for example "3/14/2031" or "12/1/31".
DATE_SEPARATOR = "/"
ISO_SEPARATOR = "-"
SHORT_YEAR_LENGTH = 2
SHORT_YEAR_CENTURY = "20"  # every two-digit year is placed in the 2000s

# Hours, months and days are left-padded with zeros to this width.
PADDED_WIDTH = 2


def to_24h(text: str) -> str:
    """Convert an old-system time such as "1:30 PM" to "HH:MM" text.

    Only the first word, split on single spaces, holds the time. The hour is read
    with int() and zero-padded; the minutes are copied as written, without padding
    or checks. If the second word is exactly "PM", 12 is added to the hour.

    Raises ValueError if the hour is not an integer, and IndexError if the first
    word has no colon.
    """
    words = text.strip().split(WORD_SEPARATOR)
    clock = words[0].split(TIME_SEPARATOR)
    hour = int(clock[0])
    minutes = clock[1]
    if len(words) > 1 and words[1] == PM_SUFFIX:
        hour = hour + PM_HOUR_OFFSET
    return str(hour).zfill(PADDED_WIDTH) + TIME_SEPARATOR + minutes


def parse_old_row(row: Mapping[str, str]) -> dict[str, int | str]:
    """Convert one row of the old export into a booking dict for the new backend.

    The row needs the keys "room", "day", "from", "to" and "who". The room name is
    looked up exactly, after trimming. The day is read as month/day/year; any parts
    after the year are ignored, and nothing is checked against the calendar. The
    name is trimmed, and its first character is upper-cased with str.upper().

    Raises KeyError for a missing key or an unknown room, and IndexError for a day
    with fewer than three parts or an empty name.
    """
    room = ROOMS[row["room"].strip()]
    day = row["day"].strip()
    date_parts = day.split(DATE_SEPARATOR)
    month = date_parts[0]
    day_of_month = date_parts[1]
    year = date_parts[2]
    if len(year) == SHORT_YEAR_LENGTH:
        year = SHORT_YEAR_CENTURY + year
    date = (
        year
        + ISO_SEPARATOR
        + month.zfill(PADDED_WIDTH)
        + ISO_SEPARATOR
        + day_of_month.zfill(PADDED_WIDTH)
    )
    name = row["who"].strip()
    name = name[0].upper() + name[1:]
    return {
        "room_id": room,
        "date": date,
        "start": to_24h(row["from"]),
        "end": to_24h(row["to"]),
        "booked_by": name,
    }


if __name__ == "__main__":
    import csv
    import sys

    with open(sys.argv[1], newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            print(parse_old_row(row))
