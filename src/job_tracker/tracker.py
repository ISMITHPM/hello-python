from .models import JobApplication


class JobTracker:
    def __init__(self):
        self.applications: list[JobApplication] = []

    def add_application(self, application: JobApplication) -> None:
        self.applications.append(application)

    def get_applications(self) -> list[JobApplication]:
        return self.applications
