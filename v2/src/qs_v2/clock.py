from datetime import datetime, timedelta, timezone


UTC = timezone.utc


def parse_time(value: str | datetime) -> datetime:
    if isinstance(value, datetime):
        if value.tzinfo is None:
            return value.replace(tzinfo=UTC)
        return value.astimezone(UTC)
    text = value.strip()
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    if "T" not in text and len(text) == 8:
        text = f"2026-12-21T{text}+00:00"
    parsed = datetime.fromisoformat(text)
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=UTC)
    return parsed.astimezone(UTC)


def iso(value: datetime) -> str:
    return value.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def plus_seconds(value: datetime, seconds: int) -> datetime:
    return value + timedelta(seconds=seconds)


def in_window(moment: datetime, start: datetime, end: datetime) -> bool:
    return start <= moment < end
