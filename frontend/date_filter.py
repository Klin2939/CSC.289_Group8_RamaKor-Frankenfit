from datetime import date, datetime, timezone

# Checks the entered dates. Blank fields have no restrictions.
def date_range(start_text, end_text):
    def parse(text):
        text = text.strip()
        if not text:
            return None

        try:
            value = date.fromisoformat(text)
            if value.isoformat() != text:
                raise ValueError()
            return value
        except ValueError:
            raise ValueError("Use a valid date in YYYY-MM-DD format.") from None

    start = parse(start_text)
    end = parse(end_text)

    if start is not None and end is not None and start > end:
        raise ValueError("From date cannot be later than Through date.")

    return start, end

# Decides whether a record falls within the date range.
def match_date(value, start, end, meal_timestamp=False):
    if start is None and end is None:
        return True

    try:
        if meal_timestamp:
            stamp = datetime.fromisoformat(str(value).replace("Z", "+00:00"))

            if stamp.tzinfo is None:
                stamp = stamp.replace(tzinfo=timezone.utc)

            day = stamp.astimezone().date()
        else:
            day = date.fromisoformat(str(value))

    except (ValueError, TypeError, OverflowError, OSError):
        return False

    return (
        (start is None or day >= start)
        and (end is None or day <= end)
    )