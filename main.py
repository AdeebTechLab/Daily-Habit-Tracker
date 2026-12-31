
import customtkinter as ctk
from tkinter import messagebox
import json
from pathlib import Path
from datetime import date

# ==============================
# CONFIGURATION
# ==============================

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

DATA_FILE = Path(__file__).resolve().parent / "habits.json"

BG = "#081522"
SIDEBAR = "#0D2032"
PANEL = "#122B40"
PANEL_LIGHT = "#193950"
BLUE = "#2696D6"
GREEN = "#20B879"
ORANGE = "#E5A443"
RED = "#E05252"
WHITE = "#F3F7FB"
MUTED = "#91A8B9"


# ==============================
# MAIN APPLICATION
# ==============================

class HabitTracker(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("Daily Habit Tracker")
        self.geometry("1250x800")
        self.minsize(1050, 680)
        self.configure(fg_color=BG)

        self.habits = self.load_data()
        self.active_page = "Dashboard"

        self.create_layout()
        self.show_dashboard()

    # ==========================
    # DATA MANAGEMENT
    # ==========================

    def load_data(self):
        if not DATA_FILE.exists():
            return []

        try:
            with open(DATA_FILE, "r", encoding="utf-8") as file:
                data = json.load(file)

            habits = data.get("habits", [])

            if not isinstance(habits, list):
                raise ValueError("Invalid habits data.")

            # Ensure every habit has the required fields.
            for habit in habits:
                habit.setdefault("name", "Untitled Habit")
                habit.setdefault("completed_dates", [])

            return habits

        except (json.JSONDecodeError, OSError, ValueError) as error:
            messagebox.showwarning(
                "Data Warning",
                f"Could not load habits.json:\n{error}"
            )
            return []

    def save_data(self):
        """Save the current application's habits to JSON."""
        try:
            with open(DATA_FILE, "w", encoding="utf-8") as file:
                json.dump(
                    {"habits": self.habits},
                    file,
                    indent=4
                )
            return True

        except OSError as error:
            messagebox.showerror("Save Error", str(error))
            return False

    # ==========================
    # MAIN LAYOUT
    # ==========================

    def create_layout(self):

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Sidebar
        self.sidebar = ctk.CTkFrame(
            self,
            width=230,
            corner_radius=0,
            fg_color=SIDEBAR
        )
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)

        ctk.CTkLabel(
            self.sidebar,
            text="✦ HABIT TRACKER",
            font=("Arial", 22, "bold"),
            text_color=BLUE
        ).pack(pady=(35, 8), padx=15)

        ctk.CTkLabel(
            self.sidebar,
            text="BUILD BETTER HABITS",
            font=("Arial", 11, "bold"),
            text_color=MUTED
        ).pack(pady=(0, 35))

        self.dashboard_button = ctk.CTkButton(
            self.sidebar,
            text="⌂   Dashboard",
            anchor="w",
            height=45,
            font=("Arial", 15),
            fg_color=BLUE,
            hover_color="#1979B5",
            command=self.show_dashboard
        )
        self.dashboard_button.pack(fill="x", padx=18, pady=6)

        self.habits_button = ctk.CTkButton(
            self.sidebar,
            text="☷   My Habits",
            anchor="w",
            height=45,
            font=("Arial", 15),
            fg_color="transparent",
            hover_color=PANEL_LIGHT,
            command=self.show_habits
        )
        self.habits_button.pack(fill="x", padx=18, pady=6)

        ctk.CTkButton(
            self.sidebar,
            text="+   Add New Habit",
            height=42,
            font=("Arial", 14, "bold"),
            fg_color=GREEN,
            hover_color="#15945F",
            command=self.add_habit
        ).pack(fill="x", padx=18, pady=(25, 6))

        ctk.CTkLabel(
            self.sidebar,
            text="DAILY HABIT TRACKER\nVersion 1.0",
            font=("Arial", 11),
            text_color=MUTED
        ).pack(side="bottom", pady=25)

        # Main content
        self.main_area = ctk.CTkFrame(
            self,
            fg_color=BG,
            corner_radius=0
        )
        self.main_area.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=25,
            pady=20
        )

        self.main_area.grid_columnconfigure(0, weight=1)
        self.main_area.grid_rowconfigure(2, weight=1)

        # Header
        self.header = ctk.CTkFrame(
            self.main_area,
            fg_color="transparent"
        )
        self.header.grid(row=0, column=0, sticky="ew", pady=(0, 22))
        self.header.grid_columnconfigure(0, weight=1)

        self.page_title = ctk.CTkLabel(
            self.header,
            text="Good Day!",
            font=("Arial", 30, "bold"),
            text_color=WHITE
        )
        self.page_title.grid(row=0, column=0, sticky="w")

        self.date_label = ctk.CTkLabel(
            self.header,
            text=date.today().strftime("%A, %d %B %Y"),
            font=("Arial", 14),
            text_color=MUTED
        )
        self.date_label.grid(row=1, column=0, sticky="w", pady=5)

        ctk.CTkButton(
            self.header,
            text="+ Add Habit",
            width=140,
            height=42,
            font=("Arial", 14, "bold"),
            fg_color=BLUE,
            hover_color="#1979B5",
            command=self.add_habit
        ).grid(row=0, column=1, rowspan=2, padx=5)

        # Dashboard content container
        self.content = ctk.CTkFrame(
            self.main_area,
            fg_color="transparent"
        )
        self.content.grid(row=2, column=0, sticky="nsew")
        self.content.grid_columnconfigure(0, weight=1)
        self.content.grid_rowconfigure(2, weight=1)

    # ==========================
    # DASHBOARD
    # ==========================

    def show_dashboard(self):

        self.active_page = "Dashboard"
        self.update_navigation()
        self.clear_content()

        self.page_title.configure(text="Good Day!")

        stats = self.get_statistics()

        # Statistics
        stats_frame = ctk.CTkFrame(
            self.content,
            fg_color="transparent"
        )
        stats_frame.grid(row=0, column=0, sticky="ew", pady=(0, 22))

        for i in range(3):
            stats_frame.grid_columnconfigure(i, weight=1)

        self.create_stat_card(
            stats_frame, 0, "TOTAL HABITS",
            stats["total"], "All your daily habits", BLUE
        )

        self.create_stat_card(
            stats_frame, 1, "COMPLETED",
            stats["completed"], "Completed today", GREEN
        )

        self.create_stat_card(
            stats_frame, 2, "REMAINING",
            stats["remaining"], "Still to complete", ORANGE
        )

        # Progress panel
        progress_panel = ctk.CTkFrame(
            self.content,
            fg_color=PANEL,
            corner_radius=15
        )
        progress_panel.grid(
            row=1,
            column=0,
            sticky="ew",
            pady=(0, 22)
        )

        ctk.CTkLabel(
            progress_panel,
            text="Today's Progress",
            font=("Arial", 19, "bold"),
            text_color=WHITE
        ).pack(anchor="w", padx=22, pady=(18, 5))

        percentage = (
            stats["completed"] / stats["total"] * 100
            if stats["total"] else 0
        )

        ctk.CTkLabel(
            progress_panel,
            text=f"{percentage:.1f}% completed",
            font=("Arial", 25, "bold"),
            text_color=GREEN
        ).pack(anchor="w", padx=22, pady=5)

        progress = ctk.CTkProgressBar(
            progress_panel,
            height=13,
            corner_radius=10,
            progress_color=GREEN,
            fg_color=PANEL_LIGHT
        )
        progress.pack(fill="x", padx=22, pady=8)
        progress.set(percentage / 100)

        ctk.CTkLabel(
            progress_panel,
            text=f"{stats['completed']} completed out of {stats['total']} habits",
            font=("Arial", 12),
            text_color=MUTED
        ).pack(anchor="w", padx=22, pady=(0, 18))

        # Recent habits
        self.create_habit_section()

    # ==========================
    # STATISTIC CARDS
    # ==========================

    def create_stat_card(
        self, parent, column, heading, value, subtitle, color
    ):

        card = ctk.CTkFrame(
            parent,
            fg_color=PANEL,
            corner_radius=15
        )
        card.grid(
            row=0,
            column=column,
            sticky="ew",
            padx=6
        )

        ctk.CTkLabel(
            card,
            text=heading,
            font=("Arial", 12, "bold"),
            text_color=MUTED
        ).pack(anchor="w", padx=18, pady=(18, 8))

        ctk.CTkLabel(
            card,
            text=str(value),
            font=("Arial", 34, "bold"),
            text_color=color
        ).pack(anchor="w", padx=18)

        ctk.CTkLabel(
            card,
            text=subtitle,
            font=("Arial", 12),
            text_color=MUTED
        ).pack(anchor="w", padx=18, pady=(3, 18))

    # ==========================
    # HABIT SECTION
    # ==========================

    def create_habit_section(self):

        section = ctk.CTkFrame(
            self.content,
            fg_color=PANEL,
            corner_radius=15
        )
        section.grid(row=2, column=0, sticky="nsew")

        section.grid_columnconfigure(0, weight=1)
        section.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(
            section,
            text="Your Daily Habits",
            font=("Arial", 19, "bold"),
            text_color=WHITE
        ).grid(row=0, column=0, sticky="w", padx=20, pady=18)

        scroll = ctk.CTkScrollableFrame(
            section,
            fg_color="transparent"
        )
        scroll.grid(
            row=1,
            column=0,
            sticky="nsew",
            padx=12,
            pady=(0, 12)
        )

        if not self.habits:
            ctk.CTkLabel(
                scroll,
                text="No habits yet. Click + Add Habit to get started!",
                font=("Arial", 15),
                text_color=MUTED
            ).pack(pady=40)
            return

        today = str(date.today())

        for index, habit in enumerate(self.habits):
            completed = today in habit["completed_dates"]

            self.create_habit_row(
                scroll, habit, index, completed
            )

    def create_habit_row(self, parent, habit, index, completed):

        row = ctk.CTkFrame(
            parent,
            fg_color=PANEL_LIGHT,
            corner_radius=12
        )
        row.pack(fill="x", padx=5, pady=6)

        row.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            row,
            text=f"   {habit['name']}",
            font=("Arial", 16, "bold"),
            text_color=WHITE
        ).grid(row=0, column=0, sticky="w", padx=8, pady=16)

        status = "✓ Completed" if completed else "● Pending"
        status_color = GREEN if completed else ORANGE

        ctk.CTkLabel(
            row,
            text=status,
            font=("Arial", 12, "bold"),
            text_color=status_color
        ).grid(row=0, column=1, padx=8)

        if not completed:
            ctk.CTkButton(
                row,
                text="Complete",
                width=95,
                height=32,
                fg_color=GREEN,
                hover_color="#15945F",
                command=lambda i=index: self.complete_habit(i)
            ).grid(row=0, column=2, padx=5)

        ctk.CTkButton(
            row,
            text="Edit",
            width=65,
            height=32,
            fg_color=BLUE,
            hover_color="#1979B5",
            command=lambda i=index: self.edit_habit(i)
        ).grid(row=0, column=3, padx=5)

        ctk.CTkButton(
            row,
            text="Delete",
            width=65,
            height=32,
            fg_color=RED,
            hover_color="#B93838",
            command=lambda i=index: self.delete_habit(i)
        ).grid(row=0, column=4, padx=(5, 12))

    # ==========================
    # HABIT OPERATIONS
    # ==========================

    def add_habit(self):

        dialog = ctk.CTkInputDialog(
            text="Enter the name of your new habit:",
            title="Add New Habit"
        )

        name = dialog.get_input()

        if name is None:
            return

        name = name.strip()

        if not name:
            messagebox.showwarning(
                "Invalid Name",
                "Habit name cannot be empty!"
            )
            return

        if any(h["name"].lower() == name.lower() for h in self.habits):
            messagebox.showwarning(
                "Duplicate Habit",
                "This habit already exists!"
            )
            return

        self.habits.append({
            "name": name,
            "completed_dates": []
        })

        self.save_data()
        self.refresh_page()

    def complete_habit(self, index):

        if not 0 <= index < len(self.habits):
            return

        today = str(date.today())
        habit = self.habits[index]

        if today not in habit["completed_dates"]:
            habit["completed_dates"].append(today)

            self.save_data()
            self.refresh_page()

    def edit_habit(self, index):

        if not 0 <= index < len(self.habits):
            return

        old_name = self.habits[index]["name"]

        dialog = ctk.CTkInputDialog(
            text="Enter the new habit name:",
            title="Update Habit"
        )

        new_name = dialog.get_input()

        if new_name is None:
            return

        new_name = new_name.strip()

        if not new_name:
            messagebox.showwarning(
                "Invalid Name",
                "Habit name cannot be empty!"
            )
            return

        for i, habit in enumerate(self.habits):
            if i != index and habit["name"].lower() == new_name.lower():
                messagebox.showwarning(
                    "Duplicate Habit",
                    "Another habit already has this name!"
                )
                return

        self.habits[index]["name"] = new_name

        self.save_data()
        self.refresh_page()

    def delete_habit(self, index):

        if not 0 <= index < len(self.habits):
            return

        name = self.habits[index]["name"]

        confirm = messagebox.askyesno(
            "Delete Habit",
            f"Are you sure you want to delete '{name}'?"
        )

        if confirm:
            self.habits.pop(index)

            self.save_data()
            self.refresh_page()

    # ==========================
    # STATISTICS
    # ==========================

    def get_statistics(self):

        today = str(date.today())

        total = len(self.habits)

        completed = sum(
            1 for habit in self.habits
            if today in habit["completed_dates"]
        )

        return {
            "total": total,
            "completed": completed,
            "remaining": total - completed
        }

    # ==========================
    # MY HABITS PAGE
    # ==========================

    def show_habits(self):

        self.active_page = "My Habits"
        self.update_navigation()
        self.clear_content()

        self.page_title.configure(text="My Habits")

        self.create_habit_section()

    # ==========================
    # HELPER FUNCTIONS
    # ==========================

    def clear_content(self):

        for widget in self.content.winfo_children():
            widget.destroy()

    def update_navigation(self):

        if self.active_page == "Dashboard":
            self.dashboard_button.configure(fg_color=BLUE)
            self.habits_button.configure(fg_color="transparent")
        else:
            self.dashboard_button.configure(fg_color="transparent")
            self.habits_button.configure(fg_color=BLUE)

    def refresh_page(self):
        """Immediately rebuild the currently active page."""

        if self.active_page == "Dashboard":
            self.show_dashboard()
        else:
            self.show_habits()


# ==============================
# START APPLICATION
# ==============================

if __name__ == "__main__":
    app = HabitTracker()
    app.mainloop()
