"""
Event model module for managing event data structures.

This module contains the Event dataclass which represents a scheduled event
with a subject and time window. Events are immutable (frozen) to ensure
data integrity.
"""

from datetime import time
from dataclasses import dataclass


@dataclass(frozen=True)
class Event:
    """
    Represents a scheduled event with a subject and time range.
    
    This is an immutable dataclass that stores information about a single event,
    including what it is (subject) and when it occurs (start_time to end_time).
    
    Attributes:
        subject (str): The title or description of the event.
        start_time (time): The start time of the event.
        end_time (time): The end time of the event.
    """
    subject: str
    start_time: time
    end_time: time