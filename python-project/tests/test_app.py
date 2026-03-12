import pytest
from datetime import time, timedelta
from unittest.mock import MagicMock
from io_comp.models.event import Event
from io_comp.models.time_slot import TimeSlot
from io_comp.models.person_calendar import PersonCalendar
from io_comp.datasource.csv_calendar_data_source import CSVCalendarDataSource
from io_comp.scheduler.meeting_scheduler import MeetingScheduler
from io_comp.exceptions import PersonNotFoundException, InvalidDurationException


# ─── Fixtures ───────────────────────────────────────────────────────────────

@pytest.fixture
def alice_calendar():
    cal = PersonCalendar("Alice")
    cal.add_event(Event("Morning meeting", time(8, 0), time(9, 30)))
    cal.add_event(Event("Lunch with Jack", time(13, 0), time(14, 0)))
    cal.add_event(Event("Yoga", time(16, 0), time(17, 0)))
    return cal

@pytest.fixture
def jack_calendar():
    cal = PersonCalendar("Jack")
    cal.add_event(Event("Morning meeting", time(8, 0), time(8, 50)))
    cal.add_event(Event("Sales call", time(9, 0), time(9, 40)))
    cal.add_event(Event("Lunch with Alice", time(13, 0), time(14, 0)))
    cal.add_event(Event("Yoga", time(16, 0), time(17, 0)))
    return cal

@pytest.fixture
def scheduler(alice_calendar, jack_calendar):
    data_source = MagicMock()
    data_source.load_calendars.return_value = [alice_calendar, jack_calendar]
    return MeetingScheduler(data_source)


# ─── find_available_slots ────────────────────────────────────────────────────

class TestFindAvailableSlots:

    def test_happy_path_alice_and_jack(self, scheduler):
        result = scheduler.find_available_slots(["Alice", "Jack"], timedelta(hours=1))
        assert result == [
            TimeSlot(time(7, 0), time(8, 0)),
            TimeSlot(time(9, 40), time(13, 0)),
            TimeSlot(time(14, 0), time(16, 0)),
            TimeSlot(time(17, 0), time(19, 0))
        ]


    def test_person_not_found_raises_exception(self, scheduler):
        with pytest.raises(PersonNotFoundException):
            scheduler.find_available_slots(["Alice", "Bob"], timedelta(hours=1))

    def test_invalid_duration_raises_exception(self, scheduler):
        with pytest.raises(InvalidDurationException):
            scheduler.find_available_slots(["Alice", "Jack"], timedelta(0))

    def test_negative_duration_raises_exception(self, scheduler):
        with pytest.raises(InvalidDurationException):
            scheduler.find_available_slots(["Alice", "Jack"], timedelta(hours=-1))

    def test_dedup_same_person_twice(self, scheduler):
        result_with_dup = scheduler.find_available_slots(["Alice", "Alice", "Jack"], timedelta(hours=1))
        result_without_dup = scheduler.find_available_slots(["Alice", "Jack"], timedelta(hours=1))
        assert result_with_dup == result_without_dup

    def test_single_person(self, scheduler):
        result = scheduler.find_available_slots(["Alice"], timedelta(hours=1))
        assert any(slot.start == time(7, 0) for slot in result)
        assert any(slot.start == time(9, 30) for slot in result)


# ─── get_free_slots ──────────────────────────────────────────────────────────

class TestGetFreeSlots:

    def test_happy_path(self, alice_calendar):
        free = alice_calendar.get_free_slots()
        assert TimeSlot(time(7, 0), time(8, 0)) in free
        assert TimeSlot(time(9, 30), time(13, 0)) in free
        assert TimeSlot(time(14, 0), time(16, 0)) in free
        assert TimeSlot(time(17, 0), time(19, 0)) in free

    def test_empty_calendar_returns_full_day(self):
        cal = PersonCalendar("Empty")
        free = cal.get_free_slots()
        assert free == [TimeSlot(time(7, 0), time(19, 0))]

    def test_overlapping_events_are_merged(self):
        cal = PersonCalendar("Test")
        cal.add_event(Event("Meeting 1", time(8, 0), time(9, 30)))
        cal.add_event(Event("Meeting 2", time(9, 0), time(10, 0)))
        free = cal.get_free_slots()
        assert TimeSlot(time(7, 0), time(8, 0)) in free
        assert TimeSlot(time(10, 0), time(19, 0)) in free
        assert not any(s.start == time(9, 0) for s in free)

    def test_event_at_start_of_day(self):
        cal = PersonCalendar("Test")
        cal.add_event(Event("Early meeting", time(7, 0), time(8, 0)))
        free = cal.get_free_slots()
        assert not any(s.start < time(7, 0) for s in free)

    def test_event_at_end_of_day(self):
        cal = PersonCalendar("Test")
        cal.add_event(Event("Late meeting", time(18, 0), time(19, 0)))
        free = cal.get_free_slots()
        assert not any(s.end > time(19, 0) for s in free)


# ─── load_calendars ──────────────────────────────────────────────────────────

class TestLoadCalendars:

    def test_happy_path(self, tmp_path):
        csv_content = (
            "Alice,Morning meeting,08:00,09:30\n"
            "Alice,Lunch,13:00,14:00\n"
            "Jack,Sales call,09:00,09:40\n"
        )
        csv_file = tmp_path / "calendar.csv"
        csv_file.write_text(csv_content)

        source = CSVCalendarDataSource(str(csv_file))
        calendars = source.load_calendars()
        names = [cal.name for cal in calendars]

        assert "Alice" in names
        assert "Jack" in names
        alice = next(cal for cal in calendars if cal.name == "Alice")
        assert len(alice.events) == 2

    def test_malformed_row_is_skipped(self, tmp_path):
        csv_content = (
            "Alice,Morning meeting,08:00,09:30\n"
            "this,is,a,bad,row\n"
            "Jack,Sales call,09:00,09:40\n"
        )
        csv_file = tmp_path / "calendar.csv"
        csv_file.write_text(csv_content)

        source = CSVCalendarDataSource(str(csv_file))
        calendars = source.load_calendars()
        assert len(calendars) == 2

    def test_same_person_multiple_rows_merged(self, tmp_path):
        csv_content = (
            "Alice,Morning meeting,08:00,09:30\n"
            "Alice,Lunch,13:00,14:00\n"
            "Alice,Yoga,16:00,17:00\n"
        )
        csv_file = tmp_path / "calendar.csv"
        csv_file.write_text(csv_content)

        source = CSVCalendarDataSource(str(csv_file))
        calendars = source.load_calendars()

        assert len(calendars) == 1
        assert calendars[0].name == "Alice"
        assert len(calendars[0].events) == 3