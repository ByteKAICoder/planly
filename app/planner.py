from datetime import date


PRIORITY_ORDER = {
    "high": 1,
    "medium": 2,
    "low": 3
}


def generate_daily_plan(tasks, target_date=None):
    if target_date is None:
        target_date = date.today().isoformat()

    selected_tasks = [
        dict(task) for task in tasks
        if not task["completed"]
        and (
            not task["due_date"]
            or task["due_date"] <= target_date
        )
    ]

    selected_tasks.sort(
        key=lambda task: (
            task["due_date"] or "9999-12-31",
            PRIORITY_ORDER.get(task["priority"], 4)
        )
    )

    return selected_tasks
