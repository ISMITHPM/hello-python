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

    def update_status(self, application_number: int, status: str) -> None:
        if application_number < 1 or application_number > len(self.applications):
            raise ValueError("Invalid application number.")

        self.applications[application_number - 1].status = status

        if self.filename is not None:
            save_applications(self.applications, self.filename)
