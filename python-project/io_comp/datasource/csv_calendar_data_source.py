import csv
from typing import List
from datetime import time
from io_comp.models.person_calendar import PersonCalendar
from io_comp.models.event import Event
from io_comp.datasource.calendar_data_source import CalendarDataSource


class CSVCalendarDataSource(CalendarDataSource):
    def __init__(self, file_path: str):
        self.file_path = file_path

    def load_calendars(self) -> List[PersonCalendar]:
        calendars = {}
        with open(self.file_path, newline='') as csvfile:
            reader = csv.reader(csvfile)
            for row in reader:
                if len(row) != 4:
                    continue
                name, subject, start_str, end_str = [field.strip() for field in row]
                start = time.fromisoformat(start_str)
                end = time.fromisoformat(end_str)
                event = Event(subject, start, end)
                if name not in calendars:
                    calendars[name] = PersonCalendar(name)
                calendars[name].add_event(event)
        return list(calendars.values())