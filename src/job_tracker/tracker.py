from datetime import date
from pathlib import Path

from .models import JobApplication
from .storage import load_applications, save_applications


class JobTracker:
    def __init__(self, filename: Path | None = None):
        self.filename = filename
        self.applications: list[JobApplication] = []

        if self.filename is not None:
            self.applications = load_applications(self.filename)

    def add_application(self, application: JobApplication) -> None:
        self.applications.append(application)

        if self.filename is not None:
            save_applications(self.applications, self.filename)

    def get_applications(self) -> list[JobApplication]:
        return self.applications

    def get_applications_by_status(self, status: str) -> list[JobApplication]:
        return [application for application in self.applications if application.status == status]

    def get_applications_by_priority(self, priority: str) -> list[JobApplication]:
        return [
            application for application in self.applications if application.priority == priority
        ]

    def get_applications_sorted_by_priority(self) -> list[JobApplication]:
        priority_order = {"High": 0, "Medium": 1, "Low": 2}

        return sorted(
            self.applications,
            key=lambda application: priority_order.get(application.priority, 1),
        )

    def get_status_counts(self) -> dict[str, int]:
        statuses = ["Applied", "Interview", "Offer", "Rejected"]

        return {status: len(self.get_applications_by_status(status)) for status in statuses}

    def get_dashboard_summary(self, current_date: date) -> dict[str, int]:
        status_counts = self.get_status_counts()

        return {
            "total": len(self.applications),
            **status_counts,
            "follow_ups_due": len(self.get_follow_ups_due(current_date)),
        }

    def search_applications(self, search_term: str) -> list[JobApplication]:
        search_term = search_term.lower()

        return [
            application
            for application in self.applications
            if search_term in application.company.lower() or search_term in application.role.lower()
        ]

    def get_follow_ups_due(self, current_date: date) -> list[JobApplication]:
        return [
            application
            for application in self.applications
            if application.follow_up_date is not None and application.follow_up_date <= current_date
        ]

    def update_status(self, application_number: int, status: str) -> None:
        if application_number < 1 or application_number > len(self.applications):
            raise ValueError("Invalid application number.")

        self.applications[application_number - 1].status = status

        if self.filename is not None:
            save_applications(self.applications, self.filename)

    def update_application(
        self,
        application_number: int,
        company: str,
        role: str,
        follow_up_date: date | None,
        notes: str = "",
        priority: str = "Low",
    ) -> None:
        if application_number < 1 or application_number > len(self.applications):
            raise ValueError("Invalid application number.")

        application = self.applications[application_number - 1]
        application.company = company
        application.role = role
        application.follow_up_date = follow_up_date
        application.notes = notes
        application.priority = priority

        if self.filename is not None:
            save_applications(self.applications, self.filename)
