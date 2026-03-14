
"""
Application entry point for the Meeting Scheduler.

This module serves as the main entry point for the IO Comp application.
It initializes the calendar data source, creates a meeting scheduler,
and finds available time slots for scheduling meetings between participants.
"""
from io_comp.datasource.csv_calendar_data_source import CSVCalendarDataSource
from io_comp.scheduler.meeting_scheduler import MeetingScheduler
from datetime import timedelta, datetime, date


def main():
    """
    Main function that orchestrates the meeting scheduling workflow.
    
    This function:
    1. Loads calendar data from a CSV file
    2. Creates a meeting scheduler instance
    3. Finds available slots for specified participants
    4. Displays the available time slots in a formatted manner
    
    The current implementation searches for 1-hour slots available for
    both Alice and Jack from the calendar data.
    """
    # Initialize the calendar data source from CSV file
    data_source = CSVCalendarDataSource("resources/calendar.csv")
    
    # Create the meeting scheduler with the loaded calendar data
    scheduler = MeetingScheduler(data_source)

    # Define participants and meeting duration
    person_list = ["Alice", "Jack"]
    event_duration = timedelta(hours=1)

    # Find all available time slots for the specified participants and duration
    slots = scheduler.find_available_slots(person_list, event_duration)

    # Display the available slots in a user-friendly format
    print(f"Available slots for {person_list} (duration: {event_duration}):")
    for slot in slots:
        # Calculate the end time of the available range by subtracting event duration
        end_of_range = (datetime.combine(date.today(), slot.end) - event_duration).time()
        
        # Display slot information: single time for exact match, or time range
        if slot.start == end_of_range:
            print(f"  Starting Time of available slots: {slot.start.strftime('%H:%M')}")
        else:
            print(f"  Starting Time of available slots: {slot.start.strftime('%H:%M')} - {end_of_range.strftime('%H:%M')}")


if __name__ == "__main__":
    main()
