# Task 3: Secure Password Generator

A professional slate-themed desktop password manager utility that generates highly randomized, cryptographically robust passwords based on custom criteria.

## Features

- **Adjustable Slider**: Choose password lengths ranging from 6 to 32 characters.
- **Criteria Selection**: Choose character types to include:
  - Uppercase characters (`A-Z`)
  - Lowercase characters (`a-z`)
  - Numeric digits (`0-9`)
  - Special symbols (e.g. `!@#$%^&*()-_=+[]{}|;:,.<>?`)
- **Strict Inclusion Guarantees**: Employs a strict selection algorithm ensuring that at least one character from *each* checked category is present in the final password.
- **Interactive Copy Command**: One-click copying to the system clipboard with green checkmark visual confirmation.
- **Strength Analysis Meter**: Dynamically updates a color-coded strength bar (Weak, Medium, Strong, Very Strong) based on combinations of password length and option parameters.
- **Form Validation**: Warns the user and defaults safely if no categories are chosen.

## How to Run

Navigate to the project folder and execute `main.py` using Python 3:

```bash
python main.py
```

## Libraries Used

- `tkinter`: GUI window and widget frame development.
- `random`: Pseudo-random selection processes.
- `string`: Character database collections.
