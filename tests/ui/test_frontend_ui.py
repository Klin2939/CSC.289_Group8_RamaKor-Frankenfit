import tkinter as tk
from tkinter import TclError

import pytest

from frontend import main as frontend_main

pytestmark = pytest.mark.ui


@pytest.fixture(autouse=True)
def mock_meal_api(monkeypatch):
    monkeypatch.setattr(
        frontend_main.Meal_Model,
        "Get_Meals",
        lambda user_id: (True, []),
    )
    monkeypatch.setattr(
        frontend_main.Workout_Model,
        "Get_Workouts",
        lambda user_id: (True, []),
    )


def descendants(widget):
    for child in widget.winfo_children():
        yield child
        yield from descendants(child)


def find_widget(widget, widget_type, text):
    for child in descendants(widget):
        if isinstance(child, widget_type):
            try:
                if str(child.cget("text")).strip() == text:
                    return child
            except TclError:
                pass
    raise AssertionError(f"Could not find {widget_type.__name__} with text {text!r}")


def entries_in(widget):
    return [
        child
        for child in descendants(widget)
        if isinstance(child, tk.Entry)
    ]


def widgets_of_type(widget, widget_type):
    return [
        child
        for child in descendants(widget)
        if isinstance(child, widget_type)
    ]


def open_workout_filter(app):
    find_widget(
        app.frames["WorkoutPage"],
        frontend_main.ttk.Button,
        "Filter Workouts",
    ).invoke()
    app.update()
    return widgets_of_type(app, tk.Toplevel)[0]


@pytest.fixture(scope="module")
def app():
    try:
        application = frontend_main.MainApplication()
    except TclError as exc:
        error = str(exc).lower()
        if "no display name" in error or "couldn't connect to display" in error:
            pytest.skip(f"Tkinter display is unavailable: {exc}")
        raise

    application.current_page = "LoginPage"
    for page_name, frame in application.frames.items():
        raise_frame = frame.tkraise

        def track_raise(*args, _page_name=page_name, _raise=raise_frame, **kwargs):
            result = _raise(*args, **kwargs)
            application.current_page = _page_name
            return result

        frame.tkraise = track_raise

    application.update()
    yield application
    application.destroy()


def reset_login(app):
    app.current_user = None
    app.show_frame("LoginPage")
    email_entry, password_entry = entries_in(app.frames["LoginPage"])
    email_entry.delete(0, tk.END)
    password_entry.delete(0, tk.END)
    return email_entry, password_entry


# Verify the Login page opens first and rejects empty email and password fields.
def test_app_starts_on_login_and_rejects_empty_credentials(app, monkeypatch):
    warnings = []
    monkeypatch.setattr(
        frontend_main.messagebox,
        "showwarning",
        lambda *args: warnings.append(args),
    )

    assert app.current_page == "LoginPage"

    login_button = find_widget(app.frames["LoginPage"], tk.Button, "Log in")
    login_button.invoke()

    assert app.current_page == "LoginPage"
    assert app.current_user is None
    assert warnings and warnings[0][0] == "Missing Info"


# Verify invalid credentials on the Login page do not open the homepage.
def test_login_failure_stays_on_login_screen(app, monkeypatch):
    email_entry, password_entry = reset_login(app)
    errors = []
    monkeypatch.setattr(
        frontend_main.messagebox,
        "showerror",
        lambda *args: errors.append(args),
    )
    monkeypatch.setattr(
        frontend_main.User_Model,
        "Login_User",
        lambda self: (False, {"error": "Invalid email or password"}),
    )

    email_entry.insert(0, "person@example.com")
    password_entry.insert(0, "wrong-password")
    find_widget(app.frames["LoginPage"], tk.Button, "Log in").invoke()

    assert app.current_page == "LoginPage"
    assert app.current_user is None
    assert errors and errors[0][0] == "Login Failed"


# Verify valid Login credentials open the homepage with the user's welcome message.
def test_successful_login_transitions_to_homepage(app, monkeypatch):
    email_entry, password_entry = reset_login(app)
    monkeypatch.setattr(
        frontend_main.messagebox,
        "showinfo",
        lambda *args: None,
    )
    monkeypatch.setattr(
        frontend_main.User_Model,
        "Login_User",
        lambda self: (
            True,
            {
                "user_id": 7,
                "name": "Test User",
                "email": "person@example.com",
            },
        ),
    )

    email_entry.insert(0, "person@example.com")
    password_entry.insert(0, "correct-password")
    find_widget(app.frames["LoginPage"], tk.Button, "Log in").invoke()

    assert app.current_page == "HomePage"
    assert app.current_user == {
        "user_id": 7,
        "name": "Test User",
        "email": "person@example.com",
    }
    assert app.frames["HomePage"].welcome_label.cget("text") == "Welcome, Test User!"
    assert password_entry.get() == ""


