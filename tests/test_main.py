from datetime import date

from job_tracker.main import calculate_days_since_application
from job_tracker.models import JobApplication
from job_tracker.tracker import JobTracker


def test_calculate_days_since_application():
    application_date = date(2026, 10, 1)
    current_date = date(2026, 10, 6)

    assert calculate_days_since_application(application_date, current_date) == 5


def test_job_application():
    application = JobApplication(
        company="Example Company",
        role="Senior Project Manager",
        application_date=date(2026, 10, 6),
    )

    assert application.company == "Example Company"
    assert application.role == "Senior Project Manager"
    assert application.status == "Applied"


def test_job_tracker():
    tracker = JobTracker()

    application = JobApplication(
        company="Example Company",
        role="Senior Project Manager",
        application_date=date(2026, 10, 6),
    )

    tracker.add_application(application)

    applications = tracker.get_applications()

    assert len(applications) == 1
    assert applications[0] == application
