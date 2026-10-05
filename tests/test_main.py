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


def test_get_applications_by_status():
    tracker = JobTracker()

    applied = JobApplication(
        company="Company A",
        role="Project Manager",
        application_date=date(2026, 10, 1),
        status="Applied",
    )

    interview = JobApplication(
        company="Company B",
        role="Business Analyst",
        application_date=date(2026, 10, 2),
        status="Interview",
    )

    tracker.add_application(applied)
    tracker.add_application(interview)

    applications = tracker.get_applications_by_status("Interview")

    assert len(applications) == 1
    assert applications[0] == interview


def test_get_applications_by_status_returns_empty_when_no_match():
    tracker = JobTracker()

    application = JobApplication(
        company="Company A",
        role="Project Manager",
        application_date=date(2026, 10, 1),
        status="Applied",
    )

    tracker.add_application(application)

    applications = tracker.get_applications_by_status("Offer")

    assert applications == []


def test_search_applications_by_company_or_role():
    tracker = JobTracker()

    application_one = JobApplication(
        company="Acme Consulting",
        role="Senior Project Manager",
        application_date=date(2026, 10, 1),
    )

    application_two = JobApplication(
        company="Example Financial",
        role="Business Analyst",
        application_date=date(2026, 10, 2),
    )

    tracker.add_application(application_one)
    tracker.add_application(application_two)

    results = tracker.search_applications("project")

    assert results == [application_one]


def test_search_applications_is_case_insensitive():
    tracker = JobTracker()

    application = JobApplication(
        company="Acme Consulting",
        role="Senior Project Manager",
        application_date=date(2026, 10, 1),
    )

    tracker.add_application(application)

    results = tracker.search_applications("ACME")

    assert results == [application]


def test_follow_up_date_is_persisted(tmp_path):
    application = JobApplication(
        company="Example Company",
        role="Senior Project Manager",
        application_date=date(2026, 10, 6),
        follow_up_date=date(2026, 10, 13),
    )

    filename = tmp_path / "applications.json"

    save_applications([application], filename)

    applications = load_applications(filename)

    assert len(applications) == 1
    assert applications[0].follow_up_date == date(2026, 10, 13)


def test_follow_up_date_can_be_empty(tmp_path):
    application = JobApplication(
        company="Example Company",
        role="Business Analyst",
        application_date=date(2026, 10, 6),
    )

    filename = tmp_path / "applications.json"

    save_applications([application], filename)

    applications = load_applications(filename)

    assert len(applications) == 1
    assert applications[0].follow_up_date is None


def test_get_follow_ups_due_includes_overdue_applications():
    tracker = JobTracker()

    application = JobApplication(
        company="Example Company",
        role="Senior Project Manager",
        application_date=date(2026, 10, 1),
        follow_up_date=date(2026, 10, 5),
    )

    tracker.add_application(application)

    results = tracker.get_follow_ups_due(date(2026, 10, 6))

    assert results == [application]


def test_get_follow_ups_due_includes_today():
    tracker = JobTracker()

    application = JobApplication(
        company="Example Company",
        role="Business Analyst",
        application_date=date(2026, 10, 1),
        follow_up_date=date(2026, 10, 6),
    )

    tracker.add_application(application)

    results = tracker.get_follow_ups_due(date(2026, 10, 6))

    assert results == [application]


def test_get_follow_ups_due_excludes_future_applications():
    tracker = JobTracker()

    application = JobApplication(
        company="Example Company",
        role="Project Manager",
        application_date=date(2026, 10, 1),
        follow_up_date=date(2026, 10, 10),
    )

    tracker.add_application(application)

    results = tracker.get_follow_ups_due(date(2026, 10, 6))

    assert results == []
