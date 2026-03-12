from typing import List
from datetime import time, timedelta
from io_comp.models.person_calendar import PersonCalendar
from io_comp.models.time_slot import TimeSlot
from io_comp.datasource.calendar_data_source import CalendarDataSource
from io_comp.exceptions import PersonNotFoundException, InvalidDurationException


class MeetingScheduler:
    def __init__(self, data_source: CalendarDataSource):
        self._calendars: dict[str, PersonCalendar] = {
            cal.name: cal
            for cal in data_source.load_calendars()
        }

    def find_available_slots(
        self,
        person_list: List[str],
        event_duration: timedelta
    ) -> List[time]:

        if event_duration <= timedelta(0):
            raise InvalidDurationException("Event duration must be greater than zero")

        unique_persons = list(set(person_list))

        for person in unique_persons:
            if person not in self._calendars:
                raise PersonNotFoundException(person)

        free_slots_per_person = [
            self._calendars[person].get_free_slots()
            for person in unique_persons
        ]

        common_free = self._intersect_free_slots(free_slots_per_person)

        return [
            slot
            for slot in common_free
            if slot.duration() >= event_duration
        ]
         

    def _intersect_free_slots(
        self,
        free_slots_per_person: List[List[TimeSlot]]
    ) -> List[TimeSlot]:
        if not free_slots_per_person:
            return []

        result = free_slots_per_person[0]
        for person_slots in free_slots_per_person[1:]:
            result = self._intersect_two(result, person_slots)
        return result

    def _intersect_two(
        self,
        slots_a: List[TimeSlot],
        slots_b: List[TimeSlot]
    ) -> List[TimeSlot]:
        result = []
        for a in slots_a:
            for b in slots_b:
                start = max(a.start, b.start)
                end = min(a.end, b.end)
                if start < end:
                    result.append(TimeSlot(start, end))
        return result