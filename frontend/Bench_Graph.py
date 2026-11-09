# Imports go here
# Need Matplotlib for graphing, datetime for time manipulation, and math for checking if a number is finite
from tkinter import ttk
from datetime import date, timedelta
import math


# def funtion to grab time frame of the last 30 days from today. The function should return a list of dates in the format of YYYY-MM-DD.
def date_range(now=None, days=30):
    today = now or date.today()
    last_30_days = [today - timedelta(days=i) for i in range(days -1, -1, -1)]
    return last_30_days

#Creates a estamated 1RM that takes in a weight and reps and returns the estimated 1RM using the Epley formula. The formula is 1RM = weight * (1 + reps/30). 
def estimated_1RM(weight, reps):
    if reps <= 0:
        raise ValueError("Reps must be greater than zero.")
    if reps == 1:
        return weight
    return weight * (1 + reps / 30)

# Grabs the best 1RM per day or returns none if there is no data for that day. 
def best_1RM_per_day(workouts, workout_name, dates):
    start, end = dates[0], dates[-1]
    best_1RM = {}
    skipped = 0

    for workout in workouts:
        if workout.get("workout_name") != workout_name:
            continue
        try:
            day = date.fromisoformat(str(workout["workout_date"]))
            weight = float(workout["weight"])
            reps = int(workout["reps"])
            if not math.isfinite(weight) or weight <= 0:
                raise ValueError("Invalid Weight")
            one_rm = estimated_1RM(weight, reps)
        except (ValueError, KeyError, TypeError, OverflowError):
                skipped += 1
                continue
        
        if not (start <= day <= end):
            continue

        if day not in best_1RM or one_rm > best_1RM[day]:
            best_1RM[day] = one_rm

    return best_1RM, skipped

# Validaes the goal value to ensure it is a finite number greater than zero. Returns None if the value is None.
def valid_goal(value):
    if value is None:
        return None
    value = float(value)
    if not math.isfinite(value) or value <= 0:
        raise ValueError("Enter a finite weight goal greater than zero.")
    return value

# def bench_graph
def bench_graph(axes, workouts, exercise_name, goal=None, now=None, days=30):
    from matplotlib.dates import DateFormatter, DayLocator

    goal = valid_goal(goal)
    dates = date_range(now, days)
    best_1RM, skipped = best_1RM_per_day(workouts, exercise_name, dates)
    plot_dates = sorted(best_1RM)
    one_rms = [best_1RM[date] for date in plot_dates]
    best = max(one_rms) if one_rms else None

    axes.clear()
    axes.set_axis_on()
    axes.plot(plot_dates, one_rms, marker="o", label="Estimated 1RM")
    if goal is not None:
        axes.axhline(y=goal, color="r", linestyle="--", label="Goal")
    axes.set_title(f"{exercise_name} Estimated 1RM (Last {days} Days)")
    axes.set_xlabel("Date")
    axes.set_ylabel("Estimated 1RM (lbs)")
    axes.set_xlim(dates[0], dates[-1])
    axes.set_ylim(0, max(best or 0, goal or 0, 100) * 1.15)
    axes.xaxis.set_major_locator(DayLocator(interval=5))
    axes.xaxis.set_major_formatter(DateFormatter("%b %d"))
    axes.grid(True, alpha=0.25)
    axes.legend(loc = "upper left")

    return best, skipped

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
        result = bench_graph(self.axes, self.workouts, self.exercise_name, self.goal)
        self.canvas.draw_idle()
        return result
    
    def clear(self, message):
        self.axes.clear()
        self.axes.text(0.5, 0.5, message, ha="center", va="center", transform=self.axes.transAxes)
        self.axes.set_axis_off()
        self.canvas.draw_idle()