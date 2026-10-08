from datetime import date, timedelta

from job_tracker.cli import (
    get_application_number,
    get_required_input,
    get_status_choice,
)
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


def test_dashboard_counts_applications_by_status(tmp_path):
    tracker = JobTracker(tmp_path / "applications.json")

    tracker.add_application(
        JobApplication(
            company="Company A",
            role="Project Manager",
            application_date=date.today(),
            status="Applied",
        )
    )

    tracker.add_application(
        JobApplication(
            company="Company B",
            role="Business Analyst",
            application_date=date.today(),
            status="Interview",
        )
    )

    tracker.add_application(
        JobApplication(
            company="Company C",
            role="Solution Architect",
            application_date=date.today(),
            status="Offer",
        )
    )

    assert len(tracker.get_applications()) == 3
    assert len(tracker.get_applications_by_status("Applied")) == 1
    assert len(tracker.get_applications_by_status("Interview")) == 1
    assert len(tracker.get_applications_by_status("Offer")) == 1
    assert len(tracker.get_applications_by_status("Rejected")) == 0


def test_dashboard_counts_follow_ups_due(tmp_path):
    tracker = JobTracker(tmp_path / "applications.json")

    tracker.add_application(
        JobApplication(
            company="Company A",
            role="Project Manager",
            application_date=date.today(),
            follow_up_date=date.today(),
        )
    )

    tracker.add_application(
        JobApplication(
            company="Company B",
            role="Business Analyst",
            application_date=date.today(),
            follow_up_date=date.today() + timedelta(days=1),
        )
    )

    due = tracker.get_follow_ups_due(date.today())

    assert len(due) == 1
    assert due[0].company == "Company A"


def test_get_status_counts(tmp_path):
    tracker = JobTracker(tmp_path / "applications.json")

    tracker.add_application(
        JobApplication(
            company="Company A",
            role="Project Manager",
            application_date=date.today(),
            status="Applied",
        )
    )

    tracker.add_application(
        JobApplication(
            company="Company B",
            role="Business Analyst",
            application_date=date.today(),
            status="Interview",
        )
    )

    tracker.add_application(
        JobApplication(
            company="Company C",
            role="Solution Architect",
            application_date=date.today(),
            status="Interview",
        )
    )

    counts = tracker.get_status_counts()

    assert counts == {
        "Applied": 1,
        "Interview": 2,
        "Offer": 0,
        "Rejected": 0,
    }


def test_get_dashboard_summary(tmp_path):
    tracker = JobTracker(tmp_path / "applications.json")

    tracker.add_application(
        JobApplication(
            company="Company A",
            role="Project Manager",
            application_date=date.today(),
            status="Applied",
            follow_up_date=date.today(),
        )
    )

    tracker.add_application(
        JobApplication(
            company="Company B",
            role="Business Analyst",
            application_date=date.today(),
            status="Interview",
        )
    )

    summary = tracker.get_dashboard_summary(date.today())

    assert summary == {
        "total": 2,
        "Applied": 1,
        "Interview": 1,
        "Offer": 0,
        "Rejected": 0,
        "follow_ups_due": 1,
    }


def test_get_required_input_accepts_value(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda _: " Project Manager ")

    assert get_required_input("Role: ") == "Project Manager"


def test_get_required_input_rejects_empty_value(monkeypatch, capsys):
    monkeypatch.setattr("builtins.input", lambda _: "   ")

    assert get_required_input("Role: ") is None
    assert "This field cannot be empty." in capsys.readouterr().out


def test_get_application_number_accepts_valid_number(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda _: "2")

    assert get_application_number("Choose: ", 3) == 2


def test_get_application_number_rejects_invalid_text(monkeypatch, capsys):
    monkeypatch.setattr("builtins.input", lambda _: "abc")

    assert get_application_number("Choose: ", 3) is None
    assert "Please enter a valid number." in capsys.readouterr().out


def test_get_application_number_rejects_number_out_of_range(monkeypatch, capsys):
    monkeypatch.setattr("builtins.input", lambda _: "4")

    assert get_application_number("Choose: ", 3) is None
    assert "between 1 and 3" in capsys.readouterr().out


def test_get_status_choice_accepts_valid_status(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda _: "2")

    statuses = ["Applied", "Interview", "Offer", "Rejected"]

    assert get_status_choice(statuses) == "Interview"


def test_get_status_choice_rejects_invalid_text(monkeypatch, capsys):
    monkeypatch.setattr("builtins.input", lambda _: "abc")

    statuses = ["Applied", "Interview", "Offer", "Rejected"]

    assert get_status_choice(statuses) is None
    assert "Please enter a valid number." in capsys.readouterr().out


def test_get_status_choice_rejects_out_of_range(monkeypatch, capsys):
    monkeypatch.setattr("builtins.input", lambda _: "5")

    statuses = ["Applied", "Interview", "Offer", "Rejected"]

    assert get_status_choice(statuses) is None
    assert "between 1 and 4" in capsys.readouterr().out


def test_update_application(tmp_path):
    tracker = JobTracker(tmp_path / "applications.json")

    tracker.add_application(
        JobApplication(
            company="Old Company",
            role="Old Role",
            application_date=date.today(),
            follow_up_date=date.today(),
        )
    )

    tracker.update_application(
        1,
        "New Company",
        "New Role",
        None,
    )

    application = tracker.get_applications()[0]

    assert application.company == "New Company"
    assert application.role == "New Role"
    assert application.follow_up_date is None


