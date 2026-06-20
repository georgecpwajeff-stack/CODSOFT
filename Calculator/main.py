import tkinter as tk
from tkinter import messagebox

# Color Palette (Premium Dark/Minimalist style)
BG_COLOR = "#17171c"          # Screen/Main background
DISPLAY_BG = "#17171c"        # Display background
TEXT_MAIN = "#ffffff"         # Main digit text
TEXT_MUTED = "#8e8e93"        # Expression history text
BTN_NUM_BG = "#2c2c2c"        # Number button background
BTN_NUM_HOVER = "#3e3e3f"     # Number button hover
BTN_OP_BG = "#ff9f0a"         # Operator background (Orange)
BTN_OP_HOVER = "#ffb340"      # Operator hover
BTN_CLEAR_BG = "#ff453a"      # Clear button background (Red)
BTN_CLEAR_HOVER = "#ff6b61"   # Clear button hover
BTN_EQUAL_BG = "#30d158"      # Equal button background (Green)
BTN_EQUAL_HOVER = "#54d874"   # Equal button hover

class CalculatorApp(tk.Tk):
    """
    Main Tkinter application class for the modern grid calculator.
    """
    def __init__(self):
        super().__init__()
        self.title("Smart Calculator")
        self.geometry("380x520")
        self.configure(bg=BG_COLOR)
        self.resizable(False, False)

        # Calculation State
        self.expression = ""       # Full math expression history
        self.current_input = "0"   # Active number input
        self.is_result = False     # Flag indicating if current input is a final result

        self.setup_ui()
        self.bind_keys()
        self.update_display()

    def setup_ui(self):
        # 1. Display Container (Header)
        display_frame = tk.Frame(self, bg=DISPLAY_BG, pady=20, padx=20)
        display_frame.pack(fill="x")

        # Upper label for expression history (e.g. "12 + 5 x")
        self.history_lbl = tk.Label(
            display_frame,
            text="",
            font=("Segoe UI", 12),
            bg=DISPLAY_BG,
            fg=TEXT_MUTED,
            anchor="e",
            justify="right"
        )
        self.history_lbl.pack(fill="x", pady=(0, 5))

        # Main label for current number or result (e.g. "17")
        self.result_lbl = tk.Label(
            display_frame,
            text="0",
            font=("Segoe UI", 36, "bold"),
            bg=DISPLAY_BG,
            fg=TEXT_MAIN,
            anchor="e",
            justify="right"
        )
        self.result_lbl.pack(fill="x")

        # Divider line
        divider = tk.Frame(self, height=1, bg="#2c2c2e")
        divider.pack(fill="x", padx=20, pady=(0, 15))

        # 2. Button Pad Container
        pad_frame = tk.Frame(self, bg=BG_COLOR)
        pad_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))

        # Configure weights for the grid to make it responsive
        for r in range(5):
            pad_frame.rowconfigure(r, weight=1)
        for c in range(4):
            pad_frame.columnconfigure(c, weight=1)

        # Button Layout Specifications: (text, row, col, columnspan, type)
        buttons = [
            ("7", 0, 0, 1, "num"), ("8", 0, 1, 1, "num"), ("9", 0, 2, 1, "num"), ("/", 0, 3, 1, "op"),
            ("4", 1, 0, 1, "num"), ("5", 1, 1, 1, "num"), ("6", 1, 2, 1, "num"), ("*", 1, 3, 1, "op"),
            ("1", 2, 0, 1, "num"), ("2", 2, 1, 1, "num"), ("3", 2, 2, 1, "num"), ("-", 2, 3, 1, "op"),
            ("0", 3, 0, 1, "num"), (".", 3, 1, 1, "num"), ("=", 3, 2, 1, "eq"),  ("+", 3, 3, 1, "op"),
            ("C", 4, 0, 4, "clear") # Clear button spanning all columns
        ]

        self.btn_objects = {}

        for text, r, c, span, btn_type in buttons:
            # Set color options based on type
            if btn_type == "num":
                bg = BTN_NUM_BG
                fg = TEXT_MAIN
                hover_bg = BTN_NUM_HOVER
            elif btn_type == "op":
                bg = BTN_OP_BG
                fg = TEXT_MAIN
                hover_bg = BTN_OP_HOVER
            elif btn_type == "eq":
                bg = BTN_EQUAL_BG
                fg = "#000000"
                hover_bg = BTN_EQUAL_HOVER
            else:  # clear
                bg = BTN_CLEAR_BG
                fg = TEXT_MAIN
                hover_bg = BTN_CLEAR_HOVER

            btn = tk.Button(
                pad_frame,
                text=text,
                font=("Segoe UI", 16, "bold"),
                bg=bg,
                fg=fg,
                activebackground=hover_bg,
                activeforeground=fg,
                bd=0,
                cursor="hand2",
                command=lambda val=text: self.on_button_click(val)
            )
            # Grid placement with slight gap padding
            btn.grid(row=r, column=c, columnspan=span, sticky="nsew", padx=4, pady=4)
            
            # Hover effect binds
            btn.bind("<Enter>", lambda event, b=btn, h=hover_bg: b.configure(bg=h))
            btn.bind("<Leave>", lambda event, b=btn, orig=bg: b.configure(bg=orig))
            
            self.btn_objects[text] = btn

    def bind_keys(self):
        """
        Binds physical keyboard entries to the calculator functions.
        """
        self.bind("<Key>", self.on_key_press)

    def update_display(self):
        """
        Refreshes GUI labels with the current state of expression and input.
        """
        # Format expression string for visual clarity (replace * and / with multiplication/division signs)
        display_exp = self.expression.replace("*", " × ").replace("/", " ÷ ")
        self.history_lbl.configure(text=display_exp)
        
        # Limit result character display size to avoid running off screen
        text_to_show = self.current_input
        if len(text_to_show) > 12:
            # Switch to exponential notation if too long
            try:
                val = float(text_to_show)
                text_to_show = f"{val:.5e}"
            except ValueError:
                text_to_show = text_to_show[:12]

        self.result_lbl.configure(text=text_to_show)

    def on_button_click(self, value):
        """
        Process interactions from screen buttons.
        """
        # 1. Clear Button
        if value == "C":
            self.expression = ""
            self.current_input = "0"
            self.is_result = False

        # 2. Number Buttons (0-9)
        elif value.isdigit():
            if self.current_input == "0" or self.is_result:
                self.current_input = value
                self.is_result = False
            else:
                self.current_input += value

        # 3. Decimal Point
        elif value == ".":
            if self.is_result:
                self.current_input = "0."
                self.is_result = False
            elif "." not in self.current_input:
                self.current_input += "."

        # 4. Operators (+, -, *, /)
        elif value in ["+", "-", "*", "/"]:
            # If there's a result, we can chain operations
            if self.is_result:
                self.expression = f"{self.current_input} {value}"
                self.current_input = ""
                self.is_result = False
            else:
                # If there's active current input, push it and the operator
                if self.current_input:
                    self.expression += f" {self.current_input} {value}"
                    self.current_input = ""
                # If no current input, change the last operator
                elif self.expression:
                    # Remove last operator and trailing space, then append new one
                    parts = self.expression.strip().split()
                    if parts and parts[-1] in ["+", "-", "*", "/"]:
                        parts[-1] = value
                        self.expression = " ".join(parts) + " "

        # 5. Equals Button (=)
        elif value == "=":
            if not self.current_input and not self.expression:
                return

            # Combine everything to evaluate
            full_stmt = self.expression
            if self.current_input:
                full_stmt += f" {self.current_input}"

            full_stmt = full_stmt.strip()
            
            # Prevent double evaluation if equals is pressed repeatedly
            if not full_stmt or (len(full_stmt.split()) < 3):
                return

            try:
                # Perform calculation safely
                # Replace math division signs or clean spaces
                # Note: eval is safe here because we only construct strings from internal digits and operators.
                result = eval(full_stmt)
                
                # Check for float formatting (.0)
                if isinstance(result, float) and result.is_integer():
                    result = int(result)

                # Set result display
                self.expression = f"{full_stmt} ="
                self.current_input = str(result)
                self.is_result = True

            except ZeroDivisionError:
                messagebox.showerror("Math Error", "Division by zero is not defined.")
                self.expression = ""
                self.current_input = "Error"
                self.is_result = True
            except Exception:
                messagebox.showerror("Error", "Invalid expression.")
                self.expression = ""
                self.current_input = "Error"
                self.is_result = True

        self.update_display()

    def on_key_press(self, event):
        """
        Redirects keyboard events to button handler.
        """
        char = event.char
        # Match standard keyboard inputs
        if char.isdigit() or char in ["+", "-", "*", "/", ".", "="]:
            self.on_button_click(char)
        elif char == "\r": # Enter Key
            self.on_button_click("=")
        elif char.lower() == "c" or event.keysym == "Escape":
            self.on_button_click("C")
        elif event.keysym == "BackSpace":
            # Extra premium backspace logic
            if not self.is_result and len(self.current_input) > 0:
                self.current_input = self.current_input[:-1]
                if not self.current_input or self.current_input == "-":
                    self.current_input = "0"
                self.update_display()


if __name__ == "__main__":
    app = CalculatorApp()
    app.mainloop()
