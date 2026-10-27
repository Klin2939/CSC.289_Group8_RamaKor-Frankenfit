from datetime import datetime, time, timedelta, timezone
from math import isfinite

# Finds the start of today using your computer's local time.
def daily_calories(meals, now=None):
    now = now or datetime.now().astimezone()
    start = datetime.combine(now.date(), time.min, tzinfo=now.tzinfo)
    rows, skipped = [], 0

    for meal in meals:
        try:
            stamp = datetime.fromisoformat(
                str(meal["logged_at"]).replace("Z", "+00:00")
            )

            # Converts SQLite timestamps (UTC) to your local time
            if stamp.tzinfo is None:
                stamp = stamp.replace(tzinfo=timezone.utc)
            stamp = stamp.astimezone(now.tzinfo)
            calories = float(meal["calories"])

            if not isfinite(calories) or calories < 0:
                raise ValueError("Invalid calories")

        except (KeyError, TypeError, ValueError, OverflowError):
            skipped += 1
            continue

        # Only includes meals logged today
        if start <= stamp <= now:
            rows.append((stamp, calories))

    rows.sort(key=lambda row: row[0])
    times, totals = [start], [0.0]

    # Creates a running total instead of plotting each individual meal
    for stamp, calories in rows:
        times.append(stamp)
        totals.append(totals[-1] + calories)
    times.append(now)
    totals.append(totals[-1])

    return times, totals, skipped

def valid_goal(value):
    if value is None:
        return None

    # Rejects zero and negative numbers
    value = float(value)

    if not isfinite(value) or value <= 0:
        raise ValueError("Enter a finite calorie goal greater than zero.")
    return value

def daily_graph(axes, meals, goal=None, now=None):
    from matplotlib.dates import DateFormatter, HourLocator

    goal = valid_goal(goal)
    times, totals, skipped = daily_calories(meals, now)

    axes.clear()
    axes.set_axis_on()

    # The total increases when a meal is logged and stays flat between meals
    axes.plot(times, totals, drawstyle="steps-post", color="#183a63", linewidth=3, label="Calories consumed")
    
    if goal is not None:
        axes.axhline(goal, color="#773d04", linestyle="--", label=f"Goal: {goal:g} kcal")

        axes.set(title=f"Daily calorie progress - {times[0]:%b %d, %Y}",
        xlabel="Time of day (local)",
        ylabel="Calories (kcal)"
    )
    
    axes.set_xlim(times[0], times[0] + timedelta(days=1))
    axes.set_ylim(0, max(totals[-1], goal or 0, 100) * 1.15)

    axes.xaxis.set_major_locator(HourLocator(byhour=range(0, 24, 3), tz=times[0].tzinfo))
    axes.xaxis.set_major_formatter(DateFormatter("%H:%M", tz=times[0].tzinfo))

    axes.grid(True, alpha=0.25)
    axes.legend(loc="upper left")

    return totals[-1], skipped

class CalorieGraph:
    def __init__(self, parent):
        from matplotlib.figure import Figure
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

        self.figure = Figure(figsize=(6.5, 3.5), dpi=100, layout="constrained")
        self.axes = self.figure.add_subplot(111)

        self.canvas = FigureCanvasTkAgg(self.figure, master=parent)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

    def update(self, meals, goal=None):
        result = daily_graph(self.axes, meals, goal)
        self.canvas.draw_idle()
        return result

    def clear(self, message):
        self.axes.clear()
        self.axes.text(0.5, 0.5, message, ha="center", va="center", transform=self.axes.transAxes)
        self.axes.set_axis_off()
        self.canvas.draw_idle()