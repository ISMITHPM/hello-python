import json
from datetime import date
from pathlib import Path

from .models import JobApplication


def save_applications(applications: list[JobApplication], filename: Path) -> None:
    data = [
        {
            "company": application.company,
            "role": application.role,
            "application_date": application.application_date.isoformat(),
            "status": application.status,
            "follow_up_date": (
                application.follow_up_date.isoformat()
                if application.follow_up_date is not None
                else None
            ),
            "notes": application.notes,
            "priority": application.priority,
        }
        for application in applications
    ]

    filename.write_text(json.dumps(data, indent=2), encoding="utf-8")


def load_applications(filename: Path) -> list[JobApplication]:
    if not filename.exists():
        return []

    data = json.loads(filename.read_text(encoding="utf-8"))

    return [
        JobApplication(
            company=item["company"],
            role=item["role"],
            application_date=date.fromisoformat(item["application_date"]),
            status=item.get("status", "Applied"),
            follow_up_date=(
                date.fromisoformat(item["follow_up_date"]) if item.get("follow_up_date") else None
            ),
            notes=item.get("notes", ""),
            priority=item.get("priority", "Medium"),
        )
        for item in data
    ]
