import pytest

from app import create_app
from app.database import (
    create_task,
    get_tasks,
    get_task_stats
)


@pytest.fixture
def app(tmp_path):
    db_path = str(tmp_path / "test.sqlite")

    application = create_app({
        "TESTING": True,
        "DATABASE": db_path,
        "SECRET_KEY": "test-key"
    })

    yield application


@pytest.fixture
def client(app):
    return app.test_client()


def get_task_list(response):
    """Извлекает HTML основного списка задач."""
    content = response.get_data(as_text=True)

    start = content.index("<!-- Список задач -->")
    end = content.index("<!-- План на выбранный день -->")

    return content[start:end]


def test_home_page(client):
    response = client.get("/")

    assert response.status_code == 200
    assert "Planly" in response.get_data(as_text=True)


def test_add_task(client):
    response = client.post("/add", data={
        "title": "Подготовить проект",
        "description": "Закончить разработку",
        "priority": "high"
    }, follow_redirects=True)

    assert response.status_code == 200
    assert "Подготовить проект" in response.get_data(as_text=True)


def test_empty_task_is_rejected(client):
    response = client.post("/add", data={
        "title": "   "
    }, follow_redirects=True)

    content = response.get_data(as_text=True)

    assert "Проверьте правильность заполнения задачи." in content


def test_invalid_priority_is_rejected(client):
    response = client.post("/add", data={
        "title": "Тестовая задача",
        "priority": "urgent"
    }, follow_redirects=True)

    assert "Проверьте правильность заполнения задачи." in response.get_data(as_text=True)


def test_complete_and_delete_task(app, client):
    db_path = app.config["DATABASE"]

    task_id = create_task(
        db_path,
        "Тестовая задача",
        priority="medium"
    )

    response = client.post(
        f"/complete/{task_id}",
        follow_redirects=True
    )

    assert response.status_code == 200
    assert get_tasks(db_path)[0]["completed"] == 1

    response = client.post(
        f"/delete/{task_id}",
        follow_redirects=True
    )

    assert response.status_code == 200
    assert len(get_tasks(db_path)) == 0


def test_task_statistics(app):
    db_path = app.config["DATABASE"]

    create_task(db_path, "Первая задача")
    create_task(db_path, "Вторая задача")

    stats = get_task_stats(db_path)

    assert stats["total"] == 2
    assert stats["pending"] == 2
    assert stats["completed"] == 0


def test_edit_task(client, app):
    db_path = app.config["DATABASE"]

    task_id = create_task(
        db_path,
        "Старая задача",
        priority="low"
    )

    response = client.post(
        f"/edit/{task_id}",
        data={
            "title": "Обновлённая задача",
            "description": "Новое описание",
            "due_date": "2026-12-10",
            "priority": "high",
            "category": "work"
        },
        follow_redirects=True
    )

    assert response.status_code == 200

    task = get_tasks(db_path)[0]

    assert task["title"] == "Обновлённая задача"
    assert task["priority"] == "high"
    assert task["category"] == "work"


def test_search_tasks(client):
    client.post("/add", data={
        "title": "Изучить Python",
        "priority": "high",
        "category": "study"
    })

    client.post("/add", data={
        "title": "Купить продукты",
        "priority": "low",
        "category": "shopping"
    })

    response = client.get("/?q=Python")
    content = get_task_list(response)

    assert "Изучить Python" in content
    assert "Купить продукты" not in content


def test_filter_tasks_by_category(client):
    client.post("/add", data={
        "title": "Рабочая задача",
        "priority": "high",
        "category": "work"
    })

    client.post("/add", data={
        "title": "Учебная задача",
        "priority": "medium",
        "category": "study"
    })

    response = client.get("/?category=work")
    content = get_task_list(response)

    assert "Рабочая задача" in content
    assert "Учебная задача" not in content


def test_filter_tasks_by_priority(client):
    client.post("/add", data={
        "title": "Срочная задача",
        "priority": "high",
        "category": "work"
    })

    client.post("/add", data={
        "title": "Обычная задача",
        "priority": "low",
        "category": "personal"
    })

    response = client.get("/?priority=high")
    content = get_task_list(response)

    assert "Срочная задача" in content
    assert "Обычная задача" not in content


def test_calendar_navigation(client):
    response = client.get("/?day=2026-12-10")

    content = response.get_data(as_text=True)

    assert response.status_code == 200
    assert "2026-12-10" in content
    assert "2026-12-09" in content
    assert "2026-12-11" in content
