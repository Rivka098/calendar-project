from typing import List
from datetime import time
from io_comp.models.event import Event
from io_comp.models.time_slot import TimeSlot


class PersonCalendar:
    def __init__(self, name: str, events: List[Event] = None):
        self.name = name
        self.events = events or []

    def add_event(self, event: Event):
        self.events.append(event)

    def get_busy_slots(self) -> List[TimeSlot]:
        if not self.events:
            return []

        sorted_events = sorted(self.events, key=lambda e: e.start_time)
        merged = [TimeSlot(sorted_events[0].start_time, sorted_events[0].end_time)]

        for current in sorted_events[1:]:
            last = merged[-1]
            if current.start_time <= last.end:
                merged[-1] = TimeSlot(last.start, max(last.end, current.end_time))
            else:
                merged.append(TimeSlot(current.start_time, current.end_time))

        return merged

    def get_free_slots(self, day_start: time = time(7, 0), day_end: time = time(19, 0)) -> List[TimeSlot]:
        busy = self.get_busy_slots()
        free = []
        prev_end = day_start

        for slot in busy:
            if slot.start > prev_end:
                free.append(TimeSlot(prev_end, slot.start))
            prev_end = max(prev_end, slot.end)

        if prev_end < day_end:
            free.append(TimeSlot(prev_end, day_end))

        return free