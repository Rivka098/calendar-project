"""
Module for abstract calendar data source interface.

This module defines the abstract base class for calendar data sources,
which are responsible for loading calendar data from various sources
(e.g., files, APIs, databases) and returning them as PersonCalendar objects.
"""

from abc import ABC, abstractmethod
from typing import List
from io_comp.models.person_calendar import PersonCalendar


class CalendarDataSource(ABC):
    """
    Abstract base class for calendar data sources.
    
    This class defines the interface that all concrete calendar data source
    implementations must follow. Subclasses are responsible for implementing
    the load_calendars method to retrieve calendar data from their specific
    data source.
    """

    @abstractmethod
    def load_calendars(self) -> List[PersonCalendar]:
        """
        Load and return a list of person calendars from the data source.
        
        This method must be implemented by all subclasses to retrieve calendar
        data from their respective sources and convert it into PersonCalendar
        objects.
        
        Returns:
            List[PersonCalendar]: A list of PersonCalendar objects containing
                the calendar data loaded from the source.
        """
        pass