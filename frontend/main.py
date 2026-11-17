from datetime import date, datetime
from frontend.date_filter import date_range, match_date
import tkinter as tk
from tkinter import messagebox
from tkinter import ttk
from backend.models.User import User_Model
from backend.models.Meal import Meal_Model
from backend.models.Workout import Workout_Model
from backend.models.Milestones import Milestone_Model
from frontend.calorie_graph import CalorieGraph, valid_goal
from frontend.Deadlift_Graph import DeadliftGraph, valid_deadlift_goal
from frontend.Squat_Graph import SquatGraph, valid_squat_goal
from frontend.Bench_Graph import (bench_graph_widget, valid_goal as valid_bench_goal)

# Create the main window
class MainApplication(tk.Tk):

    def __init__(self):
        super().__init__()
        self.title("RamaKor-Franken-Fit")
        self.geometry("720x600")
        self.configure(bg="#24262d")
        self.resizable(False, False)

        container = tk.Frame(self)
        container.pack(fill="both", expand=True)
        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)

        self.current_user = None
        self.frames = {}

        for Page in (LoginPage, RegisterPage, HomePage, WorkoutPage, CaloriePage, WorkoutProgressPage, CalorieProgressPage):
            page_name = Page.__name__
            frame = Page(parent=container, controller=self)
            self.frames[page_name] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        self.show_frame("LoginPage")

    def show_frame(self, page_name):
        if page_name == "HomePage" and self.current_user is None:
            page_name = "LoginPage"
        frame = self.frames[page_name]
        if hasattr(frame, "on_show"):
            frame.on_show()

        frame.tkraise()

    def logout(self):
        self.current_user = None
        self.show_frame("LoginPage")

class LoginPage(tk.Frame):

    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        # Login Functions (Entering User/Pass)
 
        def login():
            email = email_entry.get().strip()
            password = password_entry.get()
            if email == "" or password == "":
                messagebox.showwarning(
                    "Missing Info",
                    "Please enter your email and password."
                )
                return

            user = User_Model(email=email, password=password)
            success, data = user.Login_User()

            if success:
                controller.current_user = {
                    "user_id": data["user_id"],
                    "name": data["name"],
                    "email": data["email"]
                }

                password_entry.delete(0, tk.END)
                controller.show_frame("HomePage")

                messagebox.showinfo(
                    "Login Successful",
                    f"Welcome, {data['name']}!"
                )
            else:
                messagebox.showerror(
                    "Login Failed",
                    data.get("error", "Invalid email or password.")
                )

        def create_account():
            password_entry.delete(0, tk.END)
            controller.show_frame("RegisterPage")

        card = tk.Frame(
            self,
            bg="#292b2f",
            highlightbackground="#606060",
            highlightthickness=2
        )

        card.place(
            relx=0.5,
            rely=0.5,
            anchor="center",
            width=350,
            height=440
        )

        # Login Header

        header = tk.Frame(
            card,
            bg="#292b2f"
        )

        header.pack(
            fill="x",
            padx=18,
            pady=(18, 10)
        )

        login_label = tk.Label(
            header,
            text="LOGIN",
            font=("Arial", 11, "bold"),
            fg="#dddddd",
            bg="#292b2f"
        )

        login_label.pack(side="left")

        # RamaKor-Franken-Fit Title

        title_frame = tk.Frame(
            card,
            bg="#202124"
        )

        title_frame.pack(
            fill="x",
            padx=15,
            pady=(5, 12)
        )

        title_label = tk.Label(
            title_frame,
            text="RamaKor-Franken-Fit",
            font=("Arial", 17, "bold"),
            fg="#ffffff",
            bg="#202124"
        )
        title_label.pack(pady=10)

        # Email

        email_label = tk.Label(
            card,
            text="Email",
            font=("Arial", 10),
            fg="#c8c8c8",
            bg="#292b2f"
        )

        email_label.pack(
            anchor="w",
            padx=15
        )

        email_entry = tk.Entry(
            card,
            font=("Arial", 11),
            bg="#202124",
            fg="#ffffff",
            insertbackground="#ffffff",
            relief="flat"
        )

        email_entry.pack(
            fill="x",
            padx=15,
            pady=(3, 12),
            ipady=7
        )

        # Password

        password_label = tk.Label(
            card,
            text="Password",
            font=("Arial", 10),
            fg="#c8c8c8",
            bg="#292b2f"
        )
        password_label.pack(
            anchor="w",
            padx=15
        )
        password_entry = tk.Entry(
            card,
            font=("Arial", 11),
            bg="#202124",
            fg="#ffffff",
            insertbackground="#ffffff",
            show="*",
            relief="flat"
        )
        password_entry.pack(
            fill="x",
            padx=15,
            pady=(3, 15),
            ipady=7
        )

        # Allows users to press enter to submit login

        email_entry.bind("<Return>", lambda event: login())
        password_entry.bind("<Return>", lambda event: login())

        # Login Button

        login_button = tk.Button(
            card,
            text="Log in",
            font=("Arial", 11, "bold"),
            bg="#28568e",
            fg="#ffffff",
            activebackground="#346da9",
            activeforeground="#ffffff",
            relief="flat",
            cursor="hand2",
            command=login
        )
        login_button.pack(
            fill="x",
            padx=15,
            pady=(0, 7),
            ipady=7
        )

        # Create Account Button

        create_account_button = tk.Button(
            card,
            text="Create account",
            font=("Arial", 10),
            bg="#292b2f",
            fg="#d0d0d0",
            activebackground="#35373b",
            activeforeground="#ffffff",
            relief="solid",
            bd=1,
            cursor="hand2",
            command=create_account
        )
        create_account_button.pack(
            fill="x",
            padx=15,
            ipady=6
        )

        # RamaKor-Franken-Fit Footer

        footer = tk.Label(
            card,
            text="RamaKor-Franken-Fit Tracker",
            font=("Arial", 8),
            fg="#999999",
            bg="#292b2f"
        )
        footer.pack(pady=(15, 0))

class RegisterPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        def create_account():
            # Get user input from the entry fields
            name = name_entry.get().strip()
            email = email_entry.get().strip()
            password = password_entry.get()
            verify_password = verify_password_entry.get()

            # Validate user input
            if not name or not email or not password :
                messagebox.showwarning(
                    "Missing Info",
                    "Please fill in all required fields."
                )
                return
            elif password != verify_password:
                messagebox.showwarning(
                    "Password Mismatch",
                    "Passwords do not match. Try again."
                )
                return

            # Create a User_Model instance and save the user
            user = User_Model(name, email, password)
            success, message = user.Save_User()
            if success:
                name_entry.delete(0, tk.END)
                email_entry.delete(0, tk.END)
                password_entry.delete(0, tk.END)
                verify_password_entry.delete(0, tk.END)
                messagebox.showinfo(
                    "Account Created", 
                    "Your account was created successfully. Please log in.")
                controller.show_frame("LoginPage")
            else:
                messagebox.showerror("Registration Failed", message)

        def back_to_login():
            password_entry.delete(0, tk.END)
            verify_password_entry.delete(0, tk.END)
            controller.show_frame("LoginPage")


        card = tk.Frame(
            self,
            bg="#292b2f",
            highlightbackground="#606060",
            highlightthickness=2
        )

        card.place(
            relx=0.5,
            rely=0.5,
            anchor="center",
            width=350,
            height=580
        )

        # Create Account Header

        header = tk.Frame(
            card,
            bg="#292b2f"
        )

        header.pack(
            fill="x",
            padx=18,
            pady=(18, 10)
        )

        login_label = tk.Label(
            header,
            text="CREATE ACCOUNT",
            font=("Arial", 11, "bold"),
            fg="#dddddd",
            bg="#292b2f"
        )

        login_label.pack(side="left")

        # RamaKor-Franken-Fit Title

        title_frame = tk.Frame(
            card,
            bg="#202124"
        )

        title_frame.pack(
            fill="x",
            padx=15,
            pady=(5, 12)
        )

        title_label = tk.Label(
            title_frame,
            text="RamaKor-Franken-Fit",
            font=("Arial", 17, "bold"),
            fg="#ffffff",
            bg="#202124"
        )
        title_label.pack(pady=10)

        # Name

        name_label = tk.Label(
            card,
            text="Name",
            font=("Arial", 10),
            fg="#c8c8c8",
            bg="#292b2f"
        )
        name_label.pack(
            anchor="w",
            padx=15
        )
        name_entry = tk.Entry(
            card,
            font=("Arial", 11),
            bg="#202124",
            fg="#ffffff",
            insertbackground="#ffffff",
            relief="flat"
        )
        name_entry.pack(
            fill="x",
            padx=15,
            pady=(3, 15),
            ipady=7
        )

        # Email

        email_label = tk.Label(
            card,
            text="Email",
            font=("Arial", 10),
            fg="#c8c8c8",
            bg="#292b2f"
        )

        email_label.pack(
            anchor="w",
            padx=15
        )

        email_entry = tk.Entry(
            card,
            font=("Arial", 11),
            bg="#202124",
            fg="#ffffff",
            insertbackground="#ffffff",
            relief="flat"
        )

        email_entry.pack(
            fill="x",
            padx=15,
            pady=(3, 12),
            ipady=7
        )

        # Password

        password_label = tk.Label(
            card,
            text="Password",
            font=("Arial", 10),
            fg="#c8c8c8",
            bg="#292b2f"
        )
        password_label.pack(
            anchor="w",
            padx=15
        )
        password_entry = tk.Entry(
            card,
            font=("Arial", 11),
            bg="#202124",
            fg="#ffffff",
            insertbackground="#ffffff",
            show="*",
            relief="flat"
        )

        password_entry.pack(
            fill="x",
            padx=15,
            pady=(3, 15),
            ipady=7
        )

        verify_password_label = tk.Label(
            card,
            text="Verify Password",
            font=("Arial", 10),
            fg="#c8c8c8",
            bg="#292b2f"
        )

        verify_password_label.pack(
            anchor="w",
            padx=15
            )
        
        verify_password_entry = tk.Entry(
            card,
            font=("Arial", 11),
            bg="#202124",
            fg="#ffffff",
            insertbackground="#ffffff",
            show="*",
            relief="flat"
        )

        verify_password_entry.pack(
            fill="x",
            padx=15,
            pady=(3, 15),
            ipady=7
        )

        # Allows enter to submit registeration

        verify_password_entry.bind("<Return>", lambda event: create_account())

        # Create Account Button
        
        create_account_button = tk.Button(
            card,
            text="Create account",
            font=("Arial", 10),
            bg="#292b2f",
            fg="#d0d0d0",
            activebackground="#35373b",
            activeforeground="#ffffff",
            relief="solid",
            bd=1,
            cursor="hand2",
            command=create_account
        )
        create_account_button.pack(
            fill="x",
            padx=15,
            ipady=6
        )

        back_button = ttk.Button(
            card, text="Back to Login", command=back_to_login
        )
        back_button.pack(fill="x", padx=15, pady=(8, 0))

