import tkinter as tk
from tkinter import messagebox
from tkinter import ttk

# Create the main window
class MainApplication(tk.Tk):

    def __init__(self):
        super().__init__()
        self.title("RamaKor-Franken-Fit")
        self.geometry("720x480")

        container = tk.Frame(self)
        container.pack(fill="both", expand=True)
        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)

        self.frames = {}

        for Page in (LoginPage, RegisterPage, HomePage):
            page_name = Page.__name__
            frame = Page(parent=container, controller=self)
            self.frames[page_name] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        self.show_frame("LoginPage")

    def show_frame(self, page_name):
        frame = self.frames[page_name]
        frame.tkraise()

class LoginPage(tk.Frame):

    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        login_button = ttk.Button(self, text="Login", command=lambda: controller.show_frame("HomePage"))
        login_button.pack(pady=10)

class RegisterPage(tk.Frame):
    def __init__(self, parent, controller):
            super().__init__(parent)
            self.controller = controller

            register_button = ttk.Button(self, text="Register", command=lambda: controller.show_frame("LoginPage"))
            register_button.pack(pady=10)

class HomePage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        header = tk.Frame(self)
        header.pack(side="top", fill="x")

        logout_button = ttk.Button(header, text="Logout", 
                                   command=lambda: controller.show_frame("LoginPage"))
        logout_button.pack(side="right", pady=10, padx=10)

        home_label = ttk.Label(self, text="Welcome to the Home Page!")
        home_label.pack(pady=10)

        def make_info_card(parent, Title, Description):
            card = tk.Frame(parent, bd=2, relief="groove", padx=10, pady=10)
            title_label = ttk.Label(card, text=Title, font=("Helvetica", 14, "bold"))
            title_label.pack(anchor="w")
            description_label = ttk.Label(card, text=Description, wraplength=400)
            description_label.pack(anchor="w")
            return card

        Info_display = tk.Frame(self)
        Info_display.pack(pady=20,fill="x")

        for i in range(3):
            Info_display.grid_columnconfigure(i, weight=1)

        Calorie_Card = make_info_card(Info_display, "Calorie Tracker", "Track your daily calorie intake and monitor your progress.")
        Calorie_Card.grid(row=0, column=0, padx=10, sticky="ew")

        Workout_Card = make_info_card(Info_display, "Workout Planner", "Plan your workouts and stay on top of your fitness goals.")
        Workout_Card.grid(row=0, column=1, padx=10, sticky="ew")

        footer = tk.Frame(self)
        footer.pack(side="bottom", fill="x")

        ClorieTracker_button = ttk.Button(footer, text="Calorie Tracker", command=lambda: messagebox.showinfo("Calorie Tracker", "This feature is under development."))
        ClorieTracker_button.pack(side="left", pady=10, padx=10)

        WorkoutTracker_button = ttk.Button(footer, text="Workout Planner", command=lambda: messagebox.showinfo("Workout Planner", "This feature is under development."))
        WorkoutTracker_button.pack(side="right", pady=10, padx=10)















if __name__ == "__main__":
    app = MainApplication()
    app.mainloop()