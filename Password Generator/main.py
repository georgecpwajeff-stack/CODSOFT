import random
import string
import tkinter as tk
from tkinter import messagebox

# Color Palette (Slate/Tech theme)
BG_COLOR = "#0f172a"          # Main Window Background (Slate 900)
CARD_BG = "#1e293b"           # Main Container Card (Slate 800)
TEXT_MAIN = "#f8fafc"         # Bright white/slate text
TEXT_MUTED = "#94a3b8"        # Gray muted helper text
BORDER_COLOR = "#334155"      # Grid/Divider lines (Slate 700)
ACCENT_BLUE = "#3b82f6"       # Buttons/Selection (Blue 500)
ACCENT_HOVER = "#60a5fa"      # Blue Hover (Blue 400)
SUCCESS_GREEN = "#10b981"     # Emerald Green (Emerald 500)
WARNING_AMBER = "#f59e0b"     # Warning Amber (Amber 500)
DANGER_RED = "#ef4444"        # Red Warning (Red 500)

class PasswordGeneratorApp(tk.Tk):
    """
    Main Tkinter application class for the Password Generator.
    """
    def __init__(self):
        super().__init__()
        self.title("Secure Password Generator")
        self.geometry("450x550")
        self.configure(bg=BG_COLOR)
        self.resizable(False, False)

        # Setup variables
        self.var_length = tk.IntVar(value=12)
        self.var_upper = tk.BooleanVar(value=True)
        self.var_lower = tk.BooleanVar(value=True)
        self.var_numbers = tk.BooleanVar(value=True)
        self.var_special = tk.BooleanVar(value=False)

        self.setup_ui()
        # Generate initial password on startup
        self.generate_password()

    def setup_ui(self):
        # 1. Header Frame
        header = tk.Frame(self, bg=BG_COLOR, pady=15)
        header.pack(fill="x", padx=25)
        
        lbl_title = tk.Label(
            header,
            text="🔑 Password Generator",
            font=("Segoe UI", 20, "bold"),
            bg=BG_COLOR,
            fg=TEXT_MAIN
        )
        lbl_title.pack(anchor="w")
        
        lbl_sub = tk.Label(
            header,
            text="Generate strong, randomized passwords to secure your accounts.",
            font=("Segoe UI", 9),
            bg=BG_COLOR,
            fg=TEXT_MUTED,
            wraplength=400,
            justify="left"
        )
        lbl_sub.pack(anchor="w", pady=(2, 0))

        # 2. Main Control Frame (Card layout)
        card = tk.Frame(
            self,
            bg=CARD_BG,
            highlightbackground=BORDER_COLOR,
            highlightthickness=1,
            padx=20,
            pady=20
        )
        card.pack(fill="both", expand=True, padx=25, pady=(0, 20))

        # Length Input Row
        lbl_len_title = tk.Label(
            card,
            text="Password Length",
            font=("Segoe UI", 11, "bold"),
            bg=CARD_BG,
            fg=TEXT_MAIN
        )
        lbl_len_title.pack(anchor="w")

        # Length slider & value label
        len_frame = tk.Frame(card, bg=CARD_BG)
        len_frame.pack(fill="x", pady=(5, 15))

        self.slider = tk.Scale(
            len_frame,
            from_=6,
            to=32,
            orient="horizontal",
            variable=self.var_length,
            showvalue=False,
            bg=CARD_BG,
            fg=TEXT_MAIN,
            troughcolor=BG_COLOR,
            highlightthickness=0,
            activebackground=ACCENT_BLUE,
            command=lambda val: self.lbl_len_num.configure(text=f"{val} characters")
        )
        self.slider.pack(side="left", fill="x", expand=True, padx=(0, 10))

        self.lbl_len_num = tk.Label(
            len_frame,
            text="12 characters",
            font=("Segoe UI", 10, "bold"),
            bg=CARD_BG,
            fg=ACCENT_BLUE,
            width=12,
            anchor="e"
        )
        self.lbl_len_num.pack(side="right")

        # Checkbox Settings Header
        lbl_chk_title = tk.Label(
            card,
            text="Character Settings",
            font=("Segoe UI", 11, "bold"),
            bg=CARD_BG,
            fg=TEXT_MAIN
        )
        lbl_chk_title.pack(anchor="w", pady=(5, 5))

        # Checkbox Grid
        chk_frame = tk.Frame(card, bg=CARD_BG)
        chk_frame.pack(fill="x", pady=(0, 15))
        chk_frame.columnconfigure(0, weight=1)
        chk_frame.columnconfigure(1, weight=1)

        chk_opts = {
            "selectcolor": BG_COLOR,
            "bg": CARD_BG,
            "fg": TEXT_MAIN,
            "activebackground": CARD_BG,
            "activeforeground": TEXT_MAIN,
            "font": ("Segoe UI", 10),
            "bd": 0,
            "anchor": "w"
        }

        self.chk_upper = tk.Checkbutton(chk_frame, text="Uppercase (A-Z)", variable=self.var_upper, **chk_opts)
        self.chk_upper.grid(row=0, column=0, sticky="w", pady=5)

        self.chk_lower = tk.Checkbutton(chk_frame, text="Lowercase (a-z)", variable=self.var_lower, **chk_opts)
        self.chk_lower.grid(row=0, column=1, sticky="w", pady=5)

        self.chk_num = tk.Checkbutton(chk_frame, text="Numbers (0-9)", variable=self.var_numbers, **chk_opts)
        self.chk_num.grid(row=1, column=0, sticky="w", pady=5)

        self.chk_spec = tk.Checkbutton(chk_frame, text="Special Symbols", variable=self.var_special, **chk_opts)
        self.chk_spec.grid(row=1, column=1, sticky="w", pady=5)

        # Generate Button
        btn_gen = tk.Button(
            card,
            text="Generate Password ⚡",
            font=("Segoe UI", 11, "bold"),
            bg=ACCENT_BLUE,
            fg=TEXT_MAIN,
            activebackground=ACCENT_HOVER,
            activeforeground=TEXT_MAIN,
            bd=0,
            pady=10,
            cursor="hand2",
            command=self.generate_password
        )
        btn_gen.pack(fill="x", pady=(5, 20))

        # Result Display Area
        lbl_res_title = tk.Label(
            card,
            text="Generated Password",
            font=("Segoe UI", 11, "bold"),
            bg=CARD_BG,
            fg=TEXT_MAIN
        )
        lbl_res_title.pack(anchor="w")

        res_frame = tk.Frame(card, bg=BG_COLOR, highlightbackground=BORDER_COLOR, highlightthickness=1)
        res_frame.pack(fill="x", pady=(5, 10))

        self.entry_pass = tk.Entry(
            res_frame,
            font=("Consolas", 14),
            bg=BG_COLOR,
            fg=SUCCESS_GREEN,
            bd=0,
            insertbackground=TEXT_MAIN,
            state="readonly",
            readonlybackground=BG_COLOR
        )
        self.entry_pass.pack(side="left", fill="x", expand=True, padx=12, pady=8)

        self.btn_copy = tk.Button(
            res_frame,
            text="📋 Copy",
            font=("Segoe UI", 9, "bold"),
            bg=CARD_BG,
            fg=TEXT_MAIN,
            activebackground=BORDER_COLOR,
            activeforeground=TEXT_MAIN,
            bd=0,
            padx=12,
            pady=6,
            cursor="hand2",
            command=self.copy_to_clipboard
        )
        self.btn_copy.pack(side="right", padx=5, pady=5)

        # 3. Strength Indicator Row
        self.strength_lbl = tk.Label(
            card,
            text="Password Strength: ...",
            font=("Segoe UI", 9, "bold"),
            bg=CARD_BG,
            fg=TEXT_MUTED
        )
        self.strength_lbl.pack(anchor="w", pady=(5, 2))

        # Visual indicator progress bar frame
        self.strength_bar_bg = tk.Frame(card, height=6, bg=BG_COLOR)
        self.strength_bar_bg.pack(fill="x", pady=(2, 5))
        
        self.strength_bar_fill = tk.Frame(self.strength_bar_bg, height=6, width=0, bg=DANGER_RED)
        self.strength_bar_fill.place(x=0, y=0)

    def generate_password(self):
        length = self.var_length.get()
        use_upper = self.var_upper.get()
        use_lower = self.var_lower.get()
        use_num = self.var_numbers.get()
        use_spec = self.var_special.get()

        # 1. Validation - Ensure at least one category is checked
        if not (use_upper or use_lower or use_num or use_spec):
            messagebox.showwarning(
                "Invalid Selection",
                "You must select at least one character type category!"
            )
            # Default fallback to lower
            self.var_lower.set(True)
            return

        # 2. Strict generation logic to ensure all selected categories are represented
        char_pools = []
        required_chars = []

        if use_upper:
            char_pools.append(string.ascii_uppercase)
            required_chars.append(random.choice(string.ascii_uppercase))
        if use_lower:
            char_pools.append(string.ascii_lowercase)
            required_chars.append(random.choice(string.ascii_lowercase))
        if use_num:
            char_pools.append(string.digits)
            required_chars.append(random.choice(string.digits))
        if use_spec:
            # Safe special characters
            symbols = "!@#$%^&*()-_=+[]{}|;:,.<>?"
            char_pools.append(symbols)
            required_chars.append(random.choice(symbols))

        # Combine all selected character sets
        full_pool = "".join(char_pools)
        
        # Calculate remaining length to fill
        remaining_len = length - len(required_chars)
        
        # Fill remaining slots from combined pool
        filled_chars = [random.choice(full_pool) for _ in range(remaining_len)]
        
        # Combine required and filled, then shuffle to prevent predictable prefix patterns
        password_list = required_chars + filled_chars
        random.shuffle(password_list)
        password = "".join(password_list)

        # Write to read-only entry box
        self.entry_pass.configure(state="normal")
        self.entry_pass.delete(0, tk.END)
        self.entry_pass.insert(0, password)
        self.entry_pass.configure(state="readonly")

        # Evaluate Password Strength
        self.evaluate_strength(password, len(required_chars))

    def evaluate_strength(self, pwd, active_categories):
        length = len(pwd)
        
        # Simple score based on length and categories count
        # Length weight = length, categories weight = count * 3
        score = length + (active_categories * 3)

        if score < 14:
            strength = "Weak"
            color = DANGER_RED
            bar_pct = 0.25
        elif score < 20:
            strength = "Medium"
            color = WARNING_AMBER
            bar_pct = 0.50
        elif score < 26:
            strength = "Strong"
            color = SUCCESS_GREEN
            bar_pct = 0.75
        else:
            strength = "Very Strong ✨"
            color = "#10b981"  # Emerald green
            bar_pct = 1.0

        # Update labels and progress bar
        self.strength_lbl.configure(text=f"Password Strength: {strength}", fg=color)
        
        # Dynamically set width of the internal progress bar frame
        # Card width is around 400px, container padding makes it ~360px.
        total_width = 360
        self.strength_bar_fill.configure(width=int(total_width * bar_pct), bg=color)

    def copy_to_clipboard(self):
        pwd = self.entry_pass.get()
        if pwd:
            self.clipboard_clear()
            self.clipboard_append(pwd)
            
            # Temporary UI feedback
            self.btn_copy.configure(text="✓ Copied!", fg=SUCCESS_GREEN)
            self.after(1500, self.reset_copy_status)

    def reset_copy_status(self):
        # Reset copy button text
        self.btn_copy.configure(text="📋 Copy", fg=TEXT_MAIN)


if __name__ == "__main__":
    app = PasswordGeneratorApp()
    app.mainloop()