class CaloriePage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        # Store the icons as instance variables to prevent them from being garbage collected
        self.home_icon = tk.PhotoImage(file="frontend/assets/home.png")
        self.logout_icon = tk.PhotoImage(file="frontend/assets/logout.png")
        self.add_meal_icon = tk.PhotoImage(file="frontend/assets/add_meal.png")
        self.refresh_icon = tk.PhotoImage(file="frontend/assets/refresh.png")
        self.filter_icon = tk.PhotoImage(file="frontend/assets/filter.png")

        # Function to add a meal
        def add_meal():
            meal_name = MealName_entry.get().strip()
            carbs = Carbs_entry.get().strip()
            protein = Protein_entry.get().strip()
            fat = Fat_entry.get().strip()

            if not meal_name or not carbs or not protein or not fat:
                messagebox.showwarning(
                    "Missing Info",
                    "Please fill in all required fields."
                )
                return

            try:
                carbs = float(carbs)
                protein = float(protein)
                fat = float(fat)
            except ValueError:
                messagebox.showerror(
                    "Invalid Input",
                    "Carbs, Protein, and Fat must be numeric values."
                )
                return

            user_id = controller.current_user["user_id"]
            meal = Meal_Model(user_id=user_id, meal_name=meal_name, protein=protein, carbs=carbs, fat=fat)
            success, message = meal.Save_Meal()

            if success:
                MealName_entry.delete(0, tk.END)
                Carbs_entry.delete(0, tk.END)
                Protein_entry.delete(0, tk.END)
                Fat_entry.delete(0, tk.END)
                messagebox.showinfo("Meal Added", "Meal added successfully.")
                load_meals()
            else:
                messagebox.showerror("Error", message)

        # Function to load meals from the server and display them in the listbox
        def load_meals():
            user_id = controller.current_user["user_id"]
            success, data = Meal_Model.Get_Meals(user_id=user_id)

            if success:
                listbox.delete(0, tk.END)
                for meal in data:
                    meal_info = f"{meal['meal_name']} - Carbs: {meal['carbs']}, Protein: {meal['protein']}, Fat: {meal['fat']}"
                    listbox.insert(tk.END, meal_info)
            else:
                messagebox.showerror("Error", data)

        # Create the header with a logout button
        header = tk.Frame(self)
        header.pack(side="top", fill="x")

        logout_button = ttk.Button(header, text="Logout ", image=self.logout_icon, compound="right",
                                   width=0, padding=(2,2), command=lambda: self.controller.logout())
        logout_button.pack(side="right", pady=10, padx=10)

        home_button = ttk.Button(header, text=" Home", image=self.home_icon, compound="left",
                                            width=0, padding=(2,2), command=lambda: controller.show_frame("HomePage"))
        home_button.pack(side="left", pady=10, padx=10)

        # Create the main content area with a welcome message and info cards
        calorie_form = ttk.Label(self, text="Calorie Tracker", font=("Lucida Console", 20, "bold"))
        calorie_form.pack(pady=5)

        Mealcard = tk.Frame(self, bd=2, relief="groove", padx=10, pady=10)
        
        MealName_label = tk.Label(Mealcard, text="Meal Name:", font=("Arial", 12, "underline"))
        MealName_label.pack(pady=(5,1)) 
        MealName_entry = tk.Entry(Mealcard, width=30)
        MealName_entry.pack(pady=(0, 6))

        Carbs_label = tk.Label(Mealcard, text="Carbs:", font=("Arial", 12, "underline"))
        Carbs_label.pack(pady=(5, 1))
        Carbs_frame = tk.Frame(Mealcard)
        Carbs_frame.pack(pady=(0, 6))
        Carbs_var = tk.StringVar(value="0.0")
        Carbs_entry = tk.Spinbox(Carbs_frame, from_=0, to=1000, increment=0.5, width=6, textvariable=Carbs_var, justify="right")
        Carbs_entry.pack(side="left")
        Carbs_unit = tk.Label(Carbs_frame, text="g", font=("Arial", 10, "bold"))
        Carbs_unit.pack(side="left", padx=(1, 0))

        Protein_label = tk.Label(Mealcard, text="Protein:", font=("Arial", 12, "underline"))
        Protein_label.pack(pady=(5, 1))
        Protein_frame = tk.Frame(Mealcard)
        Protein_frame.pack(pady=(0, 6))
        Protein_var = tk.StringVar(value="0.0")
        Protein_entry = tk.Spinbox(Protein_frame, from_=0, to=1000, increment=0.5, width=6, textvariable=Protein_var, justify="right")
        Protein_entry.pack(side="left")
        Protein_unit = tk.Label(Protein_frame, text="g", font=("Arial", 10, "bold"))
        Protein_unit.pack(side="left", padx=(1, 0))

        Fat_label = tk.Label(Mealcard, text="Fat:", font=("Arial", 12, "underline"))
        Fat_label.pack(pady=(5, 1))
        Fat_frame = tk.Frame(Mealcard)
        Fat_frame.pack(pady=(0, 10))
        Fat_var = tk.StringVar(value="0.0")
        Fat_entry = tk.Spinbox(Fat_frame, from_=0, to=1000, increment=0.5, width=6, textvariable=Fat_var, justify="right")
        Fat_entry.pack(side="left")
        Fat_unit = tk.Label(Fat_frame, text="g", font=("Arial", 10, "bold"))
        Fat_unit.pack(side="left", padx=(1, 0))

        Mealcard.pack(pady=10)
        
        ttk.Button(Mealcard, text=" Add Meal", image=self.add_meal_icon, compound="left", width=0, padding=(2,2), command=add_meal).pack(pady=5)
        
        listbox = tk.Listbox(Mealcard, width=50, height=8)
        listbox.pack(pady=(8, 2))
        
        refresh_button = ttk.Button(Mealcard, text=" Refresh", image=self.refresh_icon, compound="left", width=0, padding=(2,2), command=load_meals)

        refresh_button.pack(pady=5)

        self.on_show = load_meals

        # Checks whether the meal matches the name and nutrient limits
        def meals_filter(meal, name, ranges):
            if name.strip().casefold() not in str(meal.get("meal_name", "")).casefold():
                return False
            for nutrient, (minimum, maximum) in ranges.items():
                if minimum is None and maximum is None:
                    continue
                try:
                    amount = float(meal[nutrient])
                except (KeyError, TypeError, ValueError):
                    return False
                if not 0 <= amount < float("inf"):
                    return False
                if minimum is not None and amount < minimum:
                    return False
                if maximum is not None and amount > maximum:
                    return False
            return True
        
        # Opens a separate filter window for the current user
        def meal_filter_open():
            user = controller.current_user
            if user is None:
                messagebox.showwarning("Login Required", "Please login first.")
                return

            dialog = tk.Toplevel(self)
            dialog.title("Filter Meals")
            dialog.transient(self.winfo_toplevel())
            dialog.resizable(False, False)
            dialog.grab_set()
            panel = ttk.Frame(dialog, padding=15)
            panel.pack(fill="both", expand=True)
            ttk.Label(
                panel, text="Meal name contains:"
            ).grid(row=0, column=0, sticky="w")

            name_entry = ttk.Entry(panel, width=25)
            name_entry.grid(
                row=0, column=1, columnspan=2, sticky="ew", pady=6
            )
            ttk.Label(panel, text="Minimum").grid(row=1, column=1)
            ttk.Label(panel, text="Maximum").grid(row=1, column=2)
            limits = {}

            for row, nutrient in enumerate(
                ("carbs", "protein", "fat", "calories"), start=2
            ):
                ttk.Label(
                    panel,
                    text="Calories (kcal)" if nutrient == "calories"
                    else f"{nutrient.title()} (g)"
                ).grid(row=row, column=0, sticky="w")

                minimum = ttk.Entry(panel, width=12)
                maximum = ttk.Entry(panel, width=12)
                minimum.grid(row=row, column=1, padx=4, pady=4)
                maximum.grid(row=row, column=2, padx=4, pady=4)
                limits[nutrient] = (minimum, maximum)

            ttk.Label(panel, text="From (YYYY-MM-DD):").grid(row=6, column=0, sticky="w")

            start_date_entry = ttk.Entry(panel, width=12)
            start_date_entry.grid(row=6, column=1, columnspan=2, sticky="ew", pady=4)

            ttk.Label(panel, text="Through (YYYY-MM-DD):").grid(row=7, column=0, sticky="w")

            end_date_entry = ttk.Entry(panel, width=12)
            end_date_entry.grid(row=7, column=1, columnspan=2, sticky="ew", pady=4)

            ttk.Label(panel, text="Leave fields blank for no limit. All filters apply together.").grid(row=8, column=0, columnspan=3, pady=8)

            def apply_filter(show_all=False):
                ranges = {}
                start_date, end_date = None, None

                if not show_all:
                    try:
                        start_date, end_date = date_range(start_date_entry.get(), end_date_entry.get())
                    except ValueError as error:
                        messagebox.showwarning("Invalid Date Filter", str(error), parent=dialog)
                        return

                if not show_all:
                    try:
                        for nutrient, entries in limits.items():
                            bounds = []
                            for entry in entries:
                                value = entry.get().strip()
                                if not value:
                                    bounds.append(None)
                                    continue
                                number = float(value)
                                if not 0 <= number < float("inf"):
                                    raise ValueError("Limits must be finite and non-negative numbers.")
                                bounds.append(number)
                            minimum, maximum = bounds
                            if minimum is not None and maximum is not None and minimum > maximum:
                                raise ValueError(f"{nutrient.title()}: minimum cannot exceed maximum.")
                            ranges[nutrient] = (minimum, maximum)
                    except ValueError as error:
                        messagebox.showwarning("Invalid Filter", f"Please enter valid numeric limits or leave them blank.\n{error}", parent=dialog)
                        return
                # Gets the current users meals, finds the ones that match the filters, and updates the list on screen.
                success, data = Meal_Model.Get_Meals(user_id=user["user_id"])
                if not success:
                    messagebox.showerror("Error", data, parent=dialog)
                    return
                name = "" if show_all else name_entry.get()
                matches = [
                    meal for meal in data 
                    if meals_filter(meal, name, ranges)
                    and match_date(
                        meal.get("logged_at"),
                        start_date,
                        end_date,
                        meal_timestamp=True
                    )
                ]
                listbox.delete(0, tk.END)
                for meal in matches:
                    meal_info = f"{meal['meal_name']} - Carbs: {meal['carbs']}, Protein: {meal['protein']}, Fat: {meal['fat']}"
                    listbox.insert(tk.END, meal_info)
                messagebox.showinfo("Meal Filter", f"Showing {len(matches)} of {len(data)} meals.", parent=dialog)
                dialog.destroy()
            # Buttons and keyboard actions
            buttons = ttk.Frame(panel)
            buttons.grid(row=9, column=0, columnspan=3, pady=6)
            ttk.Button(buttons, text="Apply Filter", command=apply_filter).pack(side="left", padx=4)
            ttk.Button(buttons, text="Show All Meals", command=lambda: apply_filter(True)).pack(side="left", padx=4)
            ttk.Button(buttons, text="Cancel", command=dialog.destroy).pack(side="left", padx=4)
            dialog.bind("<Return>", lambda event: apply_filter())
            dialog.bind("<Escape>", lambda event: dialog.destroy())
            name_entry.focus_set()

        ttk.Button(header, text="Filter Meals", image=self.filter_icon, compound="left", command=meal_filter_open).pack(side="left", pady=10, padx=10)

class CalorieProgressPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        self.goals = {}
        self.meals = []
        self.active_user_id = None
        self.loaded = False

        def add_milestone():
            user = controller.current_user
            if user is None:
                return

            try:
                daily_cal_goal = valid_goal(self.goal_text.get().strip())
            except(ValueError, OverflowError):
                messagebox.showwarning("Invalid goal", "Enter in a calorie goal greater than zero.")
                return

            milestone_goal = Milestone_Model(user_id=user["user_id"], calorie_goal = daily_cal_goal)
            success, message = milestone_goal.Save_Calorie_Goal()

            if success:
                self.goals[user["user_id"]] = daily_cal_goal
                messagebox.showinfo("Milestone Added", "Goal added successfully.")
                if self.loaded:
                    self.render()
            else:
                messagebox.showerror("Error", message)

            


        self.home_icon = tk.PhotoImage(file="frontend/assets/home.png")
        self.logout_icon = tk.PhotoImage(file="frontend/assets/logout.png")
        self.refresh_icon = tk.PhotoImage(file="frontend/assets/refresh.png")
        self.save_icon = tk.PhotoImage(file="frontend/assets/save.png")

        header = tk.Frame(self)
        header.pack(side="top", fill="x")
        ttk.Button(
            header,
            text=" Home",
            image=self.home_icon,
            compound="left",
            width=0,
            padding=(2,2),
            command=lambda: controller.show_frame("HomePage")
        ).pack(side="left", pady=10, padx=10)
        ttk.Button(
            header,
            text="Logout ",
            image=self.logout_icon,
            compound="right",
            width=0,
            padding=(2,2),
            command=controller.logout
        ).pack(side="right", pady=10, padx=10)

        ttk.Label(
            self,
            text="Daily Calorie Progress",
            font=("Lucida Console", 20, "bold")
        ).pack(pady=(0, 8))

        goal_controls = ttk.Frame(self)
        goal_controls.pack(pady=(0, 5))
        ttk.Label(goal_controls, text="Daily calorie goal:").pack(side="left", padx=(0, 6))
        self.goal_text = tk.StringVar()
        self.goal_entry = ttk.Entry(goal_controls, width=12, textvariable=self.goal_text)
        self.goal_entry.pack(side="left", padx=4)
        ttk.Label(goal_controls, text="calories").pack(side="left", padx=(0, 8))
        ttk.Button(goal_controls, text=" Save Goal", image=self.save_icon, compound="left", width=0, padding=(2,2), command=add_milestone).pack(side="left", padx=4)
        refresh_button = ttk.Button(goal_controls, text=" Refresh", image=self.refresh_icon, compound="left", width=0, padding=(2,2), command=self.on_show)
        refresh_button.pack(side="left", padx=4)

        self.status = ttk.Label(self, text="")
        self.status.pack(pady=5)

        progress_panel = ttk.LabelFrame(self, text="Today's Progress", padding=20)
        progress_panel.pack(fill="both", expand=True, padx=24, pady=16)
        self.graph = CalorieGraph(progress_panel)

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
        success, saved_goal = Milestone_Model.Get_Calorie_Goal(self.active_user_id)
        if success and saved_goal is not None:
            self.goals[self.active_user_id] = float(saved_goal)
            self.goal_text.set(f"{float(saved_goal):g}")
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
        
class WorkoutPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.exercise_ids = {}  # Dictionary to map exercise names to their IDs

        # Store the icons as instance variables to prevent them from being garbage collected
        self.home_icon = tk.PhotoImage(file="frontend/assets/home.png")
        self.logout_icon = tk.PhotoImage(file="frontend/assets/logout.png")
        self.refresh_icon = tk.PhotoImage(file="frontend/assets/refresh.png")
        self.filter_icon = tk.PhotoImage(file="frontend/assets/filter.png")
        self.add_workout_icon = tk.PhotoImage(file="frontend/assets/add_workout.png")

        # Function to load exercises and workouts when the page is shown
        def on_show():
            if load_exercises():
                load_workouts()

        # Function to add a workout
        def add_workout():
            # Get user input from the entry fields
            exercise = Exercise_entry.get().strip()
            weight = Weight_entry.get().strip()
            type = Type_entry.get().strip()
            reps = Reps_entry.get().strip()
            workout_date = Workoutdate_entry.get().strip()

            # Validate user input
            if not exercise or not weight or not type or not reps or not workout_date:
                messagebox.showwarning(
                    "Missing Info",
                    "Please fill in all required fields."
                )
                return

            # Validate that weight and reps are numeric
            try:
                weight = float(weight)
                reps = int(reps)
                parsed_date, error_message = parse_workout_date(workout_date)
                if error_message:
                    messagebox.showerror("Invalid Date", error_message)
                    return
            except ValueError:
                messagebox.showerror(
                    "Invalid Input",
                    "Weight and Reps must be numeric values."
                )
                return

            # Create a Workout_Model instance and save the workout
            exercise_id = self.exercise_ids.get(exercise)
            if exercise_id is None:
                messagebox.showerror("Invalid Exercise", "Please choose an exercise from the list.")
                return
            
            user_id = controller.current_user["user_id"]
            workout = Workout_Model(user_id=user_id, exercise_id=exercise_id, weight=weight, workout_type=type, reps=reps, workout_date=parsed_date)
            success, message = workout.Save_Workout()

            if success:
                Exercise_entry.set('')  # Clear the exercise selection
                Weight_var.set('')  # Reset weight to default
                Type_entry.set('')  # Clear the type selection
                Reps_var.set('')  # Reset reps to default
                Workoutdate_var.set(date.today().isoformat())  # Reset date to today
                messagebox.showinfo("Workout Added", "Workout added successfully.")
                load_workouts()
            else:
                messagebox.showerror("Error", message)

        # Function to load workouts from the server and display them in the listbox
        def load_workouts():
            user_id = controller.current_user["user_id"]
            success, data = Workout_Model.Get_Workouts(user_id=user_id)

            if success:
                listbox.delete(0, tk.END)
                for workout in data:
                    workout_info = f"{workout['workout_name']} - Weight: {workout['weight']}, Type: {workout['workout_type']}, Reps: {workout['reps']}, Date: {workout['workout_date']}"
                    listbox.insert(tk.END, workout_info)
            else:
                messagebox.showerror("Error", data)

        # Checks a workout date and returns (date_string, None) if valid or (None, error_message)
        def parse_workout_date(text):
            text = text.strip()
            if not text:
                return None, "Please enter a workout date."

            try:
                workout_day = datetime.strptime(text, "%Y-%m-%d").date()
            except ValueError:
                return None, "Date must be in YYYY-MM-DD format, e.g. 2026-10-17."

            if workout_day > date.today():
                return None, "You can't log a workout in the future."

            return workout_day.isoformat(), None

        # Loads the exercise options from the server into the Exercise dropdown
        def load_exercises():
            success, data = Workout_Model.Get_Exercises()
            if not success:
                messagebox.showerror("Error", data)
                return False

            self.exercise_ids = {exercise["exercise_name"]: exercise["exercise_id"] for exercise in data}
            Exercise_entry["values"] = list(self.exercise_ids)
            return True

        # Create the header with a logout button
        header = tk.Frame(self)
        header.pack(side="top", fill="x")

        logout_button = ttk.Button(header, text="Logout ", image=self.logout_icon, compound="right",
                                   width=0, padding=(2,2), command=lambda: self.controller.logout())
        logout_button.pack(side="right", pady=10, padx=10)

        home_button = ttk.Button(header, text=" Home", image=self.home_icon, compound="left",
                                            width=0, padding=(2,2), command=lambda: controller.show_frame("HomePage"))
        home_button.pack(side="left", pady=10, padx=10)

        # Create the main content area with a welcome message and info cards
        Workout_form = ttk.Label(self, text="Workout Planner", font=("Lucida Console", 20, "bold"))
        Workout_form.pack(pady=3)

        Workoutcard = tk.Frame(self, bd=2, relief="groove", padx=10, pady=5)
        
        Exercise_label = tk.Label(Workoutcard, text="Exercise:", font=("Arial", 12, "underline"))
        Exercise_label.pack(pady=(0,1)) 
        Exercise_entry = ttk.Combobox(Workoutcard, state="readonly", width=27)
        Exercise_entry.pack(pady=(0, 6))

        Weight_label = tk.Label(Workoutcard, text="Weight:", font=("Arial", 12, "underline"))
        Weight_label.pack(pady=(5, 1))
        Weight_frame = tk.Frame(Workoutcard)
        Weight_frame.pack(pady=(0, 6))
        Weight_var = tk.StringVar(value="0.0")
        Weight_entry = tk.Spinbox(Weight_frame, from_=2.5, to=1000, increment=2.5, width=6, textvariable=Weight_var, justify="right")
        Weight_entry.pack(side="left")
        Weight_unit = tk.Label(Weight_frame, text="lbs", font=("Arial", 10, "bold"))
        Weight_unit.pack(side="left", padx=(1, 0))

        Reps_label = tk.Label(Workoutcard, text="Reps:", font=("Arial", 12, "underline"))
        Reps_label.pack(pady=(5, 1))
        Reps_frame = tk.Frame(Workoutcard)
        Reps_frame.pack(pady=(0, 6))
        Reps_var = tk.StringVar(value="0")
        Reps_entry = tk.Spinbox(Reps_frame, from_= 1, to=1000, increment=1, width=6, textvariable=Reps_var, justify="right")
        Reps_entry.pack(side="left")
        Reps_unit = tk.Label(Reps_frame, text="reps", font=("Arial", 10, "bold"))
        Reps_unit.pack(side="left", padx=(1, 0))

        Type_label = tk.Label(Workoutcard, text="Type:", font=("Arial", 12, "underline"))
        Type_label.pack(pady=(5, 1))
        Type_frame = tk.Frame(Workoutcard)
        Type_frame.pack(pady=(0, 5))
        Type_entry = ttk.Combobox(Type_frame, state="readonly", values=["Chest", "Back", "Legs", "Shoulders", "Arms", "Core"], width=27)
        Type_entry.pack(side="left")
        Type_unit = tk.Label(Type_frame, text="type", font=("Arial", 10, "bold"))
        Type_unit.pack(side="left", padx=(1, 0))

        Workoutdate_label = tk.Label(Workoutcard, text="Workout Date:", font=("Arial", 12, "underline"))
        Workoutdate_label.pack(pady=(5, 1))
        Workoutdate_frame = tk.Frame(Workoutcard)
        Workoutdate_frame.pack(pady=(0, 5))
        Workoutdate_var = tk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))
        Workoutdate_entry = tk.Entry(Workoutdate_frame, width=10, textvariable=Workoutdate_var, justify="right")
        Workoutdate_entry.pack(side="left")
        Workoutdate_unit = tk.Label(Workoutdate_frame, text="YYYY-MM-DD", font=("Arial", 10, "bold"))
        Workoutdate_unit.pack(side="left", padx=(1, 0))

        Workoutcard.pack(pady=5)
        
        ttk.Button(Workoutcard, text=" Add Workout", image=self.add_workout_icon, compound="left", width=0, padding=(2,2), command=add_workout).pack(pady=5)
        
        listbox = tk.Listbox(Workoutcard, width=50, height=6)
        listbox.pack(pady=(0, 5))
        
        ttk.Button(Workoutcard, text="   Refresh", image=self.refresh_icon, compound="left", width=0, padding=(2,2), command=load_workouts).pack(pady=5)

        # Set the on_show method to load exercises and workouts when the page is shown
        self.on_show = on_show

        # Checks whether a workout matches the name, type, weight, and reps limits.
        def workout_matches_filter(
            workout, name, ranges, workout_type="All Types"
        ):
            if name.strip().casefold() not in str(
                workout.get("workout_name", "")
            ).casefold():
                return False

            if (
                workout_type != "All Types"
                and workout_type.casefold()
                != str(workout.get("workout_type", "")).casefold()
            ):
                return False

            for field, (minimum, maximum) in ranges.items():
                if minimum is None and maximum is None:
                    continue

                try:
                    amount = (
                        float(workout[field])
                        if field == "weight"
                        else int(str(workout[field]).strip())
                    )
                except (KeyError, TypeError, ValueError):
                    return False

                if not 0 <= amount < float("inf"):
                    return False
                if minimum is not None and amount < minimum:
                    return False
                if maximum is not None and amount > maximum:
                    return False

            return True
        
        # Opens the filter window for the signed-in user
        def open_workout_filter():
            user = controller.current_user
            if user is None:
                messagebox.showwarning("Login Required", "Please log in first.")
                return

            dialog = tk.Toplevel(self)
            dialog.title("Filter Workouts")
            dialog.transient(self.winfo_toplevel())
            dialog.resizable(False, False)
            dialog.grab_set()
            panel = ttk.Frame(dialog, padding=16)
            panel.pack(fill="both", expand=True)
            ttk.Label(
                panel, text="Workout name contains:"
            ).grid(row=0, column=0, sticky="w")

            name_entry = ttk.Entry(panel, width=25)
            name_entry.grid(
                row=0, column=1, columnspan=2, sticky="ew", pady=6
            )
            ttk.Label(
                panel, text="Workout type:"
            ).grid(row=1, column=0, sticky="w")
            
            type_entry = ttk.Combobox(
                panel,
                state="readonly",
                width=25,
                values=["All Types", *Type_entry["values"]]
            )
            type_entry.set("All Types")
            type_entry.grid(
                row=1, column=1, columnspan=2, sticky="ew", pady=6
            )

            ttk.Label(panel, text="Minimum").grid(row=2, column=1)
            ttk.Label(panel, text="Maximum").grid(row=2, column=2)
            limits = {}

            for row, field in enumerate(("weight", "reps"), start=3):
                ttk.Label(
                    panel,
                    text="Weight (lbs)" if field == "weight" else "Reps"
                ).grid(row=row, column=0, sticky="w")

                minimum = ttk.Entry(panel, width=12)
                maximum = ttk.Entry(panel, width=12)
                minimum.grid(row=row, column=1, padx=4, pady=4)
                maximum.grid(row=row, column=2, padx=4, pady=4)
                limits[field] = (minimum, maximum)

            # Filter by the workout's recorded date.
            ttk.Label(panel, text="From (YYYY-MM-DD):").grid(row=5, column=0, sticky="w")

            start_date_entry = ttk.Entry(panel, width=12)
            start_date_entry.grid(row=5, column=1, columnspan=2, sticky="ew", pady=4)

            ttk.Label(panel, text="Through (YYYY-MM-DD):").grid(row=6, column=0, sticky="w")

            end_date_entry = ttk.Entry(panel, width=12)
            end_date_entry.grid(row=6, column=1, columnspan=2, sticky="ew", pady=4)

            ttk.Label(panel,text="Leave fields blank for no limit. All filters apply together.").grid(row=7, column=0, columnspan=3, pady=8)

            def apply_filter(show_all=False):
                ranges = {}
                # Weight allows decimals, reps require whole numbers
                # Blank fields mean no restriction

                start_date, end_date = None, None

                if not show_all:
                    try:
                        start_date, end_date = date_range(start_date_entry.get(), end_date_entry.get())
                    except ValueError as error:
                        messagebox.showwarning("Invalid Date Filter", str(error), parent=dialog)
                        return

                if not show_all:
                    try:
                        for field, entries in limits.items():
                            bounds = []
                            for entry in entries:
                                value = entry.get().strip()
                                if not value:
                                    bounds.append(None)
                                    continue
                                number = float(value) if field == "weight" else int(value)
                                if not 0 <= number < float("inf"):
                                    raise ValueError("Limits must be finite, nonnegative numbers.")
                                bounds.append(number)
                            minimum, maximum = bounds
                            if minimum is not None and maximum is not None and minimum > maximum:
                                raise ValueError(f"{field.title()}: minimum cannot exceed maximum.")
                            ranges[field] = (minimum, maximum)
                    except ValueError as error:
                        messagebox.showwarning(
                            "Invalid Filter",
                            "Enter numeric weight limits and whole-number reps, "
                            f"or leave them blank.\n{error}",
                            parent=dialog
                        )
                        return

                # Requests the current user's workouts
                success, data = Workout_Model.Get_Workouts(user_id=user["user_id"])
                if not success:
                    messagebox.showerror("Error", data, parent=dialog)
                    return
                
                # Display matching workouts without changing the saved workouts/records
                name = "" if show_all else name_entry.get()
                selected_type = "All Types" if show_all else type_entry.get()

                matches = [
                    workout for workout in data
                    if workout_matches_filter(
                        workout, name, ranges, selected_type
                    )
                    and match_date(
                        workout.get("workout_date"),
                        start_date,
                        end_date
                    )
                ]

                listbox.delete(0, tk.END)
                for workout in matches:
                    workout_info = (
                        f"{workout['workout_name']} - "
                        f"Weight: {workout['weight']}, "
                        f"Type: {workout['workout_type']}, "
                        f"Reps: {workout['reps']}, "
                        f"Date: {workout['workout_date']}"
                    )
                    listbox.insert(tk.END, workout_info)

                messagebox.showinfo(
                    "Workout Filter",
                    f"Showing {len(matches)} of {len(data)} workouts.",
                    parent=dialog
                )
                dialog.destroy()

            # Keyboard shortcuts
            buttons = ttk.Frame(panel)
            buttons.grid(row=8, column=0, columnspan=3, pady=6)
            ttk.Button(buttons, text="Apply Filter", command=apply_filter).pack(side="left", padx=4)
            ttk.Button(buttons, text="Show All Workouts", command=lambda: apply_filter(True)).pack(side="left", padx=4)
            ttk.Button(buttons, text="Cancel", command=dialog.destroy).pack(side="left", padx=4)
            dialog.bind("<Return>", lambda event: apply_filter())
            dialog.bind("<Escape>", lambda event: dialog.destroy())
            name_entry.focus_set()

        # Button to open the filter window
        ttk.Button(header, text="Filter Workouts", image=self.filter_icon, compound="left", command=open_workout_filter).pack(side="left", pady=10, padx=10)

class WorkoutProgressPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        self.home_icon = tk.PhotoImage(file="frontend/assets/home.png")
        self.logout_icon = tk.PhotoImage(file="frontend/assets/logout.png")
        self.refresh_icon = tk.PhotoImage(file="frontend/assets/refresh.png")
        self.save_icon = tk.PhotoImage(file="frontend/assets/save.png")

        header = tk.Frame(self)
        header.pack(side="top", fill="x")

        ttk.Button(
            header,
            text=" Home",
            image=self.home_icon,
            compound="left",
            width=0,
            padding=(2,2),
            command=lambda: controller.show_frame("HomePage")
        ).pack(side="left", pady=8, padx=10)

        ttk.Button(
            header,
            text="Logout ",
            image=self.logout_icon,
            compound="right",
            width=0,
            padding=(2,2),
            command=controller.logout
        ).pack(side="right", pady=10, padx=10)

        ttk.Label(
            self,
            text="Workout Progress - Last 30 Days",
            font=("Lucida Console", 20, "bold")
        ).pack(pady=(0, 8))

        goal_controls = ttk.Frame(self)
        goal_controls.pack(pady=(0, 5))

        Type_entry = ttk.Combobox(
            goal_controls,
            state="readonly",
            values=["Bench Press", "Squat", "Deadlift"],
            width=27
        )
        Type_entry.pack(side="left", padx=(0, 6))
        self.exercise_type = Type_entry

        self.goal_label = ttk.Label(
            goal_controls,
            text="Monthly total goal:"
        )
        self.goal_label.pack(side="left", padx=(0, 6))

        self.goal_text = tk.StringVar()
        self.goal_entry = ttk.Entry(
            goal_controls,
            width=12,
            textvariable=self.goal_text
        )
        self.goal_entry.pack(side="left", padx=4)

        ttk.Label(
            goal_controls,
            text="lbs"
        ).pack(side="left", padx=(0, 8))

        ttk.Button(
            goal_controls,
            text="Preview Goal",
            command=self.refresh_selected_graph
        ).pack(side="left", padx=4)

        ttk.Button(
            goal_controls,
            text=" Save Goal",
            image=self.save_icon,
            compound="left",
            width=0,
            padding=(2,2),
            command=self.save_workout_goal
        ).pack(side="left", padx=4)

        ttk.Button(
            goal_controls,
            text="Refresh",
            command=self.refresh_selected_graph
        ).pack(side="left", padx=4)

        self.status = ttk.Label(self, text="")
        self.status.pack(pady=5)

        progress_panel = ttk.LabelFrame(
            self,
            text="Last 30 Days",
            padding=20
        )
        progress_panel.pack(
            fill="both",
            expand=True,
            padx=24,
            pady=16
        )

        # Separate frames let us display one graph at a time
        self.graph_frames = {
            name: ttk.Frame(progress_panel)
            for name in ("Bench Press", "Squat", "Deadlift")
        }

        self.squat_graph = SquatGraph(self.graph_frames["Squat"])
        self.deadlift_graph = DeadliftGraph(self.graph_frames["Deadlift"])
        self.bench_graph = bench_graph_widget(self.graph_frames["Bench Press"], [], "Barbell Bench Press")

        self.bench_graph.pack(fill="both", expand=True)

        self.graphs = {
            "Squat": self.squat_graph,
            "Deadlift": self.deadlift_graph,
            "Bench Press": self.bench_graph
        }

        self.preview_goals = {}
        self.selected_exercise = None
        self.active_user_id = None

        # Dropdown names mapped to the exercise names stored in the database
        self.exercise_db_names = {
            "Bench Press": "Barbell Bench Press",
            "Squat": "Barbell Squat",
            "Deadlift": "Deadlift"
        }
        self.exercise_ids = {}  # Filled from GET /exercises the first time it is needed

        self.exercise_type.bind("<<ComboboxSelected>>", self.change_exercise)

        ttk.Label(
            self,
            text=(
                "Preview Goal draws the line only; "
                "Save Goal stores it for this exercise."
            )
        ).pack()

    def get_exercise_id(self, selected):
        # Looks up the selected lift's exercise_id, loading the list from the server once
        if not self.exercise_ids:
            success, data = Workout_Model.Get_Exercises()
            if not success:
                return None, data

            self.exercise_ids = {
                exercise["exercise_name"]: exercise["exercise_id"]
                for exercise in data
            }

        exercise_id = self.exercise_ids.get(self.exercise_db_names.get(selected))

        if exercise_id is None:
            return None, f"{selected} was not found in the exercise list."

        return exercise_id, None

    def load_saved_goal(self, selected):
        # Fills the goal box with the user's saved goal for this exercise, if there is one
        user = self.controller.current_user
        self.goal_text.set("")

        if user is None or selected not in self.exercise_db_names:
            return

        exercise_id, _ = self.get_exercise_id(selected)
        if exercise_id is None:
            return

        success, goal = Milestone_Model.Get_Workout_Goal(user["user_id"], exercise_id)

        if success and goal is not None:
            self.goal_text.set(f"{goal:g}")

    def save_workout_goal(self):
        user = self.controller.current_user

        if user is None:
            messagebox.showwarning("Not Logged In", "Please log in to save a goal.")
            return

        selected = self.exercise_type.get()

        if selected not in self.exercise_db_names:
            messagebox.showwarning("No Exercise", "Select an exercise first.")
            return

        validators = {
            "Squat": valid_squat_goal,
            "Deadlift": valid_deadlift_goal,
            "Bench Press": valid_bench_goal
        }

        try:
            text = self.goal_text.get().strip()
            if not text:
                raise ValueError("Goal is blank")
            goal = validators[selected](text)

        except (ValueError, OverflowError):
            messagebox.showwarning(
                "Invalid Goal",
                "Enter a positive finite goal to save."
            )
            return

        exercise_id, error = self.get_exercise_id(selected)

        if exercise_id is None:
            messagebox.showerror("Error", error)
            return

        milestone = Milestone_Model(
            user_id=user["user_id"],
            exercise_id=exercise_id,
            workout_goal=goal
        )
        success, message = milestone.Save_Workout_Goal()

        if not success:
            messagebox.showerror("Error", message)
            return

        messagebox.showinfo("Goal Saved", f"{selected} goal saved: {goal:g} lbs")
        self.refresh_selected_graph()

    def change_exercise(self, event=None):
        # Remembers each exercise's input without copying it to another lift
        if self.selected_exercise is not None:
            self.preview_goals[self.selected_exercise] = (self.goal_text.get())

        selected = self.exercise_type.get()
        self.selected_exercise = selected

        # Uses this session's typed goal if there is one, otherwise the saved goal
        if selected in self.preview_goals:
            self.goal_text.set(self.preview_goals[selected])
        else:
            self.load_saved_goal(selected)

        self.refresh_selected_graph()

    def refresh_selected_graph(self):
        user = self.controller.current_user

        if user is None:
            for graph in self.graphs.values():
                graph.clear("Please log in to view progress.")

            self.status.config(text="")
            return

        if self.active_user_id != user["user_id"]:
            self.preview_goals.clear()
            self.goal_text.set("")
            self.active_user_id = user["user_id"]

        selected = self.exercise_type.get()

        if selected not in self.graphs:
            self.status.config(text="Select an exercise.")
            return

        self.selected_exercise = selected

        # Hide the other graphs and display the selected one
        for name, frame in self.graph_frames.items():
            frame.pack_forget()

        self.graph_frames[selected].pack(fill="both", expand=True)
        graph = self.graphs[selected]

        self.goal_label.config(text=(
            "Estimated 1RM goal:" 
            if selected == "Bench Press"
            else "Daily total goal:"
            )
        )
        self.status.config(text="")

        validators = {
            "Squat": valid_squat_goal,
            "Deadlift": valid_deadlift_goal,
            "Bench Press": valid_bench_goal
        }

        # A blank goal displays the graph without a target line
        try:
            text = self.goal_text.get().strip()
            goal = validators[selected](text) if text else None

        except (ValueError, OverflowError):
            graph.clear("Enter a valid goal and click Refresh.")

            messagebox.showwarning(
                "Invalid Goal",
                "Enter a positive finite goal, or leave it blank."
            )
            return

        self.preview_goals[selected] = self.goal_text.get()
        graph.clear("Loading workouts...")

        success, data = Workout_Model.Get_Workouts(
            user_id=user["user_id"]
        )

        if not success:
            graph.clear(
                "Unable to load workouts. Click Refresh to retry."
            )
            self.status.config(text=str(data))
            return

        # Each graph keeps its existing calculation and update method
        if selected == "Bench Press":
            graph.workouts = data
            graph.goal = goal
            value, skipped = graph.update_graph()

            summary = (
                "No barbell bench press records in the last 30 days."
                if value is None
                else f"Best estimated bench 1RM: {value:g} lbs"
            )
        else:
            value, skipped = graph.update(data, goal)

            summary = (
                f"Today's total logged {selected.lower()} "
                f"weight: {value:g} lbs"
            )

        if skipped:
            summary += f" | {skipped} invalid record(s) skipped."

        self.status.config(text=summary)

    def on_show(self):
        # Clears old account data and load Squat whenever the page opens
        self.preview_goals.clear()
        self.goal_text.set("")
        self.selected_exercise = "Squat"
        self.exercise_type.set("Squat")

        user = self.controller.current_user
        self.active_user_id = user["user_id"] if user else None

        for graph in self.graphs.values():
            graph.clear("Select an exercise to load progress.")

        self.load_saved_goal("Squat")
        self.refresh_selected_graph()

