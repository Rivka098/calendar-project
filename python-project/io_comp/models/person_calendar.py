"""
Person Calendar Module

This module provides the PersonCalendar class which manages a person's calendar events
and provides functionality to track busy and free time slots throughout a day.
"""

from typing import List
from datetime import time
from io_comp.models.event import Event
from io_comp.models.time_slot import TimeSlot


class PersonCalendar:
    """
    Manages a person's calendar with events and provides busy/free slot analysis.
    
    This class allows tracking of calendar events for a person and can calculate
    which time periods are busy (occupied with events) and which are free.
    
    Attributes:
        name (str): The name of the person whose calendar this is.
        events (List[Event]): A list of Event objects scheduled on this calendar.
    """

    def __init__(self, name: str, events: List[Event] = None):
        """
        Initialize a PersonCalendar instance.
        
        Args:
            name (str): The name of the person.
            events (List[Event], optional): Initial list of events. Defaults to None (empty list).
        """
        self.name = name
        self.events = events or []

    def add_event(self, event: Event):
        """
        Add an event to the person's calendar.
        
        Args:
            event (Event): The event to add to the calendar.
        """
        self.events.append(event)

    def get_busy_slots(self) -> List[TimeSlot]:
        """
        Get a list of merged busy time slots from all calendar events.
        
        Busy slots are calculated by sorting events by start time and merging
        any overlapping or adjacent time periods into single TimeSlot objects.
        
        Returns:
            List[TimeSlot]: A list of non-overlapping TimeSlot objects representing
                           busy periods. Returns an empty list if no events exist.
        """
        if not self.events:
            return []

        # Sort all events chronologically by start time
        sorted_events = sorted(self.events, key=lambda e: e.start_time)
        # Initialize merged list with the first event's time slot
        merged = [TimeSlot(sorted_events[0].start_time, sorted_events[0].end_time)]

        # Iterate through remaining events and merge overlapping slots
        for current in sorted_events[1:]:
            last = merged[-1]
            # Check if current event overlaps or is adjacent to the last merged slot
            if current.start_time <= last.end:
                # Merge by extending the last slot if current event extends beyond it
                merged[-1] = TimeSlot(last.start, max(last.end, current.end_time))
            else:
                # No overlap, add current event as a new separate busy slot
                merged.append(TimeSlot(current.start_time, current.end_time))

        return merged

    def get_free_slots(self, day_start: time = time(7, 0), day_end: time = time(19, 0)) -> List[TimeSlot]:
        """
        Get a list of free time slots during a specified day period.
        
        Free slots are calculated by finding gaps between busy slots within the
        specified day boundaries.
        
        Args:
            day_start (time, optional): The start time of the day. Defaults to 7:00 AM.
            day_end (time, optional): The end time of the day. Defaults to 7:00 PM.
        
        Returns:
            List[TimeSlot]: A list of TimeSlot objects representing free periods
                           between day_start and day_end.
        """
        busy = self.get_busy_slots()
        free = []
        prev_end = day_start

        # Find gaps between busy slots
        for slot in busy:
            # If there's a gap between the previous end time and current slot start
            if slot.start > prev_end:
                free.append(TimeSlot(prev_end, slot.start))
            # Update the end time to the maximum of current tracking point and slot end
            prev_end = max(prev_end, slot.end)

        # Check if there's free time after the last busy slot until day end
        if prev_end < day_end:
            free.append(TimeSlot(prev_end, day_end))

        return free
