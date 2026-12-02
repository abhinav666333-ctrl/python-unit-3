"""Command-line interface for the Student Record Management System."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent / "src"))
from student_manager import (  # noqa: E402
    DataStorageError, DuplicateStudentError, StudentManager,
    StudentNotFoundError, StudentError, ValidationError,
)


def ask_int(prompt, minimum=None, maximum=None):
    """Read an integer without terminating the menu on invalid input."""
    while True:
        try:
            value = int(input(prompt).strip())
            if minimum is not None and value < minimum:
                print(f"Enter a value of at least {minimum}.")
                continue
            if maximum is not None and value > maximum:
                print(f"Enter a value no greater than {maximum}.")
                continue
            return value
        except ValueError:
            print("Please enter a whole number.")


def ask_marks(existing=None):
    """Read subject marks as comma-separated Subject=mark pairs."""
    if existing:
        print("Current marks:", ", ".join(f"{s}={m:g}" for s, m in existing.items()))
    print("Enter marks as Subject=mark pairs separated by commas (e.g. Math=85, English=91).")
    print("Press Enter to leave marks unchanged." if existing is not None else "Press Enter for no marks.")
    while True:
        raw = input("Marks: ").strip()
        if not raw and existing is not None:
            return existing
        if not raw:
            return {}
        try:
            marks = {}
            for part in raw.split(","):
                subject, mark = part.split("=", 1)
                marks[subject.strip()] = float(mark.strip())
            # Shared validator also checks the 0-100 boundary.
            StudentManager._validate_record("Check", 18, "Check", marks, 0, 0)
            return marks
        except (ValueError, StudentError) as exc:
            print(f"Invalid marks: {exc}")


def print_student(roll, student):
    """Print a formatted student record using enumerate and sorted."""
    print(f"\nRoll number: {roll}\nName: {student['name']}\nAge: {student['age']}\nClass: {student['class']}")
    if student["marks"]:
        print("Marks:")
        for number, (subject, mark) in enumerate(sorted(student["marks"].items()), start=1):
            print(f"  {number}. {subject}: {mark:g}")
    else:
        print("Marks: none")
    attendance = student["attendance"]
    percentage = StudentManager.calculate_attendance(attendance)
    print(f"Attendance: {attendance['present']}/{attendance['total']} days ({percentage:.1f}%)")


def add_flow(manager):
    roll = input("Roll number: ").strip()
    name = input("Student name: ").strip()
    age = ask_int("Age: ", 3, 120)
    class_name = input("Class or section: ").strip()
    marks = ask_marks()
    total = ask_int("Total attendance days: ", 0)
    present = ask_int("Days present: ", 0, total)
    manager.add_student(roll, name, age, class_name, marks, present, total)
    print("Student added and saved.")


def update_flow(manager):
    roll = input("Roll number to update: ").strip()
    student = manager.search_student(roll)
    print_student(roll, student)
    print("Press Enter to keep the current value.")
    changes = {}
    name = input(f"Name [{student['name']}]: ").strip()
    if name:
        changes["name"] = name
    age_text = input(f"Age [{student['age']}]: ").strip()
    if age_text:
        try:
            changes["age"] = int(age_text)
        except ValueError as exc:
            raise ValidationError("Age must be a whole number.") from exc
    class_name = input(f"Class [{student['class']}]: ").strip()
    if class_name:
        changes["class_name"] = class_name
    changes["marks"] = ask_marks(student["marks"])
    present_text = input(f"Days present [{student['attendance']['present']}]: ").strip()
    total_text = input(f"Total attendance days [{student['attendance']['total']}]: ").strip()
    if present_text:
        try:
            changes["attendance_present"] = int(present_text)
        except ValueError as exc:
            raise ValidationError("Days present must be a whole number.") from exc
    if total_text:
        try:
            changes["attendance_total"] = int(total_text)
        except ValueError as exc:
            raise ValidationError("Total attendance days must be a whole number.") from exc
    manager.update_student(roll, **changes)
    print("Student updated and saved.")


def run_menu(manager):
    """Dispatch menu choices and catch expected errors at the interaction boundary."""
    # Explicit menu loop keeps the program available after invalid choices or record errors.
    while True:
        print("\nSTUDENT RECORD AND ACADEMIC MANAGEMENT SYSTEM")
        print("1. Add student  2. Search student  3. Update student  4. Delete student")
        print("5. Calculate average and grade  6. Generate report card  7. Class summary")
        print("8. List students  9. Save records  0. Exit")
        choice = input("Choose an option: ").strip()
        try:
            if choice == "1":
                add_flow(manager)
            elif choice == "2":
                roll = input("Roll number: ").strip()
                print_student(roll, manager.search_student(roll))
            elif choice == "3":
                update_flow(manager)
            elif choice == "4":
                roll = input("Roll number to delete: ").strip()
                student = manager.search_student(roll)
                confirm = input(f"Delete {student['name']} ({roll})? (yes/no): ").strip().lower()
                if confirm == "yes":
                    manager.delete_student(roll)
                    print("Student deleted and saved.")
                else:
                    print("Delete cancelled.")
            elif choice == "5":
                roll = input("Roll number: ").strip()
                student = manager.search_student(roll)
                average = manager.calculate_average(student["marks"])
                grade = manager.calculate_grade(average)
                print(f"Average: {average:.2f} | Grade: {grade}")
            elif choice == "6":
                roll = input("Roll number: ").strip()
                print(manager.generate_report(roll))
                path = manager.save_report(roll)
                print(f"Report saved to {path}")
            elif choice == "7":
                print(manager.generate_summary())
            elif choice == "8":
                if not manager.records:
                    print("No student records are available.")
                else:
                    for roll, student in manager.list_students():
                        print(f"{roll}: {student['name']} ({student['class']})")
            elif choice == "9":
                manager.save_data()
                print("Records saved.")
            elif choice == "0":
                print("Goodbye. Student records are saved.")
                break
            else:
                print("Invalid menu choice. Enter a number from 0 to 9.")
        except StudentError as exc:
            print(f"Unable to complete request: {exc}")
        except (OSError, ValueError) as exc:
            print(f"Input or file error: {exc}")


def main():
    """Start the application and report data-file problems clearly."""
    try:
        manager = StudentManager()
    except DataStorageError as exc:
        print(f"Could not start the student system: {exc}")
        return
    run_menu(manager)


if __name__ == "__main__":
    main()


