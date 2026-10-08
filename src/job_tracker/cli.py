from datetime import date
from pathlib import Path

from .main import calculate_days_since_application
from .models import JobApplication
from .tracker import JobTracker


def get_required_input(prompt: str) -> str | None:
    value = input(prompt).strip()

    if not value:
        print("This field cannot be empty.")
        return None

    return value


def get_application_number(prompt: str, maximum: int) -> int | None:
    value = input(prompt).strip()

    try:
        number = int(value)
    except ValueError:
        print("Please enter a valid number.")
        return None

    if number < 1 or number > maximum:
        print(f"Please enter a number between 1 and {maximum}.")
        return None

    return number


def get_status_choice(statuses: list[str]) -> str | None:
    for index, status in enumerate(statuses, start=1):
        print(f"{index}. {status}")

    value = input("Choose a status: ").strip()

    try:
        number = int(value)
    except ValueError:
        print("Please enter a valid number.")
        return None

    if number < 1 or number > len(statuses):
        print(f"Please enter a number between 1 and {len(statuses)}.")
        return None

    return statuses[number - 1]


def get_priority_choice() -> str | None:
    priorities = ["High", "Medium", "Low"]

    for index, priority in enumerate(priorities, start=1):
        print(f"{index}. {priority}")

    value = input("Choose a priority: ").strip()

    try:
        number = int(value)
    except ValueError:
        print("Please enter a valid number.")
        return None

    if number < 1 or number > len(priorities):
        print(f"Please enter a number between 1 and {len(priorities)}.")
        return None

    return priorities[number - 1]


def add_application(tracker: JobTracker) -> None:
    company = get_required_input("Company: ")

    if company is None:
        return

    role = get_required_input("Role: ")

    if role is None:
        return

    follow_up_input = input("Follow-up date (YYYY-MM-DD, or press Enter to skip): ").strip()

    follow_up_date = None

    if follow_up_input:
        try:
            follow_up_date = date.fromisoformat(follow_up_input)
        except ValueError:
            print("Invalid date. Application not added.")
            return

    notes = input("Notes (optional): ").strip()

    print("Priority:")
    priority = get_priority_choice()

    if priority is None:
        return

    application = JobApplication(
        company=company,
        role=role,
        application_date=date.today(),
        follow_up_date=follow_up_date,
        notes=notes,
        priority=priority,
    )

    tracker.add_application(application)

    print(f"Added application for {role} at {company}.")


def list_applications(tracker: JobTracker) -> None:
    applications = tracker.get_applications()

    if not applications:
        print("No applications found.")
        return

    today = date.today()

    for number, application in enumerate(applications, start=1):
        days = calculate_days_since_application(
            application.application_date,
            today,
        )

        follow_up = (
            application.follow_up_date.isoformat()
            if application.follow_up_date is not None
            else "No follow-up date"
        )

        print(
            f"{number}. {application.company} - "
            f"{application.role} - {application.status} - "
            f"{days} days ago - Follow up: {follow_up}"
        )
        if application.notes:
            print(f"   Notes: {application.notes}")

        print(f"   Priority: {application.priority}")


def update_status(tracker: JobTracker) -> None:
    applications = tracker.get_applications()

    if not applications:
        print("No applications found.")
        return

    list_applications(tracker)

    number = get_application_number(
        "Enter application number: ",
        len(applications),
    )

    if number is None:
        return

    statuses = ["Applied", "Interview", "Offer", "Rejected"]

    print("\nAvailable statuses:")

    status = get_status_choice(statuses)

    if status is None:
        return

    tracker.update_status(number, status)

    print("Application status updated.")


def edit_application(tracker: JobTracker) -> None:
    applications = tracker.get_applications()

    if not applications:
        print("No applications found.")
        return

    list_applications(tracker)

    number = get_application_number(
        "Enter application number to edit: ",
        len(applications),
    )

    if number is None:
        return

    application = applications[number - 1]

    print("\nPress Enter to keep the current value.")

    company = input(f"Company [{application.company}]: ").strip()
    new_company = company if company else application.company

    role = input(f"Role [{application.role}]: ").strip()
    new_role = role if role else application.role

    current_follow_up = (
        application.follow_up_date.isoformat() if application.follow_up_date is not None else "none"
    )

    follow_up_input = input(
        f"Follow-up date [{current_follow_up}] (YYYY-MM-DD, 'none' to clear): "
    ).strip()

    new_follow_up_date = application.follow_up_date

    if follow_up_input:
        if follow_up_input.lower() == "none":
            new_follow_up_date = None
        else:
            try:
                new_follow_up_date = date.fromisoformat(follow_up_input)
            except ValueError:
                print("Invalid date. Application not updated.")
                return

    current_notes = application.notes or "none"
    notes_input = input(f"Notes [{current_notes}] (type 'none' to clear): ").strip()
    new_notes = application.notes
    if notes_input:
        if notes_input.lower() == "none":
            new_notes = ""
        else:
            new_notes = notes_input

    current_priority = application.priority or "Low"
    priority_input = input(f"Priority [{current_priority}] (type High. Medium or Low): ").strip()
    new_priority = application.priority
    if priority_input:
        new_priority = priority_input

    tracker.update_application(
        number,
        new_company,
        new_role,
        new_follow_up_date,
        new_notes,
        new_priority,
    )

    print("Application updated.")


