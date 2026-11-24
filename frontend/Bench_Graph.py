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

# Finds the highest weight completed for at least one rep on each day.
def highest_weight_per_day(workouts, workout_name, dates):
    start, end = dates[0], dates[-1]
    best_weights = {}
    skipped = 0

    for workout in workouts:
        if workout.get("workout_name") != workout_name:
            continue
        try:
            day = date.fromisoformat(str(workout["workout_date"]))
            weight = float(workout["weight"])
            reps_value = workout["reps"]
            reps = int(reps_value)
            if (
                isinstance(reps_value, bool)
                or isinstance(reps_value, float) and not reps_value.is_integer()
                or not math.isfinite(weight)
                or weight <= 0
                or reps < 1
            ):
                raise ValueError("Invalid Weight")
        except (ValueError, KeyError, TypeError, OverflowError):
                skipped += 1
                continue
        
        if not (start <= day <= end):
            continue

        if day not in best_weights or weight > best_weights[day]:
            best_weights[day] = weight

    return best_weights, skipped


# Backward-compatible name used by existing callers and tests.
def best_1RM_per_day(workouts, workout_name, dates):
    return highest_weight_per_day(workouts, workout_name, dates)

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
    best_weights, skipped = highest_weight_per_day(workouts, exercise_name, dates)
    weights = [best_weights.get(day, 0.0) for day in dates]
    period_best = max(weights) if weights else 0.0
    best = period_best if period_best > 0 else None

    axes.clear()
    axes.set_axis_on()
    axes.plot(dates, weights, linestyle="-", linewidth=2, label="Daily highest weight")
    if best is not None and best > 0:
        peak_index = weights.index(best)
        axes.scatter(
            [dates[peak_index]],
            [best],
            s=70,
            color="#0f2a4b",
            edgecolors="white",
            linewidths=1,
            zorder=3,
            label="30-day highest",
        )
    if goal is not None:
        axes.axhline(y=goal, color="r", linestyle="--", label="Weight goal")
    axes.set_title(f"{exercise_name} Highest Weight (Last {days} Days)")
    axes.set_xlabel("Date")
    axes.set_ylabel("Highest Weight (lbs)")
    axes.set_xlim(dates[0], dates[-1])
    upper_limit = max(150, goal * 1.15) if goal is not None else 150
    axes.set_ylim(0, upper_limit)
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