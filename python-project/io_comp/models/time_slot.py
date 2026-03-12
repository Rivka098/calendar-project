from datetime import time, timedelta, date, datetime

class TimeSlot:
    def __init__(self, start: time, end: time):
        self.start = start
        self.end = end

    def duration(self) -> timedelta:
        start_dt = datetime.combine(date.today(), self.start)
        end_dt = datetime.combine(date.today(), self.end)
        return end_dt - start_dt

    def __eq__(self, other):
        return isinstance(other, TimeSlot) and self.start == other.start and self.end == other.end

    def __repr__(self):
        return f"TimeSlot({self.start.strftime('%H:%M')}, {self.end.strftime('%H:%M')})"