# Verify Login opens registration and the registration page can return to Login.
def test_create_account_returns_to_login(app):
    _, password_entry = reset_login(app)
    password_entry.insert(0, "temporary-password")
    find_widget(
        app.frames["LoginPage"],
        tk.Button,
        "Create account",
    ).invoke()

    assert app.current_page == "RegisterPage"

    find_widget(
        app.frames["RegisterPage"],
        frontend_main.ttk.Button,
        "Back to Login",
    ).invoke()

    assert app.current_page == "LoginPage"
    assert password_entry.get() == ""


# Verify homepage navigation to Calorie Tracker, return Home, and logout.
def test_homepage_calorie_navigation_and_logout(app, monkeypatch):
    monkeypatch.setattr(
        frontend_main.Meal_Model,
        "Get_Meals",
        lambda user_id: (True, []),
    )
    app.current_user = {
        "user_id": 7,
        "name": "Test User",
        "email": "person@example.com",
    }
    app.show_frame("HomePage")
    app.update()

    calorie_card_title = find_widget(
        app.frames["HomePage"],
        tk.Label,
        "Calorie Tracker",
    )
    calorie_card_title.event_generate("<Button-1>")
    app.update()

    assert app.current_page == "CaloriePage"
    assert find_widget(
        app.frames["CaloriePage"],
        frontend_main.ttk.Label,
        "Calorie Tracker",
    )

    find_widget(
        app.frames["CaloriePage"],
        frontend_main.ttk.Button,
        "Home",
    ).invoke()
    assert app.current_page == "HomePage"

    find_widget(app.frames["HomePage"], frontend_main.ttk.Button, "Logout").invoke()
    assert app.current_page == "LoginPage"
    assert app.current_user is None


# Verify the homepage redirects to Login when no user is signed in.
def test_homepage_redirects_to_login_without_user(app):
    reset_login(app)
    app.show_frame("HomePage")

    assert app.current_page == "LoginPage"
    assert app.current_user is None


# Verify the homepage opens the Workout Planner and its filter controls.
def test_homepage_workout_card_opens_workout_planner(app):
    app.current_user = {
        "user_id": 7,
        "name": "Test User",
        "email": "person@example.com",
    }
    app.show_frame("HomePage")

    workout_card_title = find_widget(
        app.frames["HomePage"],
        tk.Label,
        "Workout Planner",
    )
    workout_card_title.event_generate("<Button-1>")

    assert app.current_page == "WorkoutPage"
    assert find_widget(
        app.frames["WorkoutPage"],
        frontend_main.ttk.Label,
        "Workout Planner",
    )
    assert find_widget(
        app.frames["WorkoutPage"],
        frontend_main.ttk.Button,
        "Filter Workouts",
    )

    find_widget(
        app.frames["WorkoutPage"],
        frontend_main.ttk.Button,
        "Home",
    ).invoke()
    assert app.current_page == "HomePage"


# Verify workout filters combine case-insensitive name search and inclusive ranges.
def test_workout_filter_combines_name_reps_and_sets(app, monkeypatch):
    workouts = [
        {
            "workout_name": "Bench Press",
            "weight": 100,
            "sets": 3,
            "reps": 8,
        },
        {
            "workout_name": "Bench Press",
            "weight": 110,
            "sets": 4,
            "reps": 8,
        },
        {
            "workout_name": "Squat",
            "weight": 150,
            "sets": 3,
            "reps": 10,
        },
    ]
    monkeypatch.setattr(
        frontend_main.Workout_Model,
        "Get_Workouts",
        lambda user_id: (True, workouts),
    )
    monkeypatch.setattr(
        frontend_main.messagebox,
        "showinfo",
        lambda *args, **kwargs: None,
    )
    app.current_user = {
        "user_id": 7,
        "name": "Test User",
        "email": "person@example.com",
    }
    app.show_frame("WorkoutPage")
    app.update()

    dialog = open_workout_filter(app)
    filter_entries = widgets_of_type(dialog, frontend_main.ttk.Entry)
    for entry, value in zip(filter_entries, ("bench", "8", "8", "2", "3")):
        entry.insert(0, value)

    find_widget(dialog, frontend_main.ttk.Button, "Apply Filter").invoke()

    workout_list = widgets_of_type(
        app.frames["WorkoutPage"],
        tk.Listbox,
    )[0]
    assert workout_list.size() == 1
    assert workout_list.get(0) == (
        "Bench Press - Weight: 100, Sets: 3, Reps: 8"
    )
    assert not dialog.winfo_exists()


