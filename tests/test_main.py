from datetime import date

from job_tracker.main import calculate_days_since_application
from job_tracker.models import JobApplication
from job_tracker.storage import load_applications, save_applications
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


def test_save_and_load_applications(tmp_path):
    application = JobApplication(
        company="Example Company",
        role="Senior Project Manager",
        application_date=date(2026, 10, 6),
    )

    filename = tmp_path / "applications.json"

    save_applications([application], filename)

    applications = load_applications(filename)

    assert len(applications) == 1
    assert applications[0] == application


def test_job_tracker_persists_applications(tmp_path):
    filename = tmp_path / "applications.json"

    tracker = JobTracker(filename)

    application = JobApplication(
        company="Example Company",
        role="Senior Project Manager",
        application_date=date(2026, 10, 6),
    )

    tracker.add_application(application)

    new_tracker = JobTracker(filename)

    assert len(new_tracker.get_applications()) == 1
    assert new_tracker.get_applications()[0] == application


def test_update_application_status():
    tracker = JobTracker()

    application = JobApplication(
        company="Example Company",
        role="Senior Project Manager",
        application_date=date(2026, 10, 6),
    )

    tracker.add_application(application)

    tracker.applications[0].status = "Interview"

    assert tracker.get_applications()[0].status == "Interview"


def test_application_default_status():
    application = JobApplication(
        company="Example Company",
        role="Senior Project Manager",
        application_date=date(2026, 10, 6),
    )

    assert application.status == "Applied"
