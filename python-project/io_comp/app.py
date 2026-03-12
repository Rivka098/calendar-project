"""
This is the App entry point
"""
from io_comp.datasource.csv_calendar_data_source import CSVCalendarDataSource
from io_comp.scheduler.meeting_scheduler import MeetingScheduler
from datetime import timedelta, datetime, date


def main():
    data_source = CSVCalendarDataSource("resources/calendar.csv")
    scheduler = MeetingScheduler(data_source)

    person_list = ["Alice", "Jack"]
    event_duration = timedelta(hours=1)

    slots = scheduler.find_available_slots(person_list, event_duration)

    print(f"Available slots for {person_list} (duration: {event_duration}):")
    for slot in slots:
        end_of_range = (datetime.combine(date.today(), slot.end) - event_duration).time()
        if slot.start == end_of_range:
            print(f"  Starting Time of available slots: {slot.start.strftime('%H:%M')}")
        else:
            print(f"  Starting Time of available slots: {slot.start.strftime('%H:%M')} - {end_of_range.strftime('%H:%M')}")

if __name__ == "__main__":
    main()