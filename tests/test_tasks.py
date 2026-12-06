import pytest

from app import create_app
from app.database import create_task, get_tasks, get_task_stats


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

    assert "Введите название задачи." in response.get_data(as_text=True)


def test_invalid_priority_is_rejected(client):
    response = client.post("/add", data={
        "title": "Тестовая задача",
        "priority": "urgent"
    }, follow_redirects=True)

    assert "Некорректный приоритет." in response.get_data(as_text=True)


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
