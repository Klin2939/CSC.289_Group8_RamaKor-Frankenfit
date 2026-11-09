# Imports go here
# Need Matplotlib for graphing, datetime for time manipulation, and math for checking if a number is finite
from tkinter import ttk
from datetime import datetime, date, timedelta
import math


# def funtion to grab time frame of the last 30 days from today. The function should return a list of dates in the format of YYYY-MM-DD.
def date_range(now=None, days=30):
    today = datetime.now().date()
    last_30_days = [today - timedelta(days=i) for i in range(days -1, -1, -1)]
    return last_30_days

#Creates a estamated 1RM that takes in a weight and reps and returns the estimated 1RM using the Epley formula. The formula is 1RM = weight * (1 + reps/30). 
def estimated_1RM(weight, reps):
    if reps <= 0:
        raise ValueError("Reps must be greater than zero.")
    return weight * (1 + reps / 30)

# Grabs the best 1RM per day or returns none if there is no data for that day. 
def best_1RM_per_day(workouts, workout_name):
    best_1RM = {}
    for workout in workouts:
        if workout["workout_name"] == workout_name:
            date = workout["workout_date"]
            weight = float(workout["weight"])
            reps = int(workout["reps"])
            try:
                one_rm = estimated_1RM(weight, reps)
            except (ValueError, KeyError, TypeError, OverflowError):
                continue
            if date not in best_1RM or one_rm > best_1RM[date]:
                best_1RM[date] = one_rm
    return best_1RM

#Create function that filters workouts by type and name then returns a list of workouts of that type. 
def workout_filter(workouts, workout_type, workout_name):
    filtered_workouts = []
    for workout in workouts:
        if workout["workout_type"] == workout_type and workout["workout_name"] == workout_name:
            filtered_workouts.append(workout)
    return filtered_workouts

def date_filter(dates, date_range):
    filtered_dates = []
    for d in dates:
        if date.fromisoformat(d) in date_range:
            filtered_dates.append(date.fromisoformat(d))
    return filtered_dates

# Validaes the goal value to ensure it is a finite number greater than zero. Returns None if the value is None.
def valid_goal(value):
    if value is None:
        return None
    value = float(value)
    if not math.isfinite(value) or value <= 0:
        raise ValueError("Enter a finite weight goal greater than zero.")
    return value

# def bench_graph
def bench_graph(axes, workouts, exercise_name, goal=None):
    from matplotlib.dates import DateFormatter, DayLocator

    goal = valid_goal(goal)
    best_1RM = best_1RM_per_day(workouts, exercise_name)
    range_limit = sorted(date_range())
    filtered_dates = date_filter(best_1RM.keys(), range_limit)
    dates = sorted(filtered_dates)
    one_rms = [best_1RM[date] for date in dates]

    axes.clear()
    axes.plot(dates, one_rms, marker="o", label="Estimated 1RM")
    if goal is not None:
        axes.axhline(y=goal, color="r", linestyle="--", label="Goal")
    axes.set_title(f"{exercise_name} Estimated 1RM Over Time")
    axes.set_xlabel("Date")
    axes.set_ylabel("Estimated 1RM (lbs)")
    axes.xaxis.set_major_locator(DayLocator(interval=3))
    axes.xaxis.set_major_formatter(DateFormatter("%Y-%m-%d"))
    axes.legend()

# Class bench_graph_widget:
# Setup Class turning the graph into a tkinter widget. The class will have methods to update the graph with new data.
# The class will have methods to update the graph with new data.
class bench_graph_widget(ttk.Frame):
    def __init__(self, parent, workouts, exercise_name, goal=None):
        super().__init__(parent)
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
        from matplotlib.figure import Figure

        self.figure = Figure(figsize=(6.5, 3.5), dpi=100, layout="constrained")
        self.axes = self.figure.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.figure, master=self)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

        self.workouts = workouts
        self.exercise_name = exercise_name
        self.goal = goal
        self.update_graph()

    def update_graph(self):
        result = bench_graph()
        self.canvas.draw_idle()
        return result
    def clear(self, message):
        self.axes.clear()
        self.axes.text(0.5, 0.5, message, ha="center", va="center", transform=self.axes.transAxes)
        self.axes.set_axis_off()
        self.canvas.draw_idle()