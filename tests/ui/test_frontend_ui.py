import tkinter as tk
from datetime import date, datetime, time, timedelta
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
    monkeypatch.setattr(
        frontend_main.Workout_Model,
        "Get_Exercises",
        lambda: (
            True,
            [
                {"exercise_id": 1, "exercise_name": "Bench Press"},
                {"exercise_id": 2, "exercise_name": "Squat"},
            ],
        ),
    )
    monkeypatch.setattr(
        frontend_main.Milestone_Model,
        "Get_Calorie_Goal",
        lambda user_id, day=None: (True, None),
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


def text_entries_in(widget):
    return [
        child
        for child in descendants(widget)
        if isinstance(child, frontend_main.ttk.Entry)
        and not isinstance(child, frontend_main.ttk.Combobox)
    ]


def open_workout_filter(ui_app):
    find_widget(
        ui_app.frames["WorkoutPage"],
        frontend_main.ttk.Button,
        "Filter Workouts",
    ).invoke()
    ui_app.update()
    return widgets_of_type(ui_app, tk.Toplevel)[0]


def fill_workout_form(ui_app, workout_date):
    dropdowns = widgets_of_type(
        ui_app.frames["WorkoutPage"],
        frontend_main.ttk.Combobox,
    )
    dropdowns[0].set("Bench Press")
    dropdowns[1].set("Chest")
    weight, reps = widgets_of_type(
        ui_app.frames["WorkoutPage"],
        tk.Spinbox,
    )
    weight.delete(0, tk.END)
    weight.insert(0, "102.5")
    reps.delete(0, tk.END)
    reps.insert(0, "8")
    date_entry = next(
        entry
        for entry in widgets_of_type(ui_app.frames["WorkoutPage"], tk.Entry)
        if int(entry.cget("width")) == 10
    )
    date_entry.delete(0, tk.END)
    date_entry.insert(0, workout_date)


@pytest.fixture(scope="module")
def ui_app():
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


def reset_login(ui_app):
    ui_app.current_user = None
    ui_app.show_frame("LoginPage")
    email_entry, password_entry = entries_in(ui_app.frames["LoginPage"])
    email_entry.delete(0, tk.END)
    password_entry.delete(0, tk.END)
    return email_entry, password_entry


# Verify the Login page opens first and rejects empty email and password fields.
def test_app_starts_on_login_and_rejects_empty_credentials(ui_app, monkeypatch):
    warnings = []
    monkeypatch.setattr(
        frontend_main.messagebox,
        "showwarning",
        lambda *args: warnings.append(args),
    )

    assert ui_app.current_page == "LoginPage"

    login_button = find_widget(ui_app.frames["LoginPage"], tk.Button, "Log in")
    login_button.invoke()

    assert ui_app.current_page == "LoginPage"
    assert ui_app.current_user is None
    assert warnings and warnings[0][0] == "Missing Info"


# Verify invalid credentials on the Login page do not open the homepage.
def test_login_failure_stays_on_login_screen(ui_app, monkeypatch):
    email_entry, password_entry = reset_login(ui_app)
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
    find_widget(ui_app.frames["LoginPage"], tk.Button, "Log in").invoke()

    assert ui_app.current_page == "LoginPage"
    assert ui_app.current_user is None
    assert errors and errors[0][0] == "Login Failed"


# Verify valid Login credentials open the homepage with the user's welcome message.
def test_successful_login_transitions_to_homepage(ui_app, monkeypatch):
    email_entry, password_entry = reset_login(ui_app)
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
    find_widget(ui_app.frames["LoginPage"], tk.Button, "Log in").invoke()

    assert ui_app.current_page == "HomePage"
    assert ui_app.current_user == {
        "user_id": 7,
        "name": "Test User",
        "email": "person@example.com",
    }
    assert ui_app.frames["HomePage"].welcome_label.cget("text") == "Welcome, Test User!"
    assert password_entry.get() == ""


# Verify Login opens registration and the registration page can return to Login.
def test_create_account_returns_to_login(ui_app):
    _, password_entry = reset_login(ui_app)
    password_entry.insert(0, "temporary-password")
    find_widget(
        ui_app.frames["LoginPage"],
        tk.Button,
        "Create account",
    ).invoke()

    assert ui_app.current_page == "RegisterPage"

    find_widget(
        ui_app.frames["RegisterPage"],
        frontend_main.ttk.Button,
        "Back to Login",
    ).invoke()

    assert ui_app.current_page == "LoginPage"
    assert password_entry.get() == ""


# Verify homepage navigation to Calorie Tracker, return Home, and logout.
def test_homepage_calorie_navigation_and_logout(ui_app, monkeypatch):
    monkeypatch.setattr(
        frontend_main.Meal_Model,
        "Get_Meals",
        lambda user_id: (True, []),
    )
    ui_app.current_user = {
        "user_id": 7,
        "name": "Test User",
        "email": "person@example.com",
    }
    ui_app.show_frame("HomePage")
    ui_app.update()

    calorie_card_title = find_widget(
        ui_app.frames["HomePage"],
        tk.Label,
        "Calorie Tracker",
    )
    calorie_card_title.event_generate("<Button-1>")
    ui_app.update()

    assert ui_app.current_page == "CaloriePage"
    assert find_widget(
        ui_app.frames["CaloriePage"],
        frontend_main.ttk.Label,
        "Calorie Tracker",
    )

    find_widget(
        ui_app.frames["CaloriePage"],
        frontend_main.ttk.Button,
        "Home",
    ).invoke()
    assert ui_app.current_page == "HomePage"

    find_widget(ui_app.frames["HomePage"], frontend_main.ttk.Button, "Logout").invoke()
    assert ui_app.current_page == "LoginPage"
    assert ui_app.current_user is None


# Verify the homepage redirects to Login when no user is signed in.
def test_homepage_redirects_to_login_without_user(ui_app):
    reset_login(ui_app)
    ui_app.show_frame("HomePage")

    assert ui_app.current_page == "LoginPage"
    assert ui_app.current_user is None


# Verify the homepage opens the Workout Planner and its filter controls.
def test_homepage_workout_card_opens_workout_planner(ui_app):
    ui_app.current_user = {
        "user_id": 7,
        "name": "Test User",
        "email": "person@example.com",
    }
    ui_app.show_frame("HomePage")

    workout_card_title = find_widget(
        ui_app.frames["HomePage"],
        tk.Label,
        "Workout Planner",
    )
    workout_card_title.event_generate("<Button-1>")

    assert ui_app.current_page == "WorkoutPage"
    assert find_widget(
        ui_app.frames["WorkoutPage"],
        frontend_main.ttk.Label,
        "Workout Planner",
    )
    assert find_widget(
        ui_app.frames["WorkoutPage"],
        frontend_main.ttk.Button,
        "Filter Workouts",
    )
    exercise_dropdown = widgets_of_type(
        ui_app.frames["WorkoutPage"],
        frontend_main.ttk.Combobox,
    )[0]
    assert exercise_dropdown["values"] == ("Bench Press", "Squat")

    find_widget(
        ui_app.frames["WorkoutPage"],
        frontend_main.ttk.Button,
        "Home",
    ).invoke()
    assert ui_app.current_page == "HomePage"


# Verify the Workout Progress dashboard card opens the graph page.
def test_homepage_workout_progress_card_opens_graph_page(ui_app):
    ui_app.current_user = {
        "user_id": 7,
        "name": "Test User",
        "email": "person@example.com",
    }
    ui_app.show_frame("HomePage")

    find_widget(
        ui_app.frames["HomePage"],
        tk.Label,
        "Workout Progress",
    ).event_generate("<Button-1>")
    ui_app.update()

    assert ui_app.current_page == "WorkoutProgressPage"
    find_widget(
        ui_app.frames["WorkoutProgressPage"],
        frontend_main.ttk.Label,
        "Workout Progress - Last 30 Days",
    )


# Verify the Meal Progress card opens the page and shows its setup controls.
def test_homepage_progress_card_opens_progress_page(ui_app):
    ui_app.current_user = {
        "user_id": 7,
        "name": "Test User",
        "email": "person@example.com",
    }
    ui_app.show_frame("HomePage")
    find_widget(
        ui_app.frames["HomePage"],
        tk.Label,
        "Meal Progress",
    ).event_generate("<Button-1>")
    ui_app.update()

    CalorieProgressPage = ui_app.frames["CalorieProgressPage"]
    assert ui_app.current_page == "CalorieProgressPage"
    find_widget(
        CalorieProgressPage,
        frontend_main.ttk.Label,
        "Daily Calorie Progress",
    )
    find_widget(
        CalorieProgressPage,
        frontend_main.ttk.Button,
        "Save Goal",
    )
    find_widget(
        CalorieProgressPage,
        frontend_main.ttk.Button,
        "Refresh",
    )
    assert widgets_of_type(CalorieProgressPage, frontend_main.ttk.Entry)
    assert isinstance(CalorieProgressPage.graph, frontend_main.CalorieGraph)

    find_widget(
        CalorieProgressPage,
        frontend_main.ttk.Button,
        "Home",
    ).invoke()
    assert ui_app.current_page == "HomePage"


# Verify the workout progress page loads the deadlift graph when selected.
def test_workout_progress_page_refreshes_deadlift_graph(ui_app, monkeypatch):
    today = date.today().isoformat()
    monkeypatch.setattr(
        frontend_main.Workout_Model,
        "Get_Workouts",
        lambda user_id: (
            True,
            [
                {
                    "workout_name": "Deadlift",
                    "workout_date": today,
                    "weight": 225,
                    "reps": 5,
                },
            ],
        ),
    )
    ui_app.current_user = {"user_id": 7}
    ui_app.show_frame("WorkoutProgressPage")
    page = ui_app.frames["WorkoutProgressPage"]
    page.exercise_type.set("Deadlift")

    find_widget(
        page,
        frontend_main.ttk.Button,
        "Refresh",
    ).invoke()

    assert page.status.cget("text") == (
        "Today's total logged deadlift weight: 225 lbs"
    )
    assert page.deadlift_graph.axes.get_title() == (
        "Deadlift Progress - Last 30 Days"
    )
    assert page.graph_frames["Deadlift"].winfo_manager() == "pack"
    assert page.graph_frames["Squat"].winfo_manager() == ""


# Verify saving and refreshing calorie progress updates the displayed graph.
def test_progress_page_saves_goal_and_refreshes_meals(ui_app, monkeypatch):
    saved_goals = []
    meals = []
    monkeypatch.setattr(
        frontend_main.Milestone_Model,
        "Save_Calorie_Goal",
        lambda model: (
            saved_goals.append(model.get_caloriegoal_info())
            or (True, "Calorie goal added successfully")
        ),
    )
    monkeypatch.setattr(
        frontend_main.Meal_Model,
        "Get_Meals",
        lambda user_id: (True, meals),
    )
    monkeypatch.setattr(
        frontend_main.messagebox,
        "showinfo",
        lambda *args, **kwargs: None,
    )
    ui_app.current_user = {
        "user_id": 7,
        "name": "Test User",
        "email": "person@example.com",
    }
    ui_app.show_frame("CalorieProgressPage")
    CalorieProgressPage = ui_app.frames["CalorieProgressPage"]
    CalorieProgressPage.goal_entry.insert(0, "2000")

    find_widget(
        CalorieProgressPage,
        frontend_main.ttk.Button,
        "Save Goal",
    ).invoke()

    assert saved_goals == [{"user_id": 7, "calorie_goal": 2000.0}]
    assert CalorieProgressPage.status.cget("text") == (
        "Today: 0 kcal / 2000 kcal goal (0%)"
    )

    meals.append(
        {
            "logged_at": datetime.now().astimezone().isoformat(),
            "calories": 500,
        }
    )
    find_widget(
        CalorieProgressPage,
        frontend_main.ttk.Button,
        "Refresh",
    ).invoke()

    assert CalorieProgressPage.status.cget("text") == (
        "Today: 500 kcal / 2000 kcal goal (25%)"
    )


# Verify workout filters combine name, type, weight, and reps.
def test_workout_filter_combines_name_type_weight_and_reps(ui_app, monkeypatch):
    workouts = [
        {
            "workout_name": "Bench Press",
            "weight": 100,
            "workout_type": "Chest",
            "reps": 8,
            "workout_date": "2026-10-19",
        },
        {
            "workout_name": "Bench Press",
            "weight": 110.5,
            "workout_type": "Back",
            "reps": 8,
            "workout_date": "2026-10-18",
        },
        {
            "workout_name": "Squat",
            "weight": 150,
            "workout_type": "Legs",
            "reps": 10,
            "workout_date": "2026-10-17",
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
    ui_app.current_user = {
        "user_id": 7,
        "name": "Test User",
        "email": "person@example.com",
    }
    ui_app.show_frame("WorkoutPage")
    ui_app.update()

    dialog = open_workout_filter(ui_app)
    filter_entries = text_entries_in(dialog)
    filter_entries[0].insert(0, "bench")
    type_filter = widgets_of_type(dialog, frontend_main.ttk.Combobox)[0]
    type_filter.set("Chest")
    filter_entries[1].insert(0, "99.5")
    filter_entries[2].insert(0, "100")
    filter_entries[3].insert(0, "8")
    filter_entries[4].insert(0, "8")

    find_widget(dialog, frontend_main.ttk.Button, "Apply Filter").invoke()

    workout_list = widgets_of_type(
        ui_app.frames["WorkoutPage"],
        tk.Listbox,
    )[0]
    assert workout_list.size() == 1
    assert workout_list.get(0) == (
        "Bench Press - Weight: 100, Type: Chest, Reps: 8, Date: 2026-10-19"
    )
    assert not dialog.winfo_exists()


# Verify workouts exactly on minimum and maximum weight/reps limits are included.
def test_workout_filter_includes_exact_numeric_boundaries(ui_app, monkeypatch):
    workouts = [
        {
            "workout_name": "Bench Press",
            "weight": 100,
            "workout_type": "Chest",
            "reps": 8,
            "workout_date": "2026-10-19",
        },
        {
            "workout_name": "Bench Press",
            "weight": 110,
            "workout_type": "Chest",
            "reps": 10,
            "workout_date": "2026-10-18",
        },
        {
            "workout_name": "Bench Press",
            "weight": 99.5,
            "workout_type": "Chest",
            "reps": 8,
            "workout_date": "2026-10-17",
        },
        {
            "workout_name": "Bench Press",
            "weight": 110.5,
            "workout_type": "Chest",
            "reps": 10,
            "workout_date": "2026-10-16",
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
    ui_app.current_user = {
        "user_id": 7,
        "name": "Test User",
        "email": "person@example.com",
    }
    ui_app.show_frame("WorkoutPage")
    ui_app.update()

    dialog = open_workout_filter(ui_app)
    filter_entries = text_entries_in(dialog)
    type_filter = widgets_of_type(dialog, frontend_main.ttk.Combobox)[0]
    type_filter.set("Chest")
    filter_entries[1].insert(0, "100")
    filter_entries[2].insert(0, "110")
    filter_entries[3].insert(0, "8")
    filter_entries[4].insert(0, "10")

    find_widget(dialog, frontend_main.ttk.Button, "Apply Filter").invoke()

    workout_list = widgets_of_type(
        ui_app.frames["WorkoutPage"],
        tk.Listbox,
    )[0]
    assert workout_list.size() == 2
    assert "Weight: 100," in workout_list.get(0)
    assert "Weight: 110," in workout_list.get(1)


# Verify workout date filters include only workouts in the selected range.
def test_workout_filter_by_date(ui_app, monkeypatch):
    today = date.today()
    workouts = [
        {
            "workout_name": "Bench Press",
            "weight": 100,
            "workout_type": "Chest",
            "reps": 8,
            "workout_date": today.isoformat(),
        },
        {
            "workout_name": "Squat",
            "weight": 150,
            "workout_type": "Legs",
            "reps": 10,
            "workout_date": (today - timedelta(days=1)).isoformat(),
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
    ui_app.current_user = {
        "user_id": 7,
        "name": "Test User",
        "email": "person@example.com",
    }
    ui_app.show_frame("WorkoutPage")
    ui_app.update()

    dialog = open_workout_filter(ui_app)
    filter_entries = text_entries_in(dialog)
    filter_entries[5].insert(0, today.isoformat())
    filter_entries[6].insert(0, today.isoformat())

    find_widget(dialog, frontend_main.ttk.Button, "Apply Filter").invoke()

    workout_list = widgets_of_type(
        ui_app.frames["WorkoutPage"],
        tk.Listbox,
    )[0]
    assert workout_list.size() == 1
    assert workout_list.get(0).startswith("Bench Press")


# Verify Show All Workouts ignores entered filters and reloads the full list.
def test_workout_filter_show_all_ignores_limits(ui_app, monkeypatch):
    workouts = [
        {
            "workout_name": "Bench Press",
            "weight": 100,
            "workout_type": "Chest",
            "reps": 8,
            "workout_date": "2026-10-19",
        },
        {
            "workout_name": "Squat",
            "weight": 150,
            "workout_type": "Legs",
            "reps": 10,
            "workout_date": "2026-10-18",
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
    ui_app.current_user = {
        "user_id": 7,
        "name": "Test User",
        "email": "person@example.com",
    }
    ui_app.show_frame("WorkoutPage")
    ui_app.update()

    dialog = open_workout_filter(ui_app)
    filter_entries = text_entries_in(dialog)
    filter_entries[0].insert(0, "does not match")
    filter_entries[1].insert(0, "invalid")
    for entry in filter_entries[2:]:
        entry.insert(0, "invalid")
    type_filter = widgets_of_type(dialog, frontend_main.ttk.Combobox)[0]
    type_filter.set("Chest")

    find_widget(
        dialog,
        frontend_main.ttk.Button,
        "Show All Workouts",
    ).invoke()

    workout_list = widgets_of_type(
        ui_app.frames["WorkoutPage"],
        tk.Listbox,
    )[0]
    assert workout_list.size() == 2
    assert workout_list.get(0).startswith("Bench Press")
    assert workout_list.get(1).startswith("Squat")
    assert not dialog.winfo_exists()


# Verify invalid workout ranges keep the dialog open and report a warning.
@pytest.mark.parametrize(
    ("minimum_index", "maximum_index", "minimum", "maximum"),
    [(1, 2, "9", "4"), (3, 4, "2.5", "")],
)
def test_workout_filter_rejects_invalid_limits(
    ui_app,
    monkeypatch,
    minimum_index,
    maximum_index,
    minimum,
    maximum,
):
    warnings = []
    monkeypatch.setattr(
        frontend_main.messagebox,
        "showwarning",
        lambda *args, **kwargs: warnings.append(args),
    )
    ui_app.current_user = {
        "user_id": 7,
        "name": "Test User",
        "email": "person@example.com",
    }
    ui_app.show_frame("WorkoutPage")
    ui_app.update()

    dialog = open_workout_filter(ui_app)
    filter_entries = text_entries_in(dialog)
    filter_entries[minimum_index].insert(0, minimum)
    filter_entries[maximum_index].insert(0, maximum)

    find_widget(dialog, frontend_main.ttk.Button, "Apply Filter").invoke()

    assert warnings
    assert warnings[0][0] == "Invalid Filter"
    assert dialog.winfo_exists()
    dialog.destroy()


# Verify workout API errors are shown without closing the filter dialog.
def test_workout_filter_keeps_dialog_open_when_loading_fails(ui_app, monkeypatch):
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
    ui_app.current_user = {
        "user_id": 7,
        "name": "Test User",
        "email": "person@example.com",
    }
    ui_app.show_frame("WorkoutPage")
    ui_app.update()
    dialog = open_workout_filter(ui_app)

    find_widget(dialog, frontend_main.ttk.Button, "Apply Filter").invoke()

    assert errors
    assert errors[0][0] == "Error"
    assert dialog.winfo_exists()
    dialog.destroy()


# Verify the workout form submits the selected exercise, type, weight, reps, and date.
def test_workout_form_submits_selected_workout_data(ui_app, monkeypatch):
    saved_workouts = []
    monkeypatch.setattr(
        frontend_main.Workout_Model,
        "Save_Workout",
        lambda workout: (
            saved_workouts.append(workout.get_workoutinfo())
            or (True, "Workout created successfully")
        ),
    )
    monkeypatch.setattr(
        frontend_main.messagebox,
        "showinfo",
        lambda *args, **kwargs: None,
    )
    ui_app.current_user = {
        "user_id": 7,
        "name": "Test User",
        "email": "person@example.com",
    }
    ui_app.show_frame("WorkoutPage")
    ui_app.update()
    workout_day = frontend_main.date.today().isoformat()
    fill_workout_form(ui_app, workout_day)

    find_widget(
        ui_app.frames["WorkoutPage"],
        frontend_main.ttk.Button,
        "Add Workout",
    ).invoke()

    assert saved_workouts == [
        {
            "user_id": 7,
            "exercise_id": 1,
            "workout_type": "Chest",
            "weight": 102.5,
            "reps": 8,
            "workout_date": workout_day,
        }
    ]


# Verify valid leap-day dates are accepted by the workout form.
def test_workout_form_accepts_leap_day(ui_app, monkeypatch):
    saved_workouts = []
    monkeypatch.setattr(
        frontend_main.Workout_Model,
        "Save_Workout",
        lambda workout: (
            saved_workouts.append(workout.get_workoutinfo())
            or (True, "Workout created successfully")
        ),
    )
    monkeypatch.setattr(
        frontend_main.messagebox,
        "showinfo",
        lambda *args, **kwargs: None,
    )
    ui_app.current_user = {
        "user_id": 7,
        "name": "Test User",
        "email": "person@example.com",
    }
    ui_app.show_frame("WorkoutPage")
    ui_app.update()
    fill_workout_form(ui_app, "2024-02-29")

    find_widget(
        ui_app.frames["WorkoutPage"],
        frontend_main.ttk.Button,
        "Add Workout",
    ).invoke()

    assert len(saved_workouts) == 1
    assert saved_workouts[0]["workout_date"] == "2024-02-29"


# Verify the current form requires a workout type even though the API allows None.
def test_workout_form_requires_type_selection(ui_app, monkeypatch):
    warnings = []
    saved_workouts = []
    monkeypatch.setattr(
        frontend_main.Workout_Model,
        "Save_Workout",
        lambda workout: saved_workouts.append(workout),
    )
    monkeypatch.setattr(
        frontend_main.messagebox,
        "showwarning",
        lambda *args, **kwargs: warnings.append(args),
    )
    ui_app.current_user = {
        "user_id": 7,
        "name": "Test User",
        "email": "person@example.com",
    }
    ui_app.show_frame("WorkoutPage")
    ui_app.update()
    fill_workout_form(ui_app, frontend_main.date.today().isoformat())
    widgets_of_type(
        ui_app.frames["WorkoutPage"],
        frontend_main.ttk.Combobox,
    )[1].set("")

    find_widget(
        ui_app.frames["WorkoutPage"],
        frontend_main.ttk.Button,
        "Add Workout",
    ).invoke()

    assert warnings
    assert warnings[0][0] == "Missing Info"
    assert saved_workouts == []


# Verify malformed workout dates are rejected before a workout is saved.
@pytest.mark.parametrize(
    "workout_date",
    [
        "2026-02-29",
        (date.today() + timedelta(days=1)).isoformat(),
    ],
)
def test_workout_form_rejects_invalid_or_future_date(
    ui_app,
    monkeypatch,
    workout_date,
):
    errors = []
    saved_workouts = []
    monkeypatch.setattr(
        frontend_main.Workout_Model,
        "Save_Workout",
        lambda workout: saved_workouts.append(workout),
    )
    monkeypatch.setattr(
        frontend_main.messagebox,
        "showerror",
        lambda *args, **kwargs: errors.append(args),
    )
    ui_app.current_user = {
        "user_id": 7,
        "name": "Test User",
        "email": "person@example.com",
    }
    ui_app.show_frame("WorkoutPage")
    ui_app.update()
    fill_workout_form(ui_app, workout_date)

    find_widget(
        ui_app.frames["WorkoutPage"],
        frontend_main.ttk.Button,
        "Add Workout",
    ).invoke()

    assert errors
    assert errors[0][0] == "Invalid Date"
    assert saved_workouts == []


# Verify exercise lookup failures are surfaced and block workout submissions.
@pytest.mark.parametrize(
    "exercise_result",
    [
        (True, []),
        (False, "Workout service unavailable"),
    ],
)
def test_workout_form_handles_empty_or_unavailable_exercises(
    ui_app,
    monkeypatch,
    exercise_result,
):
    errors = []
    saved_workouts = []
    monkeypatch.setattr(
        frontend_main.Workout_Model,
        "Get_Exercises",
        lambda: exercise_result,
    )
    monkeypatch.setattr(
        frontend_main.Workout_Model,
        "Save_Workout",
        lambda workout: saved_workouts.append(workout),
    )
    monkeypatch.setattr(
        frontend_main.messagebox,
        "showerror",
        lambda *args, **kwargs: errors.append(args),
    )
    monkeypatch.setattr(
        frontend_main.messagebox,
        "showwarning",
        lambda *args, **kwargs: errors.append(args),
    )
    ui_app.current_user = {
        "user_id": 7,
        "name": "Test User",
        "email": "person@example.com",
    }
    ui_app.show_frame("WorkoutPage")
    ui_app.update()
    dropdowns = widgets_of_type(
        ui_app.frames["WorkoutPage"],
        frontend_main.ttk.Combobox,
    )
    if exercise_result[0]:
        assert not dropdowns[0]["values"]
    dropdowns[1].set("Chest")
    weight, reps = widgets_of_type(
        ui_app.frames["WorkoutPage"],
        tk.Spinbox,
    )
    weight.delete(0, tk.END)
    weight.insert(0, "50")
    reps.delete(0, tk.END)
    reps.insert(0, "8")

    find_widget(
        ui_app.frames["WorkoutPage"],
        frontend_main.ttk.Button,
        "Add Workout",
    ).invoke()

    assert saved_workouts == []
    assert errors


# Verify Calorie Tracker filters meals by name and macro range.
def test_calorie_tracker_filters_meals(ui_app, monkeypatch):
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
                    "calories": 390,
                },
                {
                    "meal_name": "Oatmeal",
                    "carbs": 60,
                    "protein": 12,
                    "fat": 8,
                    "calories": 360,
                },
            ],
        ),
    )
    monkeypatch.setattr(
        frontend_main.messagebox,
        "showinfo",
        lambda *args, **kwargs: None,
    )
    ui_app.current_user = {
        "user_id": 7,
        "name": "Test User",
        "email": "person@example.com",
    }
    ui_app.show_frame("CaloriePage")
    ui_app.update()

    find_widget(
        ui_app.frames["CaloriePage"],
        frontend_main.ttk.Button,
        "Filter Meals",
    ).invoke()
    ui_app.update()

    dialog = widgets_of_type(ui_app, tk.Toplevel)[0]
    filter_entries = text_entries_in(dialog)
    filter_entries[0].insert(0, "chicken")
    filter_entries[1].insert(0, "40")
    filter_entries[7].insert(0, "390")
    filter_entries[8].insert(0, "390")

    find_widget(dialog, frontend_main.ttk.Button, "Apply Filter").invoke()

    meal_list = widgets_of_type(ui_app.frames["CaloriePage"], tk.Listbox)[0]
    assert meal_list.size() == 1
    assert meal_list.get(0).startswith("Chicken Bowl")


# Verify meal date filters include meals on the selected local calendar day.
def test_calorie_tracker_filters_meals_by_local_date(ui_app, monkeypatch):
    today = date.today()
    yesterday = today - timedelta(days=1)
    local_timezone = datetime.now().astimezone().tzinfo
    meals = [
        {
            "meal_name": "Today meal",
            "carbs": 30,
            "protein": 20,
            "fat": 10,
            "calories": 290,
            "logged_at": datetime.combine(
                today,
                time(hour=12),
                tzinfo=local_timezone,
            ).isoformat(),
        },
        {
            "meal_name": "Yesterday meal",
            "carbs": 30,
            "protein": 20,
            "fat": 10,
            "calories": 290,
            "logged_at": datetime.combine(
                yesterday,
                time(hour=12),
                tzinfo=local_timezone,
            ).isoformat(),
        },
    ]
    monkeypatch.setattr(
        frontend_main.Meal_Model,
        "Get_Meals",
        lambda user_id: (True, meals),
    )
    monkeypatch.setattr(
        frontend_main.messagebox,
        "showinfo",
        lambda *args, **kwargs: None,
    )
    ui_app.current_user = {
        "user_id": 7,
        "name": "Test User",
        "email": "person@example.com",
    }
    ui_app.show_frame("CaloriePage")
    ui_app.update()

    find_widget(
        ui_app.frames["CaloriePage"],
        frontend_main.ttk.Button,
        "Filter Meals",
    ).invoke()
    ui_app.update()

    dialog = widgets_of_type(ui_app, tk.Toplevel)[0]
    filter_entries = text_entries_in(dialog)
    filter_entries[9].insert(0, today.isoformat())
    filter_entries[10].insert(0, today.isoformat())

    find_widget(dialog, frontend_main.ttk.Button, "Apply Filter").invoke()

    meal_list = widgets_of_type(ui_app.frames["CaloriePage"], tk.Listbox)[0]
    assert meal_list.size() == 1
    assert meal_list.get(0).startswith("Today meal")


# Verify Calorie Tracker submits the meal name and macro spinbox values.
def test_calorie_tracker_adds_meal_from_form(ui_app, monkeypatch):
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
    ui_app.current_user = {
        "user_id": 7,
        "name": "Test User",
        "email": "person@example.com",
    }
    ui_app.show_frame("CaloriePage")

    meal_name = entries_in(ui_app.frames["CaloriePage"])[0]
    meal_name.insert(0, "Chicken Bowl")
    carbs, protein, fat = widgets_of_type(
        ui_app.frames["CaloriePage"],
        tk.Spinbox,
    )
    for entry, amount in ((carbs, "45"), (protein, "30"), (fat, "10")):
        entry.delete(0, tk.END)
        entry.insert(0, amount)

    find_widget(
        ui_app.frames["CaloriePage"],
        frontend_main.ttk.Button,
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
    meal_list = widgets_of_type(ui_app.frames["CaloriePage"], tk.Listbox)[0]
    assert meal_list.size() == 1
    assert meal_list.get(0).startswith("Chicken Bowl")


# Verify Calorie Tracker rejects an invalid nutrient range without closing filters.
def test_calorie_tracker_filter_rejects_reversed_range(ui_app, monkeypatch):
    warnings = []
    monkeypatch.setattr(
        frontend_main.messagebox,
        "showwarning",
        lambda *args, **kwargs: warnings.append(args),
    )
    ui_app.current_user = {
        "user_id": 7,
        "name": "Test User",
        "email": "person@example.com",
    }
    ui_app.show_frame("CaloriePage")
    ui_app.update()

    find_widget(
        ui_app.frames["CaloriePage"],
        frontend_main.ttk.Button,
        "Filter Meals",
    ).invoke()
    ui_app.update()

    dialog = widgets_of_type(ui_app, tk.Toplevel)[0]
    filter_entries = text_entries_in(dialog)
    filter_entries[1].insert(0, "50")
    filter_entries[2].insert(0, "10")

    find_widget(dialog, frontend_main.ttk.Button, "Apply Filter").invoke()

    assert warnings
    assert warnings[0][0] == "Invalid Filter"
    assert dialog.winfo_exists()
    dialog.destroy()


# Verify calorie limits reject negative, non-numeric, and reversed values.
@pytest.mark.parametrize(
    ("minimum", "maximum"),
    [
        ("-1", ""),
        ("not-a-number", ""),
        ("400", "390"),
    ],
)
def test_calorie_tracker_filter_rejects_invalid_calorie_limits(
    ui_app,
    monkeypatch,
    minimum,
    maximum,
):
    warnings = []
    monkeypatch.setattr(
        frontend_main.messagebox,
        "showwarning",
        lambda *args, **kwargs: warnings.append(args),
    )
    ui_app.current_user = {
        "user_id": 7,
        "name": "Test User",
        "email": "person@example.com",
    }
    ui_app.show_frame("CaloriePage")
    ui_app.update()

    find_widget(
        ui_app.frames["CaloriePage"],
        frontend_main.ttk.Button,
        "Filter Meals",
    ).invoke()
    ui_app.update()
    dialog = widgets_of_type(ui_app, tk.Toplevel)[0]
    filter_entries = text_entries_in(dialog)
    filter_entries[7].insert(0, minimum)
    filter_entries[8].insert(0, maximum)

    find_widget(dialog, frontend_main.ttk.Button, "Apply Filter").invoke()

    assert warnings
    assert warnings[0][0] == "Invalid Filter"
    assert dialog.winfo_exists()
    dialog.destroy()


# Verify registration validates input, saves a user, and returns to Login.
def test_registration_form_validates_saves_and_returns_to_login(ui_app, monkeypatch):
    warnings = []
    errors = []
    infos = []
    save_results = iter(
        [
            (False, "Email is already registered"),
            (True, "User registered successfully"),
        ]
    )
    saved_users = []
    monkeypatch.setattr(
        frontend_main.User_Model,
        "Save_User",
        lambda user: (
            saved_users.append(user.get_userinfo())
            or next(save_results)
        ),
    )
    monkeypatch.setattr(
        frontend_main.messagebox,
        "showwarning",
        lambda *args, **kwargs: warnings.append(args),
    )
    monkeypatch.setattr(
        frontend_main.messagebox,
        "showerror",
        lambda *args, **kwargs: errors.append(args),
    )
    monkeypatch.setattr(
        frontend_main.messagebox,
        "showinfo",
        lambda *args, **kwargs: infos.append(args),
    )

    ui_app.show_frame("RegisterPage")
    page = ui_app.frames["RegisterPage"]
    name, email, password, verify = entries_in(page)
    create_button = find_widget(page, tk.Button, "Create account")

    create_button.invoke()
    assert warnings[-1][0] == "Missing Info"
    assert saved_users == []

    name.insert(0, "Test User")
    email.insert(0, "person@example.com")
    password.insert(0, "first-password")
    verify.insert(0, "different-password")
    create_button.invoke()
    assert warnings[-1][0] == "Password Mismatch"
    assert saved_users == []

    verify.delete(0, tk.END)
    verify.insert(0, "first-password")
    create_button.invoke()
    assert errors[-1][0] == "Registration Failed"
    assert ui_app.current_page == "RegisterPage"

    create_button.invoke()
    assert saved_users == [
        {
            "name": "Test User",
            "email": "person@example.com",
            "password": "first-password",
        },
        {
            "name": "Test User",
            "email": "person@example.com",
            "password": "first-password",
        },
    ]
    assert ui_app.current_page == "LoginPage"
    assert infos[-1][0] == "Account Created"
    assert all(entry.get() == "" for entry in (name, email, password, verify))


# Verify the calorie form reports validation and save errors.
def test_calorie_form_reports_validation_and_save_errors(ui_app, monkeypatch):
    warnings = []
    errors = []
    saved_meals = []
    monkeypatch.setattr(
        frontend_main.Meal_Model,
        "Save_Meal",
        lambda meal: (
            saved_meals.append(meal.get_mealinfo())
            or (False, "Meal service unavailable")
        ),
    )
    monkeypatch.setattr(
        frontend_main.messagebox,
        "showwarning",
        lambda *args, **kwargs: warnings.append(args),
    )
    monkeypatch.setattr(
        frontend_main.messagebox,
        "showerror",
        lambda *args, **kwargs: errors.append(args),
    )
    ui_app.current_user = {"user_id": 7, "name": "Test User"}
    ui_app.show_frame("CaloriePage")
    page = ui_app.frames["CaloriePage"]
    meal_name = entries_in(page)[0]
    add_button = find_widget(page, frontend_main.ttk.Button, "Add Meal")

    add_button.invoke()
    assert warnings[-1][0] == "Missing Info"

    carbs, protein, fat = widgets_of_type(page, tk.Spinbox)
    values = {"meal_name": "Lunch", "carbs": "not-a-number", "protein": "20", "fat": "10"}
    monkeypatch.setattr(meal_name, "get", lambda: values["meal_name"])
    monkeypatch.setattr(carbs, "get", lambda: values["carbs"])
    monkeypatch.setattr(protein, "get", lambda: values["protein"])
    monkeypatch.setattr(fat, "get", lambda: values["fat"])
    add_button.invoke()
    assert errors[-1][0] == "Invalid Input"
    assert saved_meals == []

    values["carbs"] = "30"
    add_button.invoke()
    assert errors[-1][0] == "Error"
    assert saved_meals == [
        {
            "user_id": 7,
            "meal_name": "Lunch",
            "protein": 20.0,
            "carbs": 30.0,
            "fat": 10.0,
        }
    ]


# Verify calorie progress handles missing users, load failures, and goal errors.
def test_calorie_progress_handles_missing_user_load_failure_and_goal_errors(
    ui_app,
    monkeypatch,
):
    warnings = []
    errors = []
    monkeypatch.setattr(
        frontend_main.messagebox,
        "showwarning",
        lambda *args, **kwargs: warnings.append(args),
    )
    monkeypatch.setattr(
        frontend_main.messagebox,
        "showerror",
        lambda *args, **kwargs: errors.append(args),
    )
    page = ui_app.frames["CalorieProgressPage"]

    ui_app.current_user = None
    page.on_show()
    assert page.graph.axes.texts[0].get_text() == (
        "Please log in to view progress."
    )

    ui_app.current_user = {"user_id": 7, "name": "Test User"}
    monkeypatch.setattr(
        frontend_main.Meal_Model,
        "Get_Meals",
        lambda user_id: (False, "Meal service unavailable"),
    )
    page.on_show()
    assert page.status.cget("text") == "Meal service unavailable"

    page.goal_text.set("not-a-number")
    find_widget(page, frontend_main.ttk.Button, "Save Goal").invoke()
    assert warnings[-1][0] == "Invalid goal"

    page.goal_text.set("2000")
    monkeypatch.setattr(
        frontend_main.Milestone_Model,
        "Save_Calorie_Goal",
        lambda model: (False, "Goal service unavailable"),
    )
    find_widget(page, frontend_main.ttk.Button, "Save Goal").invoke()
    assert errors[-1][0] == "Error"


# Verify workout progress handles login validation and load errors.
def test_workout_progress_handles_login_validation_and_load_errors(
    ui_app,
    monkeypatch,
):
    warnings = []
    monkeypatch.setattr(
        frontend_main.messagebox,
        "showwarning",
        lambda *args, **kwargs: warnings.append(args),
    )
    page = ui_app.frames["WorkoutProgressPage"]

    ui_app.current_user = None
    page.refresh_selected_graph()
    assert all(
        graph.axes.texts[0].get_text() == "Please log in to view progress."
        for graph in page.graphs.values()
        if hasattr(graph, "axes")
    )

    ui_app.current_user = {"user_id": 7, "name": "Test User"}
    page.exercise_type.set("Select an exercise")
    page.refresh_selected_graph()
    assert page.status.cget("text") == "Select an exercise."

    page.exercise_type.set("Bench Press")
    page.goal_text.set("not-a-number")
    page.refresh_selected_graph()
    assert warnings[-1][0] == "Invalid Goal"

    page.goal_text.set("")
    monkeypatch.setattr(
        frontend_main.Workout_Model,
        "Get_Workouts",
        lambda user_id: (False, "Workout service unavailable"),
    )
    page.refresh_selected_graph()
    assert page.status.cget("text") == "Workout service unavailable"


# Verify workout progress saves goals and keeps each exercise preview separate.
def test_workout_progress_saves_goals_and_keeps_each_preview_separate(
    ui_app,
    monkeypatch,
):
    saved_goals = []
    infos = []
    monkeypatch.setattr(
        frontend_main.Workout_Model,
        "Get_Workouts",
        lambda user_id: (True, []),
    )
    monkeypatch.setattr(
        frontend_main.Workout_Model,
        "Get_Exercises",
        lambda: (
            True,
            [
                {"exercise_id": 1, "exercise_name": "Barbell Bench Press"},
                {"exercise_id": 2, "exercise_name": "Barbell Squat"},
            ],
        ),
    )
    monkeypatch.setattr(
        frontend_main.Milestone_Model,
        "Get_Workout_Goal",
        lambda user_id, exercise_id: (True, None),
    )
    monkeypatch.setattr(
        frontend_main.Milestone_Model,
        "Save_Workout_Goal",
        lambda model: (
            saved_goals.append(model.get_workoutgoal_info())
            or (True, "Workout goal added successfully")
        ),
    )
    monkeypatch.setattr(
        frontend_main.messagebox,
        "showinfo",
        lambda *args, **kwargs: infos.append(args),
    )
    ui_app.current_user = {"user_id": 7, "name": "Test User"}
    ui_app.frames["WorkoutProgressPage"].exercise_ids.clear()
    ui_app.show_frame("WorkoutProgressPage")
    page = ui_app.frames["WorkoutProgressPage"]
    page.exercise_type.set("Bench Press")
    page.change_exercise()
    assert page.get_exercise_id("Bench Press") == (1, None)
    page.goal_text.set("200")
    page.save_workout_goal()

    assert saved_goals == [
        {"user_id": 7, "exercise_id": 1, "workout_goal": 200.0}
    ]
    assert infos[-1][0] == "Goal Saved"
    assert page.status.cget("text") == (
        "No barbell bench press records in the last 30 days."
    )

    page.goal_text.set("220")
    page.exercise_type.set("Squat")
    page.change_exercise()
    assert page.goal_text.get() == ""
    page.goal_text.set("300")
    page.exercise_type.set("Bench Press")
    page.change_exercise()
    assert page.goal_text.get() == "220"
    assert page.preview_goals["Squat"] == "300"


# Verify workout progress reports missing exercises and save failures.
def test_workout_progress_reports_missing_exercise_and_save_failure(
    ui_app,
    monkeypatch,
):
    warnings = []
    errors = []
    monkeypatch.setattr(
        frontend_main.messagebox,
        "showwarning",
        lambda *args, **kwargs: warnings.append(args),
    )
    monkeypatch.setattr(
        frontend_main.messagebox,
        "showerror",
        lambda *args, **kwargs: errors.append(args),
    )
    ui_app.current_user = {"user_id": 7, "name": "Test User"}
    ui_app.show_frame("WorkoutProgressPage")
    page = ui_app.frames["WorkoutProgressPage"]

    page.exercise_type.set("")
    page.save_workout_goal()
    assert warnings[-1][0] == "No Exercise"

    page.exercise_type.set("Bench Press")
    page.goal_text.set("200")
    page.exercise_ids.clear()
    monkeypatch.setattr(frontend_main.Workout_Model, "Get_Exercises", lambda: (True, []))
    page.save_workout_goal()
    assert errors[-1][0] == "Error"

    page.exercise_ids = {"Barbell Bench Press": 1}
    monkeypatch.setattr(
        frontend_main.Milestone_Model,
        "Save_Workout_Goal",
        lambda model: (False, "Goal service unavailable"),
    )
    page.save_workout_goal()
    assert errors[-1][0] == "Error"
    assert errors[-1][1] == "Goal service unavailable"