def filter_applications(tracker: JobTracker) -> None:
    statuses = ["Applied", "Interview", "Offer", "Rejected"]

    print("\nFilter by status:")

    for index, status in enumerate(statuses, start=1):
        print(f"{index}. {status}")

    print("5. All")

    choice = input("Choose a status: ")

    if choice == "5":
        list_applications(tracker)
        return

    try:
        status_number = int(choice)
    except ValueError:
        print("Please enter a valid number.")
        return

    if status_number < 1 or status_number > 4:
        print("Invalid status.")
        return

    applications = tracker.get_applications_by_status(statuses[status_number - 1])

    if not applications:
        print("No applications found with that status.")
        return

    today = date.today()

    for number, application in enumerate(applications, start=1):
        days = calculate_days_since_application(
            application.application_date,
            today,
        )

        print(
            f"{number}. {application.company} - "
            f"{application.role} - {application.status} - "
            f"{days} days ago"
        )


def filter_by_priority(tracker: JobTracker) -> None:
    priority = get_priority_choice()

    if priority is None:
        return

    applications = tracker.get_applications_by_priority(priority)

    if not applications:
        print(f"No {priority.lower()}-priority applications found.")
        return

    print(f"\n{priority} Priority Applications")
    print("=" * 40)

    for index, application in enumerate(applications, start=1):
        print(f"{index}. {application.company} - {application.role}")
        print(f"   Status: {application.status}")
        print(f"   Priority: {application.priority}")


def list_applications_by_priority(tracker: JobTracker) -> None:
    applications = tracker.get_applications_sorted_by_priority()

    if not applications:
        print("No applications found.")
        return

    print("\nApplications Sorted by Priority")
    print("=" * 40)

    for index, application in enumerate(applications, start=1):
        print(f"{index}. {application.company} - {application.role}")
        print(f"   Status: {application.status}")
        print(f"   Priority: {application.priority}")


def search_applications(tracker: JobTracker) -> None:
    search_term = input("Search company or role: ").strip()

    if not search_term:
        print("Please enter a search term.")
        return

    applications = tracker.search_applications(search_term)

    if not applications:
        print("No matching applications found.")
        return

    today = date.today()

    for number, application in enumerate(applications, start=1):
        days = calculate_days_since_application(
            application.application_date,
            today,
        )

        print(
            f"{number}. {application.company} - "
            f"{application.role} - {application.status} - "
            f"{days} days ago"
        )


def show_follow_ups_due(tracker: JobTracker) -> None:
    applications = tracker.get_follow_ups_due(date.today())

    if not applications:
        print("No follow-ups are due.")
        return

    print("\nFollow-ups due:")

    today = date.today()

    for number, application in enumerate(applications, start=1):
        days = calculate_days_since_application(
            application.application_date,
            today,
        )

        print(
            f"{number}. {application.company} - "
            f"{application.role} - {application.status} - "
            f"Follow up: {application.follow_up_date} - "
            f"{days} days since application"
        )


def show_dashboard(tracker: JobTracker) -> None:
    summary = tracker.get_dashboard_summary(date.today())

    print("\n========================================")
    print("              DASHBOARD")
    print("========================================")

    if summary["total"] == 0:
        print("\nNo applications found.")
        print("========================================")
        return

    print(f"\nTotal applications:     {summary['total']}")
    print(f"Applied:                {summary['Applied']}")
    print(f"Interview:              {summary['Interview']}")
    print(f"Offer:                  {summary['Offer']}")
    print(f"Rejected:               {summary['Rejected']}")
    print(f"Follow-ups due:         {summary['follow_ups_due']}")

    print("\n========================================")


def run() -> None:
    filename = Path("applications.json")
    tracker = JobTracker(filename)

    while True:
        print("\n========================================")
        print("          JOB SEARCH TRACKER")
        print("========================================")

        print("\nApplications")
        print("  1. Add application")
        print("  2. List applications")
        print("  3. Update application status")
        print("  4. Edit application")
        print("  5. Filter applications")
        print("  6. Search applications")
        print("  7. Filter by priority")
        print("  8. List by priority")

        print("\nFollow-ups")
        print("  9. Follow-ups due")

        print("\nReports")
        print("  10. Dashboard")

        print("\n  0. Exit")

        print("========================================")

        choice = input("Choose an option: ").strip()

        if choice == "1":
            add_application(tracker)
        elif choice == "2":
            list_applications(tracker)
        elif choice == "3":
            update_status(tracker)
        elif choice == "4":
            edit_application(tracker)
        elif choice == "5":
            filter_applications(tracker)
        elif choice == "6":
            search_applications(tracker)
        elif choice == "7":
            filter_by_priority(tracker)
        elif choice == "8":
            list_applications_by_priority(tracker)
        elif choice == "9":
            show_follow_ups_due(tracker)
        elif choice == "10":
            show_dashboard(tracker)
        elif choice == "0":
            print("Goodbye!")
            break
        else:
            print("Invalid option. Please choose 0-10.")


if __name__ == "__main__":
    run()
