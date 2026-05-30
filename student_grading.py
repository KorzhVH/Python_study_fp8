"""Console application for working with student grades."""

from pathlib import Path

DATA_FILE = Path(__file__).with_name("grades.txt")
MIN_GRADE = 1
MAX_GRADE = 5


# Load students from: Name; grade; grade; grade
# Invalid rows are skipped instead of stopping the application.
def load_students(filename):
    students = {}
    expected_test_count = None

    try:
        with filename.open("r", encoding="utf-8") as file:
            for line_number, line in enumerate(file, start=1):
                parts = [part.strip() for part in line.split(";")]
                if len(parts) < 2 or not parts[0]:
                    print(f"Skipping invalid line {line_number}.")
                    continue

                try:
                    grades = [int(grade) for grade in parts[1:]]
                except ValueError:
                    print(f"Skipping line {line_number}: grades must be numbers.")
                    continue

                if any(grade < MIN_GRADE or grade > MAX_GRADE for grade in grades):
                    print(f"Skipping line {line_number}: grades must be 1-5.")
                    continue

                if expected_test_count is None:
                    expected_test_count = len(grades)
                if len(grades) != expected_test_count:
                    print(f"Skipping line {line_number}: wrong number of grades.")
                    continue

                students[parts[0]] = grades
    except FileNotFoundError:
        print(f"File '{filename.name}' was not found.")

    return students


# Save the updated dictionary back to the same text file.
def save_students(filename, students):
    with filename.open("w", encoding="utf-8") as file:
        for name, grades in students.items():
            grades_text = "; ".join(str(grade) for grade in grades)
            file.write(f"{name}; {grades_text}\n")


def calculate_average(grades):
    if not grades:
        return None
    return sum(grades) / len(grades)


def format_average(grades):
    average = calculate_average(grades)
    return "no grades" if average is None else f"{average:.2f}"


# Ask for a number until the input is valid.
def ask_number(prompt, minimum, maximum):
    while True:
        try:
            number = int(input(prompt))
            if minimum <= number <= maximum:
                return number
            print(f"Enter a number from {minimum} to {maximum}.")
        except ValueError:
            print("Enter a whole number.")


def show_all_students(students):
    print("\n--- Whole grading ---")
    for name, grades in students.items():
        grades_text = ", ".join(str(grade) for grade in grades)
        print(f"{name}: {grades_text} | average: {format_average(grades)}")


def find_student(students):
    searched_name = input("Enter student name: ").strip().lower()
    for name, grades in students.items():
        if name.lower() == searched_name:
            print(f"{name}: {', '.join(str(grade) for grade in grades)}")
            print(f"Average: {format_average(grades)}")
            return
    print("Student not found.")


def show_best_and_worst(students):
    students_with_grades = []
    for name, grades in students.items():
        average = calculate_average(grades)
        if average is not None:
            students_with_grades.append((name, average))

    if not students_with_grades:
        print("There are no grades to compare.")
        return

    best = min(students_with_grades, key=lambda student: student[1])
    worst = max(students_with_grades, key=lambda student: student[1])
    print(f"Best student: {best[0]} ({best[1]:.2f})")
    print(f"Worst student: {worst[0]} ({worst[1]:.2f})")


def show_students_better_than(students):
    grade = ask_number("Enter a grade (1-5): ", MIN_GRADE, MAX_GRADE)
    found_student = False
    print("Students with a better average:")

    for name, grades in students.items():
        average = calculate_average(grades)
        if average is not None and average < grade:
            print(f"- {name} ({average:.2f})")
            found_student = True

    if not found_student:
        print("No student has a better average.")


def show_class_average(students):
    all_grades = []
    for grades in students.values():
        all_grades.extend(grades)
    print(f"Class average across all tests: {format_average(all_grades)}")


def show_test_average(students):
    test_count = len(next(iter(students.values())))
    test_number = ask_number(f"Enter test number (1-{test_count}): ", 1, test_count)
    grades = [student_grades[test_number - 1] for student_grades in students.values()]
    print(f"Average for test {test_number}: {format_average(grades)}")


# Bonus: add a new test and save it for the next program run.
def add_new_test(students):
    print("\nEnter a grade for each student:")
    for name in students:
        grade = ask_number(f"{name} (1-5): ", MIN_GRADE, MAX_GRADE)
        students[name].append(grade)
    save_students(DATA_FILE, students)
    print("New test saved to grades.txt.")


# Bonus: show a sorted copy without changing the file order.
def show_sorted_students(students):
    sorted_students = sorted(students.items(), key=lambda item: calculate_average(item[1]))
    print("\n--- Students sorted from best to worst ---")
    for name, grades in sorted_students:
        print(f"{name}: average {format_average(grades)}")


def show_menu():
    print("""
--- Student Grading Menu ---
1. View the whole grading
2. Find one student
3. Find the best and worst student
4. Show students with a better average than a grade
5. Calculate the whole-class average
6. Calculate the average for one test
7. Add a new test (bonus)
8. Sort students from best to worst (bonus)
0. Exit
""")


def main():
    students = load_students(DATA_FILE)
    if not students:
        print("No student data could be loaded.")
        return

    actions = {"1": show_all_students, "2": find_student,
               "3": show_best_and_worst, "4": show_students_better_than,
               "5": show_class_average, "6": show_test_average,
               "7": add_new_test, "8": show_sorted_students}

    while True:  # Keep showing the menu until the user exits.
        show_menu()
        choice = input("Choose an option: ").strip()
        if choice == "0":
            print("Goodbye!")
            break
        if choice in actions:
            actions[choice](students)
        else:
            print("Invalid choice. Enter a number from the menu.")


if __name__ == "__main__":
    main()