# Verify Show All Workouts ignores entered filters and reloads the full list.
def test_workout_filter_show_all_ignores_limits(app, monkeypatch):
    workouts = [
        {
            "workout_name": "Bench Press",
            "weight": 100,
            "sets": 3,
            "reps": 8,
        },
        {
            "workout_name": "Squat",
            "weight": 150,
            "sets": 4,
            "reps": 10,
        },
    ]
    monkeypatch.setattr(
        frontend_main.Workout_Model,
        "Get_Workouts",
        lambda user_id: (True, workouts),
    )
    monkeypatch.setattr(
        frontend_main.messagebox,
        "showinfo",
        lambda *args, **kwargs: None,
    )
    app.current_user = {
        "user_id": 7,
        "name": "Test User",
        "email": "person@example.com",
    }
    app.show_frame("WorkoutPage")
    app.update()

    dialog = open_workout_filter(app)
    filter_entries = widgets_of_type(dialog, frontend_main.ttk.Entry)
    for entry, value in zip(filter_entries, ("does not match", "invalid", "", "", "")):
        entry.insert(0, value)

    find_widget(
        dialog,
        frontend_main.ttk.Button,
        "Show All Workouts",
    ).invoke()

    workout_list = widgets_of_type(
        app.frames["WorkoutPage"],
        tk.Listbox,
    )[0]
    assert workout_list.size() == 2
    assert workout_list.get(0).startswith("Bench Press")
    assert workout_list.get(1).startswith("Squat")
    assert not dialog.winfo_exists()


# Verify invalid workout ranges keep the dialog open and report a warning.
@pytest.mark.parametrize(("minimum", "maximum"), [("9", "4"), ("2.5", "")])
def test_workout_filter_rejects_invalid_limits(app, monkeypatch, minimum, maximum):
    warnings = []
    monkeypatch.setattr(
        frontend_main.messagebox,
        "showwarning",
        lambda *args, **kwargs: warnings.append(args),
    )
    app.current_user = {
        "user_id": 7,
        "name": "Test User",
        "email": "person@example.com",
    }
    app.show_frame("WorkoutPage")
    app.update()

    dialog = open_workout_filter(app)
    filter_entries = widgets_of_type(dialog, frontend_main.ttk.Entry)
    filter_entries[1].insert(0, minimum)
    filter_entries[2].insert(0, maximum)

    find_widget(dialog, frontend_main.ttk.Button, "Apply Filter").invoke()

    assert warnings
    assert warnings[0][0] == "Invalid Filter"
    assert dialog.winfo_exists()
    dialog.destroy()


# Verify workout API errors are shown without closing the filter dialog.
def test_workout_filter_keeps_dialog_open_when_loading_fails(app, monkeypatch):
    errors = []
    monkeypatch.setattr(
        frontend_main.Workout_Model,
        "Get_Workouts",
        lambda user_id: (False, "Workout service unavailable"),
    )
    monkeypatch.setattr(
        frontend_main.messagebox,
        "showerror",
        lambda *args, **kwargs: errors.append(args),
    )
    app.current_user = {
        "user_id": 7,
        "name": "Test User",
        "email": "person@example.com",
    }
    app.show_frame("WorkoutPage")
    app.update()
    dialog = open_workout_filter(app)

    find_widget(dialog, frontend_main.ttk.Button, "Apply Filter").invoke()

    assert errors
    assert errors[0][0] == "Error"
    assert dialog.winfo_exists()
    dialog.destroy()


