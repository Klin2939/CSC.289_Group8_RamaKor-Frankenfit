import tkinter as tk
from tkinter import messagebox

# Login Functions (Entering User/Pass)

def login():
    username = username_entry.get()
    password = password_entry.get()
    if username == "" or password == "":
        messagebox.showwarning(
            "Missing Info",
            "Please enter a username and password."
        )
        return
    messagebox.showinfo(
        "Login",
        f"Login submitted for {username}."
    )


def create_account():
    messagebox.showinfo(
        "Create Account",
        "Under Development: Account creation will be added in a later update."
    )

# Main Window

root = tk.Tk()
root.title("RamaKor-Franken-Fit - Login")
root.geometry("420x520")
root.configure(bg="#24262d")
root.resizable(False, False)

# Login Card

card = tk.Frame(
    root,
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

# Username

username_label = tk.Label(
    card,
    text="Username",
    font=("Arial", 10),
    fg="#c8c8c8",
    bg="#292b2f"
)

username_label.pack(
    anchor="w",
    padx=15
)

username_entry = tk.Entry(
    card,
    font=("Arial", 11),
    bg="#202124",
    fg="#ffffff",
    insertbackground="#ffffff",
    relief="flat"
)

username_entry.pack(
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

root.bind("<Return>", lambda event: login())
username_entry.focus()
root.mainloop()