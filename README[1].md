# Student Record and Academic Management System

A modular Python 3 command-line application for registering students, maintaining marks and attendance, saving records between runs, and generating report cards.

## Run

From this project folder, run:

```sh
python main.py
```

Python 3.9 or later is recommended. The application uses only the Python standard library. Records are stored in `data/students.json`; generated report cards are saved in `reports/`.

## Features

- Add, search, update, and delete student records
- Validate ages, marks, attendance, and menu choices
- Calculate subject average and letter grade
- Track attendance percentages
- Generate and save individual report cards
- Show a class summary and list registered students
- Save changes immediately using an atomic JSON file replacement
- Handle missing records, duplicate roll numbers, invalid values, and file errors without crashing the menu

## Record entry

For marks, enter comma-separated subject and score pairs, for example `Mathematics=85, English=91`. Marks must be between 0 and 100. Attendance days present cannot exceed total attendance days.

## Run the automated checks

```sh
python -m unittest discover -s tests -v
```

See `docs/` for functional design, algorithms, flowcharts, pseudocode, function documentation, exception handling, and the test plan/results.
