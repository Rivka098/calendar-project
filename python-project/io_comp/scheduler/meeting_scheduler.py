"""
Meeting scheduler module for finding available time slots across multiple calendars.

This module provides functionality to identify common free time slots when multiple
people need to schedule a meeting together.
"""

from typing import List
from datetime import time, timedelta
from io_comp.models.person_calendar import PersonCalendar
from io_comp.models.time_slot import TimeSlot
from io_comp.datasource.calendar_data_source import CalendarDataSource
from io_comp.exceptions import PersonNotFoundException, InvalidDurationException


class MeetingScheduler:
    """
    Scheduler for finding common available time slots across multiple calendars.
    
    This class loads calendars from a data source and provides methods to find
    overlapping free time slots that can accommodate a meeting of specified duration
    for a list of participants.
    """

    def __init__(self, data_source: CalendarDataSource):
        """
        Initialize the MeetingScheduler with calendar data from a data source.
        
        Args:
            data_source: A CalendarDataSource instance providing access to person calendars.
            
        Stores loaded calendars in a dictionary keyed by person name for efficient lookup.
        """
        self._calendars: dict[str, PersonCalendar] = {
            cal.name: cal
            for cal in data_source.load_calendars()
        }

    def find_available_slots(
        self,
        person_list: List[str],
        event_duration: timedelta
    ) -> List[time]:
        """
        Find all available time slots that can accommodate a meeting for the given people.
        
        Args:
            person_list: List of person names to find common free time for.
            event_duration: Required duration for the meeting as a timedelta object.
            
        Returns:
            List of TimeSlot objects representing common free time slots that are long enough
            to accommodate the requested event duration.
            
        Raises:
            InvalidDurationException: If event_duration is not greater than zero.
            PersonNotFoundException: If any person in person_list is not found in loaded calendars.
        """
        # Validate that event duration is positive
        if event_duration <= timedelta(0):
            raise InvalidDurationException("Event duration must be greater than zero")

        # Remove duplicate person names while preserving order semantics
        unique_persons = list(set(person_list))

        # Verify all requested people exist in the calendar database
        for person in unique_persons:
            if person not in self._calendars:
                raise PersonNotFoundException(person)

        # Retrieve free slots for each person from their calendar
        free_slots_per_person = [
            self._calendars[person].get_free_slots()
            for person in unique_persons
        ]

        # Find the intersection of all free slots across all people
        common_free = self._intersect_free_slots(free_slots_per_person)

        # Filter slots to only include those with sufficient duration for the meeting
        return [
            slot
            for slot in common_free
            if slot.duration() >= event_duration
        ]
         

    def _intersect_free_slots(
        self,
        free_slots_per_person: List[List[TimeSlot]]
    ) -> List[TimeSlot]:
        """
        Find the common free time slots across multiple people.
        
        Args:
            free_slots_per_person: List of free slot lists, one list per person.
            
        Returns:
            List of TimeSlot objects representing times when all people are free.
            
        Implements iterative intersection: starts with the first person's slots
        and progressively intersects with each subsequent person's slots.
        """
        # Handle edge case of no input
        if not free_slots_per_person:
            return []

        # Start with the first person's free slots as the baseline
        result = free_slots_per_person[0]
        
        # Iteratively intersect with each additional person's free slots
        for person_slots in free_slots_per_person[1:]:
            result = self._intersect_two(result, person_slots)
        return result

    def _intersect_two(
        self,
        slots_a: List[TimeSlot],
        slots_b: List[TimeSlot]
    ) -> List[TimeSlot]:
        """
        Find the intersection of two lists of time slots.
        
        Args:
            slots_a: First list of TimeSlot objects.
            slots_b: Second list of TimeSlot objects.
            
        Returns:
            List of TimeSlot objects representing the overlapping times between the two lists.
            
        For each pair of slots from the two lists, creates a new slot for any overlap
        (where start time is the maximum of the two starts and end time is the minimum
        of the two ends, only if start < end).
        """
        result = []
        # Compare each slot from list A with each slot from list B
        for a in slots_a:
            for b in slots_b:
                # Calculate overlap: latest start time and earliest end time
                start = max(a.start, b.start)
                end = min(a.end, b.end)
                # Only add if there is actual overlap (start < end)
                if start < end:
                    result.append(TimeSlot(start, end))
        return result
