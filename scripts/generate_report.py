import json
import sys
import tempfile
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

# Добавляем корень проекта в путь импорта.
ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from app import create_app
from app.database import (
    complete_task,
    create_task,
    get_task_stats,
    get_tasks,
)
from app.planner import generate_daily_plan


def main():
    today = date.today()
    tomorrow = today + timedelta(days=1)

    # Создаём временную базу данных для демонстрационного сценария.
    with tempfile.TemporaryDirectory() as temp_dir:
        db_path = str(Path(temp_dir) / "planly_ci.sqlite")

        app = create_app({
            "TESTING": True,
            "DATABASE": db_path,
            "SECRET_KEY": "project-ci-test-key",
        })

        # Добавляем задачи с разными приоритетами и сроками.
        create_task(
            db_path,
            title="Подготовить рабочий отчёт",
            description="Демонстрационная задача для Project CI",
            due_date=today.isoformat(),
            priority="high",
            category="work",
        )

        create_task(
            db_path,
            title="Повторить материал",
            description="Демонстрационная задача для Project CI",
            due_date=today.isoformat(),
            priority="medium",
            category="study",
        )

        create_task(
            db_path,
            title="Запланировать покупки",
            description="Задача со сроком на завтра",
            due_date=tomorrow.isoformat(),
            priority="low",
            category="personal",
        )

        create_task(
            db_path,
            title="Завершённая задача",
            description="Не должна попасть в ежедневный план",
            due_date=today.isoformat(),
            priority="high",
            category="work",
        )

        # Завершаем последнюю задачу.
        all_tasks = get_tasks(db_path)
        completed_task = next(
            task for task in all_tasks
            if task["title"] == "Завершённая задача"
        )
        complete_task(db_path, completed_task["id"])

        # Получаем статистику и формируем ежедневный план.
        statistics = get_task_stats(db_path)
        daily_plan = generate_daily_plan(
            get_tasks(db_path),
            target_date=today.isoformat(),
        )

        # Проверяем результат работы планировщика.
        plan_titles = {task["title"] for task in daily_plan}
        expected_titles = {
            "Подготовить рабочий отчёт",
            "Повторить материал",
        }

        if plan_titles != expected_titles:
            raise AssertionError(
                "Ежедневный план сформирован неверно. "
                f"Ожидалось: {expected_titles}; получено: {plan_titles}"
            )

        if statistics["total"] != 4:
            raise AssertionError("Ожидалось 4 задачи в базе данных.")

        if statistics["completed"] != 1:
            raise AssertionError("Ожидалась 1 завершённая задача.")

        if statistics["pending"] != 3:
            raise AssertionError("Ожидалось 3 незавершённые задачи.")

        # Преобразуем записи SQLite в обычные словари для JSON.
        report = {
            "project": "Planly",
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "target_date": today.isoformat(),
            "statistics": statistics,
            "daily_plan": [dict(task) for task in daily_plan],
            "checks": {
                "completed_tasks_excluded": True,
                "future_tasks_excluded": True,
                "daily_plan_matches_expected": True,
            },
        }

        # Сохраняем отчёт в корне проекта.
        report_dir = ROOT_DIR / "reports"
        report_dir.mkdir(exist_ok=True)

        report_path = report_dir / "daily_plan_report.json"
        report_path.write_text(
            json.dumps(report, ensure_ascii=False, indent=4),
            encoding="utf-8",
        )

        print("Сценарий Planly успешно выполнен.")
        print(f"Всего задач: {statistics['total']}")
        print(f"Завершено: {statistics['completed']}")
        print(f"Осталось: {statistics['pending']}")
        print(f"Задач в ежедневном плане: {len(daily_plan)}")
        print(f"Отчёт сохранён: {report_path}")


if __name__ == "__main__":
    main()