def test_update_application_persists_changes(tmp_path):
    filename = tmp_path / "applications.json"

    tracker = JobTracker(filename)

    tracker.add_application(
        JobApplication(
            company="Old Company",
            role="Old Role",
            application_date=date.today(),
        )
    )

    tracker.update_application(
        1,
        "New Company",
        "New Role",
        date.today(),
    )

    reloaded_tracker = JobTracker(filename)
    application = reloaded_tracker.get_applications()[0]

    assert application.company == "New Company"
    assert application.role == "New Role"
    assert application.follow_up_date == date.today()


def test_update_application_rejects_invalid_number(tmp_path):
    tracker = JobTracker(tmp_path / "applications.json")

    tracker.add_application(
        JobApplication(
            company="Company A",
            role="Project Manager",
            application_date=date.today(),
        )
    )

    try:
        tracker.update_application(
            2,
            "New Company",
            "New Role",
            None,
        )
    except ValueError as error:
        assert str(error) == "Invalid application number."
    else:
        raise AssertionError("Expected ValueError")


def test_application_notes_are_saved_and_loaded(tmp_path):
    filename = tmp_path / "applications.json"

    tracker = JobTracker(filename)

    tracker.add_application(
        JobApplication(
            company="Acme Corp",
            role="Project Manager",
            application_date=date.today(),
            notes="Spoke with hiring manager. Follow up next week.",
        )
    )

    reloaded_tracker = JobTracker(filename)
    application = reloaded_tracker.get_applications()[0]

    assert application.notes == "Spoke with hiring manager. Follow up next week."


def test_update_application_notes(tmp_path):
    tracker = JobTracker(tmp_path / "applications.json")

    tracker.add_application(
        JobApplication(
            company="Old Company",
            role="Old Role",
            application_date=date.today(),
            notes="Initial notes",
        )
    )

    tracker.update_application(
        1,
        "New Company",
        "New Role",
        None,
        "Updated notes",
    )

    application = tracker.get_applications()[0]

    assert application.company == "New Company"
    assert application.role == "New Role"
    assert application.notes == "Updated notes"


def test_update_application_can_clear_notes(tmp_path):
    tracker = JobTracker(tmp_path / "applications.json")

    tracker.add_application(
        JobApplication(
            company="Company A",
            role="Project Manager",
            application_date=date.today(),
            notes="Notes to remove",
        )
    )

    tracker.update_application(
        1,
        "Company A",
        "Project Manager",
        None,
        "",
    )

    application = tracker.get_applications()[0]

    assert application.notes == ""


def test_application_priority_defaults_to_medium(tmp_path):
    tracker = JobTracker(tmp_path / "applications.json")

    tracker.add_application(
        JobApplication(
            company="Company A",
            role="Project Manager",
            application_date=date.today(),
        )
    )

    application = tracker.get_applications()[0]

    assert application.priority == "Medium"


def test_application_priority_is_saved_and_loaded(tmp_path):
    filename = tmp_path / "applications.json"

    tracker = JobTracker(filename)

    tracker.add_application(
        JobApplication(
            company="Company A",
            role="Project Manager",
            application_date=date.today(),
            priority="High",
        )
    )

    reloaded_tracker = JobTracker(filename)
    application = reloaded_tracker.get_applications()[0]

    assert application.priority == "High"


def test_application_priority_can_be_low(tmp_path):
    tracker = JobTracker(tmp_path / "applications.json")

    tracker.add_application(
        JobApplication(
            company="Company B",
            role="Business Analyst",
            application_date=date.today(),
            priority="Low",
        )
    )

    application = tracker.get_applications()[0]
    assert application.priority == "Low"


def test_update_application_priority(tmp_path):
    tracker = JobTracker(tmp_path / "applications.json")

    tracker.add_application(
        JobApplication(
            company="Company A",
            role="Project Manager",
            application_date=date.today(),
            priority="Medium",
        )
    )

    tracker.update_application(
        1,
        "Company A",
        "Project Manager",
        None,
        "",
    )

    application = tracker.get_applications()[0]

    assert application.priority == "Low"


def test_get_applications_by_priority(tmp_path):
    tracker = JobTracker(tmp_path / "applications.json")

    tracker.add_application(
        JobApplication(
            company="Company A",
            role="Project Manager",
            application_date=date.today(),
            priority="High",
        )
    )
    tracker.add_application(
        JobApplication(
            company="Company B",
            role="Business Analyst",
            application_date=date.today(),
            priority="Low",
        )
    )
    tracker.add_application(
        JobApplication(
            company="Company C",
            role="Project Manager",
            application_date=date.today(),
            priority="High",
        )
    )

    high_priority = tracker.get_applications_by_priority("High")

    assert len(high_priority) == 2
    assert all(application.priority == "High" for application in high_priority)


def test_get_applications_sorted_by_priority(tmp_path):
    tracker = JobTracker(tmp_path / "applications.json")

    for company, priority in [
        ("Company A", "Low"),
        ("Company B", "High"),
        ("Company C", "Medium"),
    ]:
        tracker.add_application(
            JobApplication(
                company=company,
                role="Project Manager",
                application_date=date.today(),
                priority=priority,
            )
        )

    sorted_applications = tracker.get_applications_sorted_by_priority()

    assert [application.priority for application in sorted_applications] == [
        "High",
        "Medium",
        "Low",
    ]
    assert [application.company for application in tracker.get_applications()] == [
        "Company A",
        "Company B",
        "Company C",
    ]
