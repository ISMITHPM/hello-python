from datetime import date
from pathlib import Path

from .main import calculate_days_since_application
from .models import JobApplication
from .tracker import JobTracker


def add_application(tracker: JobTracker) -> None:
    company = input("Company: ")
    role = input("Role: ")

    follow_up_input = input("Follow-up date (YYYY-MM-DD, or press Enter to skip): ").strip()

    follow_up_date = None

    if follow_up_input:
        try:
            follow_up_date = date.fromisoformat(follow_up_input)
        except ValueError:
            print("Invalid date. Application not added.")
            return

    application = JobApplication(
        company=company,
        role=role,
        application_date=date.today(),
        follow_up_date=follow_up_date,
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


def update_status(tracker: JobTracker) -> None:
    applications = tracker.get_applications()

    if not applications:
        print("No applications found.")
        return

    list_applications(tracker)

    choice = input("Enter application number: ")

    try:
        number = int(choice)
    except ValueError:
        print("Please enter a valid number.")
        return

    if number < 1 or number > len(applications):
        print("Invalid application number.")
        return

    statuses = ["Applied", "Interview", "Offer", "Rejected"]

    print("\nAvailable statuses:")

    for index, status in enumerate(statuses, start=1):
        print(f"{index}. {status}")

    status_choice = input("Choose a status: ")

    try:
        status_number = int(status_choice)
    except ValueError:
        print("Please enter a valid number.")
        return

    if status_number < 1 or status_number > len(statuses):
        print("Invalid status.")
        return

    tracker.update_status(number, statuses[status_number - 1])

    print("Application status updated.")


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


def run() -> None:
    filename = Path("applications.json")
    tracker = JobTracker(filename)

    while True:
        print("\nJob Search Tracker")
        print("1. Add application")
        print("2. List applications")
        print("3. Update application status")
        print("4. Filter applications")
        print("5. Search applications")
        print("6. Follow-ups due")
        print("7. Exit")

        choice = input("Choose an option: ")

        if choice == "1":
            add_application(tracker)
        elif choice == "2":
            list_applications(tracker)
        elif choice == "3":
            update_status(tracker)
        elif choice == "4":
            filter_applications(tracker)
        elif choice == "5":
            search_applications(tracker)
        elif choice == "6":
            show_follow_ups_due(tracker)
        elif choice == "7":
            print("Goodbye!")
            break
        else:
            print("Invalid option.")


if __name__ == "__main__":
    run()