# Verify Calorie Tracker filters meals by name and macro range.
def test_calorie_tracker_filters_meals(app, monkeypatch):
    monkeypatch.setattr(
        frontend_main.Meal_Model,
        "Get_Meals",
        lambda user_id: (
            True,
            [
                {
                    "meal_name": "Chicken Bowl",
                    "carbs": 45,
                    "protein": 30,
                    "fat": 10,
                },
                {
                    "meal_name": "Oatmeal",
                    "carbs": 60,
                    "protein": 12,
                    "fat": 8,
                },
            ],
        ),
    )
    monkeypatch.setattr(
        frontend_main.messagebox,
        "showinfo",
        lambda *args, **kwargs: None,
    )
    app.current_user = {
        "user_id": 7,
        "name": "Test User",
        "email": "person@example.com",
    }
    app.show_frame("CaloriePage")
    app.update()

    find_widget(
        app.frames["CaloriePage"],
        frontend_main.ttk.Button,
        "Filter Meals",
    ).invoke()
    app.update()

    dialog = widgets_of_type(app, tk.Toplevel)[0]
    filter_entries = widgets_of_type(dialog, frontend_main.ttk.Entry)
    filter_entries[0].insert(0, "chicken")
    filter_entries[1].insert(0, "40")

    find_widget(dialog, frontend_main.ttk.Button, "Apply Filter").invoke()

    meal_list = widgets_of_type(app.frames["CaloriePage"], tk.Listbox)[0]
    assert meal_list.size() == 1
    assert meal_list.get(0).startswith("Chicken Bowl")


# Verify Calorie Tracker submits the meal name and macro spinbox values.
def test_calorie_tracker_adds_meal_from_form(app, monkeypatch):
    saved_meals = []
    monkeypatch.setattr(
        frontend_main.Meal_Model,
        "Save_Meal",
        lambda meal: (
            saved_meals.append(meal.get_mealinfo())
            or (True, "Meal added successfully")
        ),
    )
    monkeypatch.setattr(
        frontend_main.Meal_Model,
        "Get_Meals",
        lambda user_id: (
            True,
            [
                {
                    "meal_name": "Chicken Bowl",
                    "carbs": 45,
                    "protein": 30,
                    "fat": 10,
                }
            ],
        ),
    )
    monkeypatch.setattr(
        frontend_main.messagebox,
        "showinfo",
        lambda *args, **kwargs: None,
    )
    app.current_user = {
        "user_id": 7,
        "name": "Test User",
        "email": "person@example.com",
    }
    app.show_frame("CaloriePage")

    meal_name = entries_in(app.frames["CaloriePage"])[0]
    meal_name.insert(0, "Chicken Bowl")
    carbs, protein, fat = widgets_of_type(
        app.frames["CaloriePage"],
        tk.Spinbox,
    )
    for entry, amount in ((carbs, "45"), (protein, "30"), (fat, "10")):
        entry.delete(0, tk.END)
        entry.insert(0, amount)

    find_widget(
        app.frames["CaloriePage"],
        tk.Button,
        "Add Meal",
    ).invoke()

    assert saved_meals == [
        {
            "user_id": 7,
            "meal_name": "Chicken Bowl",
            "protein": 30.0,
            "carbs": 45.0,
            "fat": 10.0,
        }
    ]
    meal_list = widgets_of_type(app.frames["CaloriePage"], tk.Listbox)[0]
    assert meal_list.size() == 1
    assert meal_list.get(0).startswith("Chicken Bowl")


# Verify Calorie Tracker rejects an invalid nutrient range without closing filters.
def test_calorie_tracker_filter_rejects_reversed_range(app, monkeypatch):
    warnings = []
    monkeypatch.setattr(
        frontend_main.messagebox,
        "showwarning",
        lambda *args, **kwargs: warnings.append(args),
    )
    app.current_user = {
        "user_id": 7,
        "name": "Test User",
        "email": "person@example.com",
    }
    app.show_frame("CaloriePage")
    app.update()

    find_widget(
        app.frames["CaloriePage"],
        frontend_main.ttk.Button,
        "Filter Meals",
    ).invoke()
    app.update()

    dialog = widgets_of_type(app, tk.Toplevel)[0]
    filter_entries = widgets_of_type(dialog, frontend_main.ttk.Entry)
    filter_entries[1].insert(0, "50")
    filter_entries[2].insert(0, "10")

    find_widget(dialog, frontend_main.ttk.Button, "Apply Filter").invoke()

    assert warnings
    assert warnings[0][0] == "Invalid Filter"
    assert dialog.winfo_exists()
    dialog.destroy()
