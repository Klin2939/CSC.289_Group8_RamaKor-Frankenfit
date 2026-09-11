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
        
        home_label = ttk.Label(self, text="Welcome to the Home Page!")
        home_label.pack(pady=10)

        logout_button = ttk.Button(self, text="Logout", command=lambda: controller.show_frame("LoginPage"))
        logout_button.pack(pady=10)













if __name__ == "__main__":
    app = MainApplication()
    app.mainloop()