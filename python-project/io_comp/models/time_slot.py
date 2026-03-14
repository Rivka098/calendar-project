"""
Module for managing time slots with start and end times.

This module provides the TimeSlot class for representing and manipulating
time intervals within a single day.
"""

from datetime import time, timedelta, date, datetime


class TimeSlot:
    """
    Represents a time slot with a start and end time.
    
    A TimeSlot defines a continuous period within a day, from a start time
    to an end time. It provides utilities to calculate duration and compare
    time slots for equality.
    
    Attributes:
        start (time): The start time of the slot.
        end (time): The end time of the slot.
    """

    def __init__(self, start: time, end: time):
        """
        Initialize a TimeSlot with start and end times.
        
        Args:
            start (time): The start time of the slot.
            end (time): The end time of the slot.
        """
        self.start = start
        self.end = end

    def duration(self) -> timedelta:
        """
        Calculate the duration of the time slot.
        
        Combines the start and end times with a common date to compute
        the elapsed time between them.
        
        Returns:
            timedelta: The duration between start and end time.
        """
        # Combine start and end times with today's date to enable timedelta calculation
        start_dt = datetime.combine(date.today(), self.start)
        end_dt = datetime.combine(date.today(), self.end)
        # Calculate the difference between end and start datetime objects
        return end_dt - start_dt

    def __eq__(self, other):
        """
        Compare equality between two TimeSlot instances.
        
        Two TimeSlots are equal if they are both TimeSlot instances and have
        the same start and end times.
        
        Args:
            other: The object to compare with.
            
        Returns:
            bool: True if both slots have identical start and end times, False otherwise.
        """
        return isinstance(other, TimeSlot) and self.start == other.start and self.end == other.end

    def __repr__(self):
        """
        Return a string representation of the TimeSlot.
        
        Formats the start and end times in HH:MM format for readability.
        
        Returns:
            str: A formatted string representation of the time slot.
        """
        return f"TimeSlot({self.start.strftime('%H:%M')}, {self.end.strftime('%H:%M')})"