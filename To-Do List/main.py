import os
import json
import tkinter as tk
from tkinter import messagebox, simpledialog

# Color Palette (Catppuccin Mocha theme inspired)
BG_COLOR = "#1e1e2e"          # Main background
CARD_BG = "#252538"           # Cards and frames
TEXT_COLOR = "#cdd6f4"        # Regular text
MUTED_TEXT = "#6c7086"        # Disabled/completed task text
ACCENT_COLOR = "#cba6f7"      # Mauve (accent buttons)
ACCENT_TEXT = "#11111b"       # Contrast text for accent buttons
SELECT_BG = "#44475a"         # Selected task background
BORDER_COLOR = "#313244"      # Subtle divider borders
DANGER_COLOR = "#f38ba8"      # Rose/Red for delete operations
SUCCESS_COLOR = "#a6e3a1"     # Green for complete status

class ScrollableFrame(tk.Frame):
    """
    A custom scrollable frame wrapper using Canvas and Scrollbar.
    Enables dynamic task lists to scroll vertically.
    """
    def __init__(self, container, *args, **kwargs):
        super().__init__(container, *args, **kwargs)
        self.canvas = tk.Canvas(self, bg=BG_COLOR, borderwidth=0, highlightthickness=0)
        self.scrollbar = tk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = tk.Frame(self.canvas, bg=BG_COLOR)

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(
                scrollregion=self.canvas.bbox("all")
            )
        )

        self.canvas_frame_id = self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        
        # Ensure scrollable frame fills canvas width on resize
        self.canvas.bind('<Configure>', self._on_canvas_configure)
        
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")
        
        # Bind mouse wheel to canvas scroll
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)

    def _on_canvas_configure(self, event):
        self.canvas.itemconfig(self.canvas_frame_id, width=event.width)

    def _on_mousewheel(self, event):
        # Only scroll if canvas is visible and needs scrolling
        if self.canvas.winfo_exists():
            self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")


class TaskRow(tk.Frame):
    """
    Visual component representing a single task in the list.
    """
    def __init__(self, parent, task_data, on_click_callback, **kwargs):
        super().__init__(parent, bg=CARD_BG, highlightbackground=BORDER_COLOR, highlightthickness=1, pady=8, padx=12, **kwargs)
        self.task_data = task_data
        self.on_click_callback = on_click_callback
        self.selected = False

        # Custom completion indicator
        self.indicator_var = tk.StringVar(value="[ ✓ ]" if task_data["completed"] else "[   ]")
        self.indicator_lbl = tk.Label(
            self, 
            textvariable=self.indicator_var, 
            font=("Segoe UI", 11, "bold"), 
            bg=CARD_BG, 
            fg=SUCCESS_COLOR if task_data["completed"] else MUTED_TEXT
        )
        self.indicator_lbl.pack(side="left", padx=(0, 10))

        # Task Text Label
        font_style = ("Segoe UI", 11, "overstrike" if task_data["completed"] else "normal")
        text_fg = MUTED_TEXT if task_data["completed"] else TEXT_COLOR
        
        self.text_lbl = tk.Label(
            self, 
            text=task_data["title"], 
            font=font_style, 
            bg=CARD_BG, 
            fg=text_fg, 
            anchor="w",
            justify="left",
            wraplength=380
        )
        self.text_lbl.pack(side="left", fill="x", expand=True)

        # Bind click event to all elements for selection behavior
        self.bind("<Button-1>", self._on_clicked)
        self.text_lbl.bind("<Button-1>", self._on_clicked)
        self.indicator_lbl.bind("<Button-1>", self._on_clicked)

    def set_selection(self, selected):
        self.selected = selected
        bg = SELECT_BG if selected else CARD_BG
        self.configure(bg=bg)
        self.text_lbl.configure(bg=bg)
        self.indicator_lbl.configure(bg=bg)

    def update_task_ui(self, task_data):
        self.task_data = task_data
        self.indicator_var.set("[ ✓ ]" if task_data["completed"] else "[   ]")
        self.indicator_lbl.configure(fg=SUCCESS_COLOR if task_data["completed"] else MUTED_TEXT)
        
        font_style = ("Segoe UI", 11, "overstrike" if task_data["completed"] else "normal")
        text_fg = MUTED_TEXT if task_data["completed"] else TEXT_COLOR
        self.text_lbl.configure(text=task_data["title"], font=font_style, fg=text_fg)

    def _on_clicked(self, event):
        self.on_click_callback(self)


