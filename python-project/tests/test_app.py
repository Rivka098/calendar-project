"""
Test suite for the IO Comp meeting scheduler application.

This module contains unit tests for the meeting scheduler functionality,
including calendar management, slot availability detection, and CSV data source loading.
Tests cover happy paths, edge cases, and error conditions.
"""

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
    """
    Create a sample calendar for Alice with three scheduled events.
    
    Returns:
        PersonCalendar: Alice's calendar with morning meeting, lunch, and yoga events.
    """
    cal = PersonCalendar("Alice")
    cal.add_event(Event("Morning meeting", time(8, 0), time(9, 30)))
    cal.add_event(Event("Lunch with Jack", time(13, 0), time(14, 0)))
    cal.add_event(Event("Yoga", time(16, 0), time(17, 0)))
    return cal

@pytest.fixture
def jack_calendar():
    """
    Create a sample calendar for Jack with four scheduled events.
    
    Returns:
        PersonCalendar: Jack's calendar with morning meeting, sales call, lunch, and yoga events.
    """
    cal = PersonCalendar("Jack")
    cal.add_event(Event("Morning meeting", time(8, 0), time(8, 50)))
    cal.add_event(Event("Sales call", time(9, 0), time(9, 40)))
    cal.add_event(Event("Lunch with Alice", time(13, 0), time(14, 0)))
    cal.add_event(Event("Yoga", time(16, 0), time(17, 0)))
    return cal

@pytest.fixture
def scheduler(alice_calendar, jack_calendar):
    """
    Create a MeetingScheduler instance with mocked calendar data source.
    
    Args:
        alice_calendar (PersonCalendar): Alice's calendar fixture.
        jack_calendar (PersonCalendar): Jack's calendar fixture.
    
    Returns:
        MeetingScheduler: Scheduler instance with mocked data source returning both calendars.
    """
    data_source = MagicMock()
    data_source.load_calendars.return_value = [alice_calendar, jack_calendar]
    return MeetingScheduler(data_source)


# ─── find_available_slots ────────────────────────────────────────────────────

class TestFindAvailableSlots:
    """Test suite for the find_available_slots method of MeetingScheduler."""

    def test_happy_path_alice_and_jack(self, scheduler):
        """
        Test finding 1-hour available slots for both Alice and Jack.
        
        Verifies that the scheduler correctly identifies all time slots where both
        people are simultaneously free for at least one hour.
        """
        result = scheduler.find_available_slots(["Alice", "Jack"], timedelta(hours=1))
        assert result == [
            TimeSlot(time(7, 0), time(8, 0)),
            TimeSlot(time(9, 40), time(13, 0)),
            TimeSlot(time(14, 0), time(16, 0)),
            TimeSlot(time(17, 0), time(19, 0))
        ]


    def test_person_not_found_raises_exception(self, scheduler):
        """
        Test that PersonNotFoundException is raised when a requested person doesn't exist.
        
        Verifies error handling when attempting to find slots for a person
        whose calendar is not available in the data source.
        """
        with pytest.raises(PersonNotFoundException):
            scheduler.find_available_slots(["Alice", "Bob"], timedelta(hours=1))

    def test_invalid_duration_raises_exception(self, scheduler):
        """
        Test that InvalidDurationException is raised for zero duration.
        
        Verifies that the scheduler rejects zero-duration meeting requests.
        """
        with pytest.raises(InvalidDurationException):
            scheduler.find_available_slots(["Alice", "Jack"], timedelta(0))

    def test_negative_duration_raises_exception(self, scheduler):
        """
        Test that InvalidDurationException is raised for negative duration.
        
        Verifies that the scheduler rejects negative-duration meeting requests.
        """
        with pytest.raises(InvalidDurationException):
            scheduler.find_available_slots(["Alice", "Jack"], timedelta(hours=-1))

    def test_dedup_same_person_twice(self, scheduler):
        """
        Test that duplicate person names are handled correctly.
        
        Verifies that requesting the same person multiple times in the attendee list
        produces the same results as requesting them once (deduplication).
        """
        result_with_dup = scheduler.find_available_slots(["Alice", "Alice", "Jack"], timedelta(hours=1))
        result_without_dup = scheduler.find_available_slots(["Alice", "Jack"], timedelta(hours=1))
        assert result_with_dup == result_without_dup

    def test_single_person(self, scheduler):
        """
        Test finding available slots for a single person.
        
        Verifies that the scheduler correctly identifies free time slots
        in a single person's calendar.
        """
        result = scheduler.find_available_slots(["Alice"], timedelta(hours=1))
        assert any(slot.start == time(7, 0) for slot in result)
        assert any(slot.start == time(9, 30) for slot in result)


