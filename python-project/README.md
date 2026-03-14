# python-project

## Description

A Python-based calendar event management system designed to find available meeting slots across multiple participants' calendars. This project implements a meeting scheduler that reads calendar data from CSV files and identifies common free time slots for scheduling meetings.

## Features

- **CSV Calendar Data Loading**: Import calendar events from CSV files
- **Multi-Person Scheduling**: Find available time slots for multiple calendar owners
- **Flexible Duration Support**: Specify custom meeting durations for slot calculation
- **Time Slot Management**: Efficient identification of free time windows
- **Exception Handling**: Custom exception handling for robust error management
- **Modular Architecture**: Clean separation of concerns with datasources, models, and scheduler components
- **Comprehensive Testing**: Unit tests included for application validation

## Project Structure

```
python-project/
├── io_comp/
│   ├── __init__.py                           # Package initialization
│   ├── app.py                                # Main application entry point
│   ├── datasource/
│   │   ├── __init__.py                       # Datasource module exports
│   │   ├── calendar_data_source.py           # Abstract base class for data sources
│   │   └── csv_calendar_data_source.py       # CSV file implementation
│   ├── exceptions/
│   │   ├── __init__.py                       # Exceptions module exports
│   │   └── exceptions.py                     # Custom exception definitions
│   ├── models/
│   │   ├── __init__.py                       # Models module exports
│   │   ├── event.py                          # Event model definition
│   │   ├── person_calendar.py                # PersonCalendar model definition
│   │   └── time_slot.py                      # TimeSlot model definition
│   └── scheduler/
│       ├── __init__.py                       # Scheduler module exports
│       └── meeting_scheduler.py              # Core meeting scheduling logic
├── tests/
│   ├── __init__.py                           # Tests package initialization
│   └── test_app.py                           # Application tests
├── setup.py                                  # Package installation configuration
└── README.md                                 # This file
```

## Installation

### Prerequisites
- Python 3.7 or higher
- pip (Python package installer)

### Setup Instructions

1. **Clone the repository** (if applicable):
   ```bash
   git clone <repository-url>
   cd python-project
   ```

2. **Install the package**:
   ```bash
   pip install -e .
   ```

3. **Install development dependencies** (if applicable):
   ```bash
   pip install -r requirements-dev.txt
   ```

## Usage

### Running the Application

Execute the main application from the command line:

```bash
python -m io_comp.app
```

### Example: Finding Available Meeting Slots

```python
from io_comp.datasource.csv_calendar_data_source import CSVCalendarDataSource
from io_comp.scheduler.meeting_scheduler import MeetingScheduler
from datetime import timedelta

# Initialize the data source with a CSV file
data_source = CSVCalendarDataSource("path/to/calendar.csv")

# Create a scheduler instance
scheduler = MeetingScheduler(data_source)

# Define participants and meeting duration
participants = ["Alice", "Jack"]
meeting_duration = timedelta(hours=1)

# Find available slots
available_slots = scheduler.find_available_slots(participants, meeting_duration)

# Display results
for slot in available_slots:
    print(f"Available from {slot.start} to {slot.end}")
```

### CSV Calendar File Format

Ensure your calendar CSV file follows this format:

```csv
Person,EventStart,EventEnd
Alice,09:00,10:00
Alice,14:00,15:30
Jack,09:30,10:30
Jack,13:00,16:00
```

### Running Tests

Execute the test suite using:

```bash
python -m pytest tests/
```

Or run a specific test file:

```bash
python -m pytest tests/test_app.py -v
```

## Core Components

### DataSource
- **CalendarDataSource**: Abstract base class defining the interface for calendar data providers
- **CSVCalendarDataSource**: Concrete implementation for reading calendar data from CSV files

### Models
- **Event**: Represents a single calendar event with start and end times
- **PersonCalendar**: Contains a person's identifier and their associated events
- **TimeSlot**: Represents a block of available time

### Scheduler
- **MeetingScheduler**: Main scheduling engine that finds common available time slots across multiple calendars

### Exceptions
Custom exceptions for handling application-specific errors

## License

This project is provided as-is for educational and professional use. Please refer to your organization's policies for specific licensing requirements.