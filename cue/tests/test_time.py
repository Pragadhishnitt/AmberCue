from datetime import datetime
from zoneinfo import ZoneInfo

from cue.timeutil import parse_when

IST = ZoneInfo("Asia/Kolkata")
REF = datetime(2026, 12, 1, 11, 0, tzinfo=IST)


def test_full_date_and_time_with_zone_name():
    when = parse_when("7 December 2026 at 13:40 IST", IST, REF)
    assert when.kind == "instant"
    assert when.start.isoformat() == "2026-12-07T13:40:00+05:30"


def test_iso_instant_is_kept_exactly():
    when = parse_when("2026-12-04T09:00:00+05:30", IST, REF)
    assert when.kind == "instant" and when.start.isoformat() == "2026-12-04T09:00:00+05:30"


def test_date_without_year_takes_the_nearest_year():
    assert parse_when("7 December", IST, REF).start.date().isoformat() == "2026-12-07"
    # A January date stated in December means the coming January, not the one eleven months back.
    assert parse_when("January 5", IST, REF).start.date().isoformat() == "2027-01-05"


def test_bare_weekday_is_the_first_one_after_the_statement():
    when = parse_when("Friday", IST, REF)  # the statement was made on Tuesday 1 December
    assert when.kind == "weekday" and when.start.date().isoformat() == "2026-12-04"


def test_weekday_that_disagrees_with_the_date_is_flagged_not_moved():
    when = parse_when("Tuesday 7 December", IST, REF)  # 7 December 2026 is a Monday
    assert when.start.date().isoformat() == "2026-12-07"
    assert "does not match" in when.note


def test_text_without_a_date_resolves_to_nothing():
    when = parse_when("as soon as the test passes", IST, REF)
    assert when.kind == "none" and not when.resolved


def test_impossible_date_is_not_invented():
    assert parse_when("31 February 2027", IST, REF).kind == "none"