class ToDoApp(tk.Tk):
    """
    Main Tkinter application class for the To-Do List.
    """
    def __init__(self):
        super().__init__()
        self.title("Smart Task Manager")
        self.geometry("520x650")
        self.configure(bg=BG_COLOR)
        self.resizable(False, False)

        # Database File Path
        self.db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tasks.json")
        self.tasks = self.load_tasks()
        
        self.selected_row = None
        self.task_rows = {}  # Map task ID -> TaskRow instance

        self.setup_ui()
        self.refresh_task_list()

    def setup_ui(self):
        # 1. Header Frame
        header_frame = tk.Frame(self, bg=BG_COLOR, pady=15)
        header_frame.pack(fill="x", padx=20)

        title_lbl = tk.Label(
            header_frame, 
            text="✨ Task Manager", 
            font=("Segoe UI", 22, "bold"), 
            bg=BG_COLOR, 
            fg=TEXT_COLOR
        )
        title_lbl.pack(anchor="w")
        
        sub_lbl = tk.Label(
            header_frame, 
            text="Stay organized and track your daily goals.", 
            font=("Segoe UI", 9), 
            bg=BG_COLOR, 
            fg=MUTED_TEXT
        )
        sub_lbl.pack(anchor="w", pady=(2, 0))

        # 2. Input Frame (Add Task)
        input_frame = tk.Frame(self, bg=CARD_BG, highlightbackground=BORDER_COLOR, highlightthickness=1)
        input_frame.configure(padx=10, pady=10)
        input_frame.pack(fill="x", padx=20, pady=(0, 15))

        self.task_entry = tk.Entry(
            input_frame, 
            font=("Segoe UI", 11), 
            bg=BG_COLOR, 
            fg=TEXT_COLOR, 
            insertbackground=TEXT_COLOR,
            bd=0,
            highlightthickness=1,
            highlightbackground=BORDER_COLOR,
            highlightcolor=ACCENT_COLOR
        )
        self.task_entry.pack(side="left", fill="x", expand=True, padx=(0, 10), ipady=6)
        
        # Add Placeholder text functionality
        self.task_entry.insert(0, "Enter a new task...")
        self.task_entry.configure(fg=MUTED_TEXT)
        self.task_entry.bind("<FocusIn>", self._clear_placeholder)
        self.task_entry.bind("<FocusOut>", self._add_placeholder)
        self.task_entry.bind("<Return>", lambda event: self.add_task())

        add_btn = tk.Button(
            input_frame, 
            text="Add Task", 
            font=("Segoe UI", 10, "bold"), 
            bg=ACCENT_COLOR, 
            fg=ACCENT_TEXT, 
            activebackground="#d8b4fe",
            activeforeground=ACCENT_TEXT,
            bd=0, 
            padx=15, 
            pady=6,
            cursor="hand2",
            command=self.add_task
        )
        add_btn.pack(side="right")

        # 3. Task List Area (Scrollable Frame)
        self.list_container = ScrollableFrame(self)
        self.list_container.pack(fill="both", expand=True, padx=20, pady=(0, 15))
        
        # 4. Action Buttons Frame
        actions_frame = tk.Frame(self, bg=BG_COLOR, pady=10)
        actions_frame.pack(fill="x", padx=20, pady=(0, 10))

        btn_font = ("Segoe UI", 9, "bold")

        # Edit Button
        self.edit_btn = tk.Button(
            actions_frame, text="✏️ Edit", font=btn_font, bg=CARD_BG, fg=TEXT_COLOR,
            activebackground=SELECT_BG, activeforeground=TEXT_COLOR, bd=0, padx=12, pady=8,
            cursor="hand2", command=self.edit_task
        )
        self.edit_btn.pack(side="left", expand=True, fill="x", padx=(0, 5))

        # Complete Button
        self.complete_btn = tk.Button(
            actions_frame, text="✓ Complete", font=btn_font, bg=CARD_BG, fg=SUCCESS_COLOR,
            activebackground=SELECT_BG, activeforeground=SUCCESS_COLOR, bd=0, padx=12, pady=8,
            cursor="hand2", command=self.toggle_complete
        )
        self.complete_btn.pack(side="left", expand=True, fill="x", padx=5)

        # Delete Button
        self.delete_btn = tk.Button(
            actions_frame, text="🗑️ Delete", font=btn_font, bg=CARD_BG, fg=DANGER_COLOR,
            activebackground=SELECT_BG, activeforeground=DANGER_COLOR, bd=0, padx=12, pady=8,
            cursor="hand2", command=self.delete_task
        )
        self.delete_btn.pack(side="left", expand=True, fill="x", padx=5)

        # Clear All Button
        self.clear_btn = tk.Button(
            actions_frame, text="💥 Clear All", font=btn_font, bg=CARD_BG, fg=DANGER_COLOR,
            activebackground=SELECT_BG, activeforeground=DANGER_COLOR, bd=0, padx=12, pady=8,
            cursor="hand2", command=self.clear_all
        )
        self.clear_btn.pack(side="left", expand=True, fill="x", padx=(5, 0))

    # Placeholder handlers
    def _clear_placeholder(self, event):
        if self.task_entry.get() == "Enter a new task...":
            self.task_entry.delete(0, tk.END)
            self.task_entry.configure(fg=TEXT_COLOR)

    def _add_placeholder(self, event):
        if not self.task_entry.get().strip():
            self.task_entry.insert(0, "Enter a new task...")
            self.task_entry.configure(fg=MUTED_TEXT)

    # Core Logic & Persistence
    def load_tasks(self):
        if os.path.exists(self.db_path):
            try:
                with open(self.db_path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception as e:
                messagebox.showerror("Error", f"Could not load tasks: {e}")
                return []
        return []

    def save_tasks(self):
        try:
            with open(self.db_path, "w", encoding="utf-8") as f:
                json.dump(self.tasks, f, indent=4, ensure_ascii=False)
        except Exception as e:
            messagebox.showerror("Error", f"Could not save tasks: {e}")

    def refresh_task_list(self):
        # Clear existing rows in the UI
        for widget in self.list_container.scrollable_frame.winfo_children():
            widget.destroy()
        
        self.task_rows.clear()
        self.selected_row = None

        if not self.tasks:
            # Display Empty State Message
            empty_lbl = tk.Label(
                self.list_container.scrollable_frame,
                text="🎉 All tasks completed!\nAdd a new task to get started.",
                font=("Segoe UI", 11, "italic"),
                bg=BG_COLOR,
                fg=MUTED_TEXT,
                pady=40,
                justify="center"
            )
            empty_lbl.pack(fill="x", expand=True)
            return

        # Render each task
        for task in self.tasks:
            row = TaskRow(
                self.list_container.scrollable_frame, 
                task_data=task, 
                on_click_callback=self.select_row
            )
            row.pack(fill="x", pady=4, padx=5)
            self.task_rows[task["id"]] = row

    def select_row(self, clicked_row):
        # Deselect old selection
        if self.selected_row:
            self.selected_row.set_selection(False)
        
        # If user clicked the same already-selected row, deselect it
        if self.selected_row == clicked_row:
            self.selected_row = None
        else:
            self.selected_row = clicked_row
            self.selected_row.set_selection(True)

    def add_task(self):
        task_text = self.task_entry.get().strip()
        if not task_text or task_text == "Enter a new task...":
            messagebox.showwarning("Empty Task", "Please enter some task text first!")
            return

        # Create new task object
        new_id = max([t["id"] for t in self.tasks], default=0) + 1
        new_task = {
            "id": new_id,
            "title": task_text,
            "completed": False
        }
        
        self.tasks.append(new_task)
        self.save_tasks()
        
        # Clear Entry
        self.task_entry.delete(0, tk.END)
        self._add_placeholder(None)
        
        self.refresh_task_list()
        # Focus back on entry
        self.task_entry.focus()

    def edit_task(self):
        if not self.selected_row:
            messagebox.showinfo("Selection Required", "Please select a task from the list to edit.")
            return

        current_task = self.selected_row.task_data
        
        # Pop-up dialog to request new text
        new_text = simpledialog.askstring(
            "Edit Task", 
            "Modify the task content:", 
            initialvalue=current_task["title"],
            parent=self
        )

        if new_text is not None:
            new_text = new_text.strip()
            if not new_text:
                messagebox.showwarning("Empty Task", "Task description cannot be empty.")
                return
            
            # Update data
            for task in self.tasks:
                if task["id"] == current_task["id"]:
                    task["title"] = new_text
                    break
            
            self.save_tasks()
            self.selected_row.update_task_ui(current_task)

    def toggle_complete(self):
        if not self.selected_row:
            messagebox.showinfo("Selection Required", "Please select a task to mark complete/incomplete.")
            return

        current_task = self.selected_row.task_data
        # Toggle boolean state
        current_task["completed"] = not current_task["completed"]

        # Update in list
        for task in self.tasks:
            if task["id"] == current_task["id"]:
                task["completed"] = current_task["completed"]
                break

        self.save_tasks()
        self.selected_row.update_task_ui(current_task)

    def delete_task(self):
        if not self.selected_row:
            messagebox.showinfo("Selection Required", "Please select a task to delete.")
            return

        current_task = self.selected_row.task_data
        
        # Confirmation Dialog
        confirm = messagebox.askyesno(
            "Confirm Delete", 
            f"Are you sure you want to delete the task:\n\"{current_task['title']}\"?",
            parent=self
        )
        
        if confirm:
            self.tasks = [t for t in self.tasks if t["id"] != current_task["id"]]
            self.save_tasks()
            self.refresh_task_list()

    def clear_all(self):
        if not self.tasks:
            messagebox.showinfo("Task List Empty", "There are no tasks to clear.")
            return

        # Confirmation Dialog
        confirm = messagebox.askyesno(
            "Confirm Clear All", 
            "Are you sure you want to permanently clear all tasks?",
            parent=self
        )

        if confirm:
            self.tasks.clear()
            self.save_tasks()
            self.refresh_task_list()


if __name__ == "__main__":
    app = ToDoApp()
    app.mainloop()
