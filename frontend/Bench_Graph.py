# Imports go here
# Need Matplotlib for graphing, datetime for time manipulation, and math for checking if a number is finite
import matplotlib.pyplot as plt
from datetime import datetime, time, timedelta, timezone
import math


# def funtion to grab time frame of the last 30 days from today. The function should return a list of dates in the format of YYYY-MM-DD.
def Time_grabber():
    today = datetime.now().date()
    last_30_days = [today - timedelta(days=i) for i in range(30)]
    return [day.isoformat() for day in last_30_days]

# def a function that gets the weight lifted per day from a list of workouts. Each workout is a dictionary with keys "date" and "weight". 
# The function should return a dictionary where the keys are dates and the values are the weight lifted on that date.
def weight_per_day(workouts):
    weight_dict = {}

    for workout in workouts:
        try:
            date = workout["date"]
            weight = float(workout["weight"])

            if not math.isfinite(weight) or weight < 0:
                raise ValueError("Invalid weight")

        except (KeyError, TypeError, ValueError, OverflowError):
            continue

        if date in weight_dict:
            weight_dict[date] += weight
        else:
            weight_dict[date] = weight


    return weight_dict

# def a funtion that gets weight for bench press goal from milestone model. 
# The function should return the weight for bench press goal for a given user id. If the user id is not found, return None.
def get_bench_goal():
    from backend.models.Milestones import Milestones
    success, goal = Milestones.Get_Bench_Goal() # needs
    if success:
        return goal
    return None

# def Bench_Graph(axes, workouts, goal=None, now=None):
# Defines a function that creates a graph of the total weight lifted per day for bench press workouts over the corse of a month and comepares it to a goal weight. 
# The function takes in the following parameters:
def Bench_Graph(axes, workouts, goal=None, now=None):
    from matplotlib.dates import DateFormatter, DayLocator

    goal = get_bench_goal()
    weight_dict = weight_per_day(workouts)
    times = Time_grabber()
    weights = [weight_dict.get(day, 0) for day in times]

    axes.clear()
    axes.plot(times, weights, label="Weight Lifted", color="blue")
    
    if goal is not None:
        axes.axhline(y=goal, color="red", linestyle="--", label="Goal Weight")

    axes.set_title("Bench Press Weight Progress (Last 30 Days)")
    axes.set_xlabel("Date")
    axes.set_ylabel("Total Weight Lifted (lbs)")
    axes.xaxis.set_major_locator(DayLocator(interval=3))
    axes.xaxis.set_major_formatter(DateFormatter("%Y-%m-%d"))
    axes.legend()


# Class Bench_Graph:
# Setup graph class to be imported into tkinter GUI. 
# The class will take in a list of workouts and a goal weight and will create a graph of the total weight lifted per day for bench press workouts over the course of a month and compares it to a goal weight. 
# The class will have methods to update the graph with new data.
class Bench_Graph:
    def __init__(self, parent, workouts, goal=None):
       from matplotlib.figure import Figure
       from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

       self.figure = Figure(figsize=(6.5, 3.5), dpi=100, layout="constrained")
       self.axes = self.figure.add_subplot(111)

       self.canvas = FigureCanvasTkAgg(self.figure, master=parent)
       self.canvas.get_tk_widget().pack(fill="both", expand=True)

    def update_graph(self):
        Bench_Graph(self.axes, self.workouts, self.goal)
        self.figure.tight_layout()

    def clear_graph(self):
        self.axes.clear()
        self.figure.tight_layout()