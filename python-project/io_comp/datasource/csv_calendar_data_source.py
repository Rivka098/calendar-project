"""
CSV Calendar Data Source Module

This module provides functionality to load calendar data from CSV files.
It implements the CalendarDataSource interface to parse CSV files containing
person calendar events and convert them into PersonCalendar objects.
"""

import csv
from typing import List
from datetime import time
from io_comp.models.person_calendar import PersonCalendar
from io_comp.models.event import Event
from io_comp.datasource.calendar_data_source import CalendarDataSource


class CSVCalendarDataSource(CalendarDataSource):
    """
    A calendar data source that reads calendar events from a CSV file.
    
    This class implements the CalendarDataSource interface and parses CSV files
    to extract calendar events for multiple people. Each row in the CSV should
    contain person name, event subject, start time, and end time.
    """

    def __init__(self, file_path: str):
        """
        Initialize the CSV calendar data source.
        
        Args:
            file_path (str): The path to the CSV file containing calendar events.
                           Expected format: name, subject, start_time, end_time
        """
        self.file_path = file_path

    def load_calendars(self) -> List[PersonCalendar]:
        """
        Load and parse calendar events from the CSV file.
        
        Reads the CSV file line by line, extracting event information and grouping
        events by person name. Each valid row must contain exactly 4 fields:
        name, subject, start_time (ISO format), and end_time (ISO format).
        Invalid rows are skipped.
        
        Returns:
            List[PersonCalendar]: A list of PersonCalendar objects, one for each
                                 unique person found in the CSV file, populated
                                 with their respective events.
        """
        # Dictionary to group events by person name
        calendars = {}
        
        with open(self.file_path, newline='') as csvfile:
            reader = csv.reader(csvfile)
            for row in reader:
                # Skip rows that don't have exactly 4 fields
                if len(row) != 4:
                    continue
                
                # Unpack and strip whitespace from each field
                name, subject, start_str, end_str = [field.strip() for field in row]
                
                # Parse time strings in ISO format (HH:MM:SS)
                start = time.fromisoformat(start_str)
                end = time.fromisoformat(end_str)
                
                # Create an event object with the parsed data
                event = Event(subject, start, end)
                
                # Create a new PersonCalendar for this person if it doesn't exist
                if name not in calendars:
                    calendars[name] = PersonCalendar(name)
                
                # Add the event to the person's calendar
                calendars[name].add_event(event)
        
        # Return all accumulated calendars as a list
        return list(calendars.values())