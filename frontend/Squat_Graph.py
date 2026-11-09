from datetime import date, datetime, timedelta
from math import isfinite


def last_30_days(now=None):
    today = now or date.today()

    if isinstance(today, datetime):
        today = today.date()

    # Includes today and the previous 29 days
    return [
        today - timedelta(days=offset)
        for offset in range(29, -1, -1)
    ]


def daily_squat_weights(workouts, now=None):
    days = last_30_days(now)

    # Begins the day at zero, including days without any workouts
    totals = dict.fromkeys(days, 0.0)
    skipped = 0

    for workout in workouts:
        # Include only squat workouts
        name = str(workout.get("workout_name", "")).strip().casefold()

        if name not in ("squat", "barbell squat"):
            continue

        try:
            day = date.fromisoformat(str(workout["workout_date"]))
            weight = float(workout["weight"])

            # Checks for valid values, rejects negative numbers and infinity
            if (
                isinstance(workout["weight"], bool)
                or not isfinite(weight)
                or weight < 0
            ):
                raise ValueError("Invalid weight")

            # Add record weights for today within the 30 day timeframe
            if day in totals:
                total = totals[day] + weight

                if not isfinite(total):
                    raise ValueError("Total is too large")

                totals[day] = total

        except (KeyError, TypeError, ValueError, OverflowError):
            skipped += 1

    return days, list(totals.values()), skipped

# None will display the graph without a goal line
def valid_squat_goal(value):
    if value is None:
        return None

    if isinstance(value, bool):
        raise ValueError("Goal must be a positive finite number.")

    value = float(value)

    if not isfinite(value) or value <= 0:
        raise ValueError("Goal must be a positive finite number.")

    return value


def squat_graph(axes, workouts, goal=None, now=None):
    from matplotlib.dates import DateFormatter, DayLocator

    goal = valid_squat_goal(goal)
    days, totals, skipped = daily_squat_weights(workouts, now)

    axes.clear()
    axes.set_axis_on()

    # Plots each day's total separately, rather than a running monthly total
    axes.plot(
        days, 
        totals, 
        color="#0f2a4b", 
        marker="o", 
        markersize=4, 
        linewidth=2, 
        label="Daily logged squat weight"
        )

    # Draws a horizontal goal line
    if goal is not None:
        axes.axhline(
            goal,
            color="#5c3004",
            linestyle="--",
            label=f"Daily total goal: {goal:g} lbs"
        )

    axes.set(
        title="Squat Progress - Last 30 Days",
        xlabel="Date",
        ylabel="Sum of logged weights (lbs)"
    )

    # Keeps the dates, goals, totals, etc. visible on the graph
    axes.set_xlim(days[0], days[-1])
    axes.set_ylim(0, max(max(totals), goal or 0, 1) * 1.15)

    axes.xaxis.set_major_locator(DayLocator(interval=5))
    axes.xaxis.set_major_formatter(DateFormatter("%b %d"))

    axes.grid(True, alpha=0.25)
    axes.legend(loc="upper left")

    return totals[-1], skipped


class SquatGraph:
    def __init__(self, parent):
        from matplotlib.figure import Figure
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

        self.figure = Figure(
            figsize=(6.5, 3.5),
            dpi=100,
            layout="constrained"
        )
        self.axes = self.figure.add_subplot(111)

        # Embeds the Matplotlib graph inside the Tkinter page
        self.canvas = FigureCanvasTkAgg(self.figure, master=parent)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

    # Keeps the existing graph while refreshing its data
    def update(self, workouts, goal=None, now=None):
        result = squat_graph(self.axes, workouts, goal, now)
        self.canvas.draw_idle()
        return result

    def clear(self, message):
        self.axes.clear()
        self.axes.text(
            0.5,
            0.5,
            message,
            ha="center",
            va="center",
            transform=self.axes.transAxes
        )
        self.axes.set_axis_off()
        self.canvas.draw_idle()