from datetime import date, datetime, timedelta
from math import isfinite


def last_30_days(now=None):
    today = now or date.today()

    if isinstance(today, datetime):
        today = today.date()

    return [
        today - timedelta(days=offset)
        for offset in range(29, -1, -1)
    ]


def daily_deadlift_weights(workouts, now=None):
    days = last_30_days(now)
    totals = dict.fromkeys(days, 0.0)
    skipped = 0

    for workout in workouts:
        name = str(workout.get("workout_name", "")).strip().casefold()

        if name not in ("deadlift", "barbell deadlift"):
            continue

        try:
            day = date.fromisoformat(str(workout["workout_date"]))
            weight = float(workout["weight"])
            reps_value = workout["reps"]
            reps = int(reps_value)

            if (
                isinstance(workout["weight"], bool)
                or isinstance(reps_value, bool)
                or isinstance(reps_value, float) and not reps_value.is_integer()
                or not isfinite(weight)
                or weight <= 0
                or reps < 1
            ):
                raise ValueError("Invalid weight")

            if day in totals:
                totals[day] = max(totals[day], weight)

        except (KeyError, TypeError, ValueError, OverflowError):
            skipped += 1

    return days, list(totals.values()), skipped


def valid_deadlift_goal(value):
    if value is None:
        return None

    if isinstance(value, bool):
        raise ValueError("Goal must be a positive finite number.")

    value = float(value)

    if not isfinite(value) or value <= 0:
        raise ValueError("Goal must be a positive finite number.")

    return value


def deadlift_graph(axes, workouts, goal=None, now=None):
    from matplotlib.dates import DateFormatter, DayLocator

    goal = valid_deadlift_goal(goal)
    days, totals, skipped = daily_deadlift_weights(workouts, now)

    axes.clear()
    axes.set_axis_on()
    axes.plot(
        days,
        totals,
        color="#0f2a4b",
        linewidth=2,
        label="Daily highest weight",
    )
    period_best = max(totals)
    if period_best > 0:
        peak_index = totals.index(period_best)
        axes.scatter(
            [days[peak_index]],
            [period_best],
            s=70,
            color="#0f2a4b",
            edgecolors="white",
            linewidths=1,
            zorder=3,
            label="30-day highest",
        )

    if goal is not None:
        axes.axhline(
            goal,
            color="#5c3004",
            linestyle="--",
            label="Weight goal",
        )

    axes.set(
        title="Deadlift Progress - Last 30 Days",
        xlabel="Date",
        ylabel="Highest Weight (lbs)",
    )
    axes.set_xlim(days[0], days[-1])
    upper_limit = max(150, goal * 1.15) if goal is not None else 150
    axes.set_ylim(0, upper_limit)
    axes.xaxis.set_major_locator(DayLocator(interval=5))
    axes.xaxis.set_major_formatter(DateFormatter("%b %d"))
    axes.grid(True, alpha=0.25)
    axes.legend(loc="upper left")

    return totals[-1], skipped


class DeadliftGraph:
    def __init__(self, parent):
        from matplotlib.figure import Figure
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

        self.figure = Figure(
            figsize=(6.5, 3.5),
            dpi=100,
            layout="constrained",
        )
        self.axes = self.figure.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.figure, master=parent)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

    def update(self, workouts, goal=None, now=None):
        result = deadlift_graph(self.axes, workouts, goal, now)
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
            transform=self.axes.transAxes,
        )
        self.axes.set_axis_off()
        self.canvas.draw_idle()
