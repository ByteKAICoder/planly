from app.planner import generate_daily_plan


def test_daily_plan_excludes_completed_tasks():
    tasks = [
        {
            "id": 1,
            "title": "Выполненная задача",
            "due_date": "2026-12-06",
            "priority": "high",
            "completed": 1
        },
        {
            "id": 2,
            "title": "Новая задача",
            "due_date": "2026-12-06",
            "priority": "medium",
            "completed": 0
        }
    ]

    result = generate_daily_plan(tasks, "2026-12-06")

    assert len(result) == 1
    assert result[0]["title"] == "Новая задача"


def test_daily_plan_prioritizes_urgent_tasks():
    tasks = [
        {
            "id": 1,
            "title": "Низкий приоритет",
            "due_date": "2026-12-06",
            "priority": "low",
            "completed": 0
        },
        {
            "id": 2,
            "title": "Высокий приоритет",
            "due_date": "2026-12-06",
            "priority": "high",
            "completed": 0
        }
    ]

    result = generate_daily_plan(tasks, "2026-12-06")

    assert result[0]["title"] == "Высокий приоритет"


def test_daily_plan_excludes_future_tasks():
    tasks = [
        {
            "id": 1,
            "title": "Будущая задача",
            "due_date": "2026-12-10",
            "priority": "high",
            "completed": 0
        }
    ]

    result = generate_daily_plan(tasks, "2026-12-06")

    assert len(result) == 0
