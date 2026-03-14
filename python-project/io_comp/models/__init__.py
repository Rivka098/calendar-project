"""
Models package for io_comp application.

This module exports core model classes used throughout the application:
- Event: Represents a calendar event with timing and participant information
- TimeSlot: Represents a time period for scheduling
- PersonCalendar: Represents a person's calendar with their events and availability
"""

from io_comp.models.event import Event
from io_comp.models.time_slot import TimeSlot
from io_comp.models.person_calendar import PersonCalendar

__all__ = ['Event', 'TimeSlot', 'PersonCalendar']
