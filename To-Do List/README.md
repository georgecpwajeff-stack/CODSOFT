# Task 1: Smart Task Manager (To-Do List)

A modern, clean, and intuitive desktop To-Do List application designed with a sleek dark theme and persistent JSON storage.

## Features

- **Add Tasks**: Prevent empty/blank tasks from being created.
- **Selectable Tasks**: Click list items to select them.
- **Complete Tasks**: Visually toggle task completion status (adds strike-through text, changes icon checkmark status, and dims text).
- **Edit Tasks**: Inline task modification via a clean modal dialog.
- **Delete Tasks**: Remove tasks with safety confirmation dialogs.
- **Clear All**: Reset the entire list with a confirmation dialog.
- **Persistent Storage**: Saves data to a local `tasks.json` database file so task lists carry over between sessions.
- **Scrollable Area**: Dynamically handles long lists of tasks with responsive mouse-wheel and scrollbar support.

## How to Run

Navigate to the project folder and execute `main.py` using Python 3:

```bash
python main.py
```

## Libraries Used

- `tkinter`: Standard GUI framework.
- `json`: To read and write database tasks locally.
- `os`: File paths and directory management.
