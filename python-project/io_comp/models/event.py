from datetime import time
from dataclasses import dataclass

@dataclass(frozen=True)
class Event:
    subject: str
    start_time: time
    end_time: time