from dataclasses import dataclass
from datetime import date


@dataclass
class JobApplication:
    company: str
    role: str
    application_date: date
    status: str = "Applied"
    follow_up_date: date | None = None
    notes: str = ""
    priority: str = "Medium"
