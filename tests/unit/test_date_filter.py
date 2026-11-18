from datetime import date, datetime

import pytest

from frontend.date_filter import date_range, match_date

pytestmark = pytest.mark.unit


@pytest.mark.parametrize(
    ("start_text", "end_text", "expected"),
    [
        ("", "", (None, None)),
        ("2026-10-25", "", (date(2026, 10, 25), None)),
        ("", "2026-10-26", (None, date(2026, 10, 26))),
        (
            "2026-10-25",
            "2026-10-26",
            (date(2026, 10, 25), date(2026, 10, 26)),
        ),
    ],
)
# Verify date ranges accept blank and valid ISO bounds.
def test_date_range_accepts_blank_and_valid_iso_bounds(
    start_text,
    end_text,
    expected,
):
    assert date_range(start_text, end_text) == expected


@pytest.mark.parametrize(
    ("start_text", "end_text"),
    [
        ("2026-2-3", ""),
        ("2026-02-30", ""),
        ("", "not-a-date"),
        ("2026-10-26", "2026-10-25"),
    ],
)
# Verify date ranges reject invalid or reversed bounds.
def test_date_range_rejects_invalid_or_reversed_bounds(start_text, end_text):
    with pytest.raises(ValueError):
        date_range(start_text, end_text)


# Verify date matching includes boundaries and supports open-ended ranges.
def test_match_date_includes_boundaries_and_supports_open_ended_ranges():
    assert match_date("2026-10-25", None, date(2026, 10, 25))
    assert match_date("2026-10-25", date(2026, 10, 25), None)
    assert not match_date(
        "2026-10-24",
        date(2026, 10, 25),
        date(2026, 10, 26),
    )


# Verify meal timestamps use the local calendar day for UTC and naive values.
def test_match_meal_timestamp_uses_local_day_for_utc_and_naive_values():
    aware_timestamp = "2026-10-26T03:56:26+00:00"
    local_day = datetime.fromisoformat(aware_timestamp).astimezone().date()

    assert match_date(aware_timestamp, local_day, local_day, meal_timestamp=True)
    assert match_date(
        "2026-10-26 03:56:26",
        local_day,
        local_day,
        meal_timestamp=True,
    )


@pytest.mark.parametrize("timestamp", ["not-a-timestamp", None])
# Verify meal timestamp matching excludes invalid values.
def test_match_meal_timestamp_excludes_invalid_values(timestamp):
    assert not match_date(
        timestamp,
        date(2026, 10, 25),
        date(2026, 10, 26),
        meal_timestamp=True,
    )
