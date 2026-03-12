from abc import ABC, abstractmethod
from typing import List
from io_comp.models.person_calendar import PersonCalendar


class CalendarDataSource(ABC):
    @abstractmethod
    def load_calendars(self) -> List[PersonCalendar]:
        pass