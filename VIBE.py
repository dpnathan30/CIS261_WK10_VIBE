#Nathan MIHNDU
#CIS261
#WK10 VIBE Coding

"""Student Grade Calculator.

This implementation uses Option A: a list of dictionaries.
"""

import os
import sys


DATA_FILE = "student_grades.txt"
FIELD_NAMES = ("name", "id", "test1", "test2", "test3", "average", "grade")


def calculate_average(test1, test2, test3):
    """Return the average of three test scores."""
    return (test1 + test2 + test3) / 3


def calculate_grade(average):
    """Return a letter grade for an average score."""
    if average >= 90:
        return "A"
    if average >= 80:
        return "B"
    if average >= 70:
        return "C"
    if average >= 60:
        return "D"
    return "F"


def load_students(filename=DATA_FILE):
    """Load student records from a pipe-delimited file."""
    students = []

    if not os.path.exists(filename):
        print(f"No saved file found. Starting with an empty list ({filename}).")
        return students

    try:
        with open(filename, "r", encoding="utf-8") as file:
            for line_number, line in enumerate(file, start=1):
                line = line.rstrip("\n\r")
                if not line:
                    continue

                fields = line.split("|")
                if len(fields) != len(FIELD_NAMES):
                    print(
                        f"Warning: skipped malformed record on line {line_number} "
                        f"of {filename}."
                    )
                    continue

                name, student_id, test1, test2, test3, average, grade = fields
                try:
                    scores = tuple(float(score) for score in (test1, test2, test3))
                    saved_average = float(average)
                except ValueError:
                    print(
                        f"Warning: skipped invalid numeric data on line "
                        f"{line_number} of {filename}."
                    )
                    continue

                calculated_average = calculate_average(*scores)
                if abs(calculated_average - saved_average) > 0.005:
                    print(
                        f"Warning: corrected average on line {line_number} "
                        f"of {filename}."
                    )

                calculated_grade = calculate_grade(calculated_average)
                if grade != calculated_grade:
                    print(
                        f"Warning: corrected grade on line {line_number} "
                        f"of {filename}."
                    )

                students.append(
                    {
                        "name": name,
                        "id": student_id,
                        "test1": scores[0],
                        "test2": scores[1],
                        "test3": scores[2],
                        "average": calculated_average,
                        "grade": calculated_grade,
                    }
                )
    except OSError as error:
        print(f"Error loading {filename}: {error}")

    print(f"Loaded {len(students)} student record(s) from {filename}.")
    return students


def save_students(students, filename=DATA_FILE):
    """Save student records to a pipe-delimited file."""
    try:
        with open(filename, "w", encoding="utf-8") as file:
            for student in students:
                values = (
                    student["name"],
                    student["id"],
                    f'{student["test1"]:.2f}',
                    f'{student["test2"]:.2f}',
                    f'{student["test3"]:.2f}',
                    f'{student["average"]:.2f}',
                    student["grade"],
                )
                file.write("|".join(values) + "\n")
    except OSError as error:
        print(f"Error saving {filename}: {error}")
        return False

    print(f"Saved {len(students)} student record(s) to {filename}.")
    return True


def prompt_score(prompt):
    """Prompt until a valid test score from 0 through 100 is entered."""
    while True:
        try:
            score = float(input(prompt))
        except ValueError:
            print("Invalid score. Please enter a number from 0 to 100.")
            continue

        if 0 <= score <= 100:
            return score
        print("Invalid score. Please enter a number from 0 to 100.")


def add_student(students):
    """Prompt for and add a new student record."""
    name = input("Student name: ").strip()
    if not name:
        print("Student name cannot be empty.")
        return

    student_id = input("Student ID: ").strip()
    if not student_id:
        print("Student ID cannot be empty.")
        return

    test1 = prompt_score("Test 1 score: ")
    test2 = prompt_score("Test 2 score: ")
    test3 = prompt_score("Test 3 score: ")
    average = calculate_average(test1, test2, test3)

    students.append(
        {
            "name": name,
            "id": student_id,
            "test1": test1,
            "test2": test2,
            "test3": test3,
            "average": average,
            "grade": calculate_grade(average),
        }
    )
    print(f"Added {name} (ID: {student_id}).")


def display_students(students):
    """Display all students in a formatted table."""
    if not students:
        print("No student records to display.")
        return

    print(
        f"{'Name':<20} {'ID':<12} {'Test 1':>8} {'Test 2':>8} "
        f"{'Test 3':>8} {'Average':>9} {'Grade':>6}"
    )
    print("-" * 77)
    for student in students:
        print(
            f"{student['name']:<20} {student['id']:<12} "
            f"{student['test1']:>8.2f} {student['test2']:>8.2f} "
            f"{student['test3']:>8.2f} {student['average']:>9.2f} "
            f"{student['grade']:>6}"
        )


def display_statistics(students):
    """Display highest, lowest, and class averages."""
    if not students:
        print("No student records available for statistics.")
        return

    averages = [student["average"] for student in students]
    highest = max(averages)
    lowest = min(averages)
    class_average = sum(averages) / len(averages)

    print(f"Highest average: {highest:.2f}")
    print(f"Lowest average:  {lowest:.2f}")
    print(f"Class average:   {class_average:.2f}")


def search_student(students):
    """Search for students by name, ignoring case."""
    search_term = input("Enter student name to search: ").strip().casefold()
    if not search_term:
        print("Search name cannot be empty.")
        return

    matches = [
        student
        for student in students
        if search_term in student["name"].casefold()
    ]
    if not matches:
        print(f"No student found matching '{search_term}'.")
        return

    print(f"Found {len(matches)} matching student(s):")
    display_students(matches)


def read_menu_choice():
    """Read a menu choice, with ESC support in interactive terminals."""
    if not sys.stdin.isatty():
        return input("Choose an option: ").strip()

    try:
        import termios
        import tty
    except ImportError:
        return input("Choose an option: ").strip()

    try:
        fd = sys.stdin.fileno()
        old_settings = termios.tcgetattr(fd)
        try:
            tty.setraw(fd)
            character = sys.stdin.read(1)
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
        if character == "\x1b":
            return "ESC"
        return character
    except (OSError, termios.error):
        return input("Choose an option: ").strip()


def print_menu():
    """Display the main menu."""
    print("\nStudent Grade Calculator")
    print("1. Add a student")
    print("2. Display all students")
    print("3. Display class statistics")
    print("4. Search for a student")
    print("5. Save students")
    print("ESC. Exit")


def main():
    """Run the Student Grade Calculator."""
    students = load_students()

    while True:
        print_menu()
        choice = read_menu_choice()
        print()

        if choice in ("ESC", "esc", "q", "Q"):
            save_students(students)
            print("Goodbye.")
            break
        if choice == "1":
            add_student(students)
        elif choice == "2":
            display_students(students)
        elif choice == "3":
            display_statistics(students)
        elif choice == "4":
            search_student(students)
        elif choice == "5":
            save_students(students)
        else:
            print("Invalid option. Please choose 1-5 or press ESC.")


if __name__ == "__main__":
    main()