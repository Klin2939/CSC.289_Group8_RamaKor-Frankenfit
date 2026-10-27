import tkinter as tk
from tkinter import ttk, messagebox

from backend.models.Meal import Meal_Model
from frontend.calorie_graph import CalorieGraph, valid_goal


class ProgressPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        self.goals = {}
        self.meals = []
        self.active_user_id = None
        self.loaded = False

        header = ttk.Frame(self)
        header.pack(fill="x", padx=10, pady=10)

        ttk.Button(header, text="Home", command=lambda: controller.show_frame("HomePage")).pack(side="left")

        ttk.Button(header, text="Logout", command=controller.logout).pack(side="right")

        ttk.Label(self, text="Daily Calorie Progress", font=("Arial", 18, "bold")).pack(pady=5)

        controls = ttk.Frame(self)
        controls.pack(pady=5)

        ttk.Label(controls,text="Goal (kcal):").pack(side="left")

        self.goal_text = tk.StringVar()

        ttk.Entry(controls, textvariable=self.goal_text, width=12).pack(side="left", padx=6)

        ttk.Button(controls, text="Preview Goal", command=self.preview_goal).pack(side="left")

        ttk.Button(controls, text="Refresh", command=self.on_show).pack(side="left", padx=6)

        ttk.Label(self, text="Preview only: goals are not saved to the database yet.").pack()

        self.status = ttk.Label(self, text="")
        self.status.pack(pady=5)
        chart_area = ttk.Frame(self)
        chart_area.pack(fill="both", expand=True, padx=10, pady=10)
        self.graph = CalorieGraph(chart_area)

    def set_goal(self, user_id, calories):
        self.goals[user_id] = valid_goal(calories)

        if self.active_user_id == user_id:
            self.goal_text.set(
                "" if calories is None else str(calories)
            )

            if self.loaded:
                self.render()

    def preview_goal(self):
        user = self.controller.current_user

        if user is None:
            return

        try:
            self.set_goal(
                user["user_id"],
                self.goal_text.get()
            )
        except (ValueError, OverflowError):
            messagebox.showwarning(
                "Invalid Goal",
                "Enter a calorie goal greater than zero."
            )

    def on_show(self):
        self.meals = []
        self.loaded = False

        user = self.controller.current_user
        self.active_user_id = user["user_id"] if user else None

        goal = self.goals.get(self.active_user_id)
        self.goal_text.set("" if goal is None else str(goal))
        self.status.config(text="")

        self.graph.clear(
            "Loading meals."
            if user else
            "Please log in to view progress."
        )

        if user is None:
            return

        success, data = Meal_Model.Get_Meals(
            user_id=self.active_user_id
        )

        if not success:
            self.graph.clear(
                "Meals cannot be loaded. Click Refresh to try again."
            )
            self.status.config(text=str(data))
            return

        self.meals = data
        self.loaded = True
        self.render()

    def render(self):
        goal = self.goals.get(self.active_user_id)
        total, skipped = self.graph.update(self.meals, goal)

        text = f"Today: {total:g} kcal"

        if goal is not None:
            text += f" / {goal:g} kcal goal ({total / goal:.0%})"
        else:
            text += " - Enter a goal to preview the target line."

        if skipped:
            text += f" | {skipped} invalid record(s) skipped."

        self.status.config(text=text)