class HomePage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        # Store the icons as instance variables to prevent them from being garbage collected
        self.home_icon = tk.PhotoImage(file="frontend/assets/home.png")
        self.logout_icon = tk.PhotoImage(file="frontend/assets/logout.png")

        # Create the header with a logout button
        header = tk.Frame(self)
        header.pack(side="top", fill="x")

        logout_button = ttk.Button(header, text="Logout ", image=self.logout_icon, compound="right",
                                   width=0, padding=(2,2), command=lambda: self.controller.logout())
        logout_button.pack(side="right", pady=10, padx=10)

        home_button = ttk.Button(header, text=" Home", image=self.home_icon, compound="left",
                                            width=0, padding=(2,2), command=lambda: controller.show_frame("HomePage"))
        home_button.pack(side="left", pady=10, padx=10)

        # Create the main content area with a welcome message and info cards
        home_label = ttk.Label(self, text="Ramakor-Frankenfit Dashboard", font=("Lucida Console", 20, "bold"))
        home_label.pack(pady=10)

        self.welcome_label = ttk.Label(self, text="")
        self.welcome_label.pack(pady=(0, 10))

        # Function to create an info card
        def make_info_card(parent, Title, Description, command):
            card = tk.Frame(parent, bd=2, relief="groove", padx=10, pady=10)
            title_label = tk.Label(card, text=Title, font=("Helvetica", 14, "bold", "underline"))
            title_label.pack(anchor="center")
            description_label = tk.Label(card, text=Description, wraplength=175, justify="center")
            description_label.pack(anchor="center")

            # Save the original background color of the card
            normal_bg = card.cget("bg")
            hover_bg = "#e0e0e0"

            # Change the background color on hover
            def on_enter(event):
                card.config(bg=hover_bg)
                title_label.config(bg=hover_bg)
                description_label.config(bg=hover_bg)

            def on_leave(event):
                # Wait until Tkinter has finished moving between child widgets before checking if the mouse is still inside the card
                card.after_idle(check_leave)

            def mouse_is_inside_card():
                x, y = card.winfo_pointerxy()
                widget = card.winfo_containing(x, y)

                while widget is not None:
                    if widget == card:
                        return True
                    widget = widget.master

                return False

            def check_leave():
                if not mouse_is_inside_card():
                    card.config(bg=normal_bg)
                    title_label.config(bg=normal_bg)
                    description_label.config(bg=normal_bg)

            # Make the whole card behave like a clickable button
            for widget in (card, title_label, description_label):
                widget.config(cursor="hand2")
                widget.bind("<Button-1>", lambda event: command())
                widget.bind("<Enter>", on_enter)
                widget.bind("<Leave>", on_leave)
                        
            return card

        # Create a frame to hold the info cards
        Info_display = tk.Frame(self)
        Info_display.pack(pady=20,fill="x")

        # Configure the grid layout for the info cards
        for i in range(3):
            Info_display.grid_columnconfigure(i, weight=1, uniform="cards")

        # Create the info cards
        Calorie_Card = make_info_card(Info_display, "Calorie Tracker", "Track your daily calorie intake and monitor your progress.", lambda:controller.show_frame("CaloriePage"))
        Calorie_Card.grid(row=0, column=0, padx=10, sticky="nsew")

        Workout_Card = make_info_card(Info_display, "Workout Planner", "Plan your workouts and stay on top of your fitness goals.", lambda:controller.show_frame("WorkoutPage"))
        Workout_Card.grid(row=0, column=1, padx=10, sticky="nsew")

        CalorieProgress_Card = make_info_card(Info_display, "Meal Progress", "Compare today's calories with your daily goal.", lambda:controller.show_frame("CalorieProgressPage"))
        CalorieProgress_Card.grid(row=0, column=2, padx=10, sticky="nsew")

        WorkoutProgress_Card = make_info_card(Info_display, "Workout Progress", "Track your strength gains and progress toward weight goals.", lambda:controller.show_frame("WorkoutProgressPage"))
        WorkoutProgress_Card.grid(row=1, column=1, padx=10, pady=10, sticky="nsew")

    # Greets the current signed user inside of the dashboard
    def on_show(self):
        user = self.controller.current_user
        if user is not None:
            self.welcome_label.config(text=f"Welcome, {user['name']}!")
        else:
            self.welcome_label.config(text="")

if __name__ == "__main__":
    app = MainApplication()
    app.mainloop()