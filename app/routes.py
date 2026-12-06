from datetime import date, timedelta

from flask import (
    Blueprint,
    current_app,
    redirect,
    render_template,
    request,
    url_for,
    flash
)

from app.database import (
    create_task,
    get_tasks,
    get_task,
    update_task,
    complete_task,
    delete_task,
    get_task_stats
)

from app.planner import generate_daily_plan


main = Blueprint("main", __name__)

VALID_PRIORITIES = {"high", "medium", "low"}

VALID_CATEGORIES = {
    "work",
    "study",
    "personal",
    "shopping"
}


def valid_task_data(form):
    title = form.get("title", "").strip()
    description = form.get("description", "").strip()
    due_date = form.get("due_date") or None
    priority = form.get("priority", "medium")
    category = form.get("category", "personal")

    if not title:
        return None

    if len(title) > 120 or len(description) > 1000:
        return None

    if priority not in VALID_PRIORITIES:
        return None

    if category not in VALID_CATEGORIES:
        return None

    if due_date:
        try:
            date.fromisoformat(due_date)
        except ValueError:
            return None

    return {
        "title": title,
        "description": description,
        "due_date": due_date,
        "priority": priority,
        "category": category
    }


@main.route("/")
def index():
    db_path = current_app.config["DATABASE"]

    all_tasks = get_tasks(db_path)
    stats = get_task_stats(db_path)

    # Поиск и фильтры.
    search_query = request.args.get("q", "").strip()
    selected_priority = request.args.get("priority", "")
    selected_category = request.args.get("category", "")

    tasks = all_tasks

    if search_query:
        query = search_query.casefold()
        tasks = [
            task for task in tasks
            if query in task["title"].casefold()
            or query in (task["description"] or "").casefold()
        ]

    if selected_priority in VALID_PRIORITIES:
        tasks = [
            task for task in tasks
            if task["priority"] == selected_priority
        ]

    if selected_category in VALID_CATEGORIES:
        tasks = [
            task for task in tasks
            if task["category"] == selected_category
        ]

    # Выбранный день календаря.
    selected_date = request.args.get(
        "day",
        date.today().isoformat()
    )

    try:
        selected_day = date.fromisoformat(selected_date)
    except ValueError:
        selected_day = date.today()
        selected_date = selected_day.isoformat()

    previous_day = (
        selected_day - timedelta(days=1)
    ).isoformat()

    next_day = (
        selected_day + timedelta(days=1)
    ).isoformat()

    calendar_tasks = [
        task for task in all_tasks
        if task["due_date"] == selected_date
    ]

    daily_plan = generate_daily_plan(
        all_tasks,
        selected_date
    )

    return render_template(
        "index.html",
        tasks=tasks,
        stats=stats,
        daily_plan=daily_plan,
        calendar_tasks=calendar_tasks,
        selected_date=selected_date,
        previous_day=previous_day,
        next_day=next_day,
        now_date=date.today().strftime("%d.%m.%Y"),
        search_query=search_query,
        selected_priority=selected_priority,
        selected_category=selected_category
    )


@main.route("/add", methods=["POST"])
def add_task():
    data = valid_task_data(request.form)

    if data is None:
        flash(
            "Проверьте правильность заполнения задачи.",
            "error"
        )
        return redirect(url_for("main.index"))

    create_task(
        current_app.config["DATABASE"],
        **data
    )

    flash("Задача успешно добавлена!", "success")
    return redirect(url_for("main.index"))


@main.route("/edit/<int:task_id>", methods=["GET", "POST"])
def edit_task(task_id):
    db_path = current_app.config["DATABASE"]
    task = get_task(db_path, task_id)

    if task is None:
        flash("Задача не найдена.", "error")
        return redirect(url_for("main.index"))

    if request.method == "POST":
        data = valid_task_data(request.form)

        if data is None:
            flash(
                "Проверьте правильность заполнения задачи.",
                "error"
            )
            return redirect(
                url_for("main.edit_task", task_id=task_id)
            )

        update_task(db_path, task_id, **data)

        flash("Задача успешно обновлена!", "success")
        return redirect(url_for("main.index"))

    return render_template("edit.html", task=task)


@main.route("/complete/<int:task_id>", methods=["POST"])
def finish_task(task_id):
    updated = complete_task(
        current_app.config["DATABASE"],
        task_id
    )

    if not updated:
        flash("Задача не найдена.", "error")

    return redirect(url_for("main.index"))


@main.route("/delete/<int:task_id>", methods=["POST"])
def remove_task(task_id):
    deleted = delete_task(
        current_app.config["DATABASE"],
        task_id
    )

    if not deleted:
        flash("Задача не найдена.", "error")

    return redirect(url_for("main.index"))
