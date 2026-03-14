"""
Exception classes for the calendar application.

This module defines custom exceptions used throughout the io_comp application
for handling calendar-related errors and validation failures.
"""


class PersonNotFoundException(Exception):
    """
    Exception raised when a person cannot be found in the calendar.
    
    Attributes:
        person_name (str): The name of the person that was not found.
    """
    
    def __init__(self, person_name: str):
        """
        Initialize the PersonNotFoundException.
        
        Args:
            person_name (str): The name of the person that could not be found.
        """
        super().__init__(f"Person '{person_name}' not found in calendar")
        self.person_name = person_name


class InvalidDurationException(Exception):
    """
    Exception raised when an event has an invalid duration.
    
    This exception is raised when the duration of an event does not meet
    the required constraints (e.g., negative duration, zero duration, etc.).
    """
    pass


class InvalidEventException(Exception):
    """
    Exception raised when an event is invalid.
    
    This exception is raised when an event object or event data does not
    meet the required validation criteria for calendar operations.
    """
    pass