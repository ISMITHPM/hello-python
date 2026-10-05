from datetime import date
from pathlib import Path

from .main import calculate_days_since_application
from .models import JobApplication
from .tracker import JobTracker


def add_application(tracker: JobTracker) -> None:
    company = input("Company: ")
    role = input("Role: ")

    application = JobApplication(
        company=company,
        role=role,
        application_date=date.today(),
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

        print(
            f"{number}. {application.company} - "
            f"{application.role} - {application.status} - "
            f"{days} days ago"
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


def run() -> None:
    filename = Path("applications.json")
    tracker = JobTracker(filename)

    while True:
        print("\nJob Search Tracker")
        print("1. Add application")
        print("2. List applications")
        print("3. Update application status")
        print("4. Exit")

        choice = input("Choose an option: ")

        if choice == "1":
            add_application(tracker)
        elif choice == "2":
            list_applications(tracker)
        elif choice == "3":
            update_status(tracker)
        elif choice == "4":
            print("Goodbye!")
            break
        else:
            print("Invalid option.")


if __name__ == "__main__":
    run()
