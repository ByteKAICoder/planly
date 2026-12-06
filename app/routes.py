from datetime import date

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
    complete_task,
    delete_task,
    get_task_stats
)

from app.planner import generate_daily_plan


main = Blueprint("main", __name__)


@main.route("/")
def index():
    db_path = current_app.config["DATABASE"]

    tasks = get_tasks(db_path)
    stats = get_task_stats(db_path)
    daily_plan = generate_daily_plan(tasks)

    return render_template(
        "index.html",
        tasks=tasks,
        stats=stats,
        daily_plan=daily_plan,
        now_date=date.today().strftime("%d.%m.%Y")
    )


@main.route("/add", methods=["POST"])
def add_task():
    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    due_date = request.form.get("due_date") or None
    priority = request.form.get("priority", "medium")

    if not title:
        flash("Введите название задачи.", "error")
        return redirect(url_for("main.index"))

    if priority not in ("high", "medium", "low"):
        flash("Некорректный приоритет.", "error")
        return redirect(url_for("main.index"))

    create_task(
        current_app.config["DATABASE"],
        title,
        description,
        due_date,
        priority
    )

    flash("Задача успешно добавлена!", "success")
    return redirect(url_for("main.index"))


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