# ─── get_free_slots ──────────────────────────────────────────────────────────

class TestGetFreeSlots:
    """Test suite for the get_free_slots method of PersonCalendar."""

    def test_happy_path(self, alice_calendar):
        """
        Test retrieving free time slots from Alice's calendar.
        
        Verifies that the calendar correctly identifies all gaps between scheduled events.
        """
        free = alice_calendar.get_free_slots()
        assert TimeSlot(time(7, 0), time(8, 0)) in free
        assert TimeSlot(time(9, 30), time(13, 0)) in free
        assert TimeSlot(time(14, 0), time(16, 0)) in free
        assert TimeSlot(time(17, 0), time(19, 0)) in free

    def test_empty_calendar_returns_full_day(self):
        """
        Test that an empty calendar returns the entire business day as available.
        
        Verifies that a person with no scheduled events shows the full day
        (7 AM to 7 PM) as free.
        """
        cal = PersonCalendar("Empty")
        free = cal.get_free_slots()
        assert free == [TimeSlot(time(7, 0), time(19, 0))]

    def test_overlapping_events_are_merged(self):
        """
        Test that overlapping events are properly merged into a single busy period.
        
        Verifies that two overlapping meetings are treated as one continuous
        busy block when determining free slots.
        """
        cal = PersonCalendar("Test")
        cal.add_event(Event("Meeting 1", time(8, 0), time(9, 30)))
        cal.add_event(Event("Meeting 2", time(9, 0), time(10, 0)))
        free = cal.get_free_slots()
        assert TimeSlot(time(7, 0), time(8, 0)) in free
        assert TimeSlot(time(10, 0), time(19, 0)) in free
        # Ensure no gap exists between the two meetings
        assert not any(s.start == time(9, 0) for s in free)

    def test_event_at_start_of_day(self):
        """
        Test that events at the start of the business day are handled correctly.
        
        Verifies that no free slots are generated before the first event
        when it starts exactly at 7 AM.
        """
        cal = PersonCalendar("Test")
        cal.add_event(Event("Early meeting", time(7, 0), time(8, 0)))
        free = cal.get_free_slots()
        # Ensure no free slots start before the business day start
        assert not any(s.start < time(7, 0) for s in free)

    def test_event_at_end_of_day(self):
        """
        Test that events at the end of the business day are handled correctly.
        
        Verifies that no free slots are generated after the last event
        when it ends exactly at 7 PM.
        """
        cal = PersonCalendar("Test")
        cal.add_event(Event("Late meeting", time(18, 0), time(19, 0)))
        free = cal.get_free_slots()
        # Ensure no free slots extend beyond the business day end
        assert not any(s.end > time(19, 0) for s in free)


# ─── load_calendars ──────────────────────────────────────────────────────────

class TestLoadCalendars:
    """Test suite for the load_calendars method of CSVCalendarDataSource."""

    def test_happy_path(self, tmp_path):
        """
        Test loading calendars from a valid CSV file.
        
        Verifies that the CSV data source correctly parses calendar events
        and creates PersonCalendar objects for multiple people.
        """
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
        """
        Test that malformed CSV rows are gracefully skipped.
        
        Verifies that the data source continues processing valid rows
        even when encountering rows with incorrect format.
        """
        csv_content = (
            "Alice,Morning meeting,08:00,09:30\n"
            "this,is,a,bad,row\n"
            "Jack,Sales call,09:00,09:40\n"
        )
        csv_file = tmp_path / "calendar.csv"
        csv_file.write_text(csv_content)

        source = CSVCalendarDataSource(str(csv_file))
        calendars = source.load_calendars()
        # Only Alice and Jack should be loaded; malformed row is skipped
        assert len(calendars) == 2

    def test_same_person_multiple_rows_merged(self, tmp_path):
        """
        Test that multiple rows for the same person are merged into one calendar.
        
        Verifies that when a person appears in multiple CSV rows, all their events
        are consolidated into a single PersonCalendar object.
        """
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
