import sqlite3


def get_db_connection(db_path):
    connection = sqlite3.connect(db_path)
    connection.row_factory = sqlite3.Row
    return connection


def init_db(db_path):
    connection = get_db_connection(db_path)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT DEFAULT '',
            due_date TEXT,
            priority TEXT NOT NULL DEFAULT 'medium',
            category TEXT NOT NULL DEFAULT 'personal',
            completed INTEGER NOT NULL DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Добавляем категорию в старую базу, если её ещё нет.
    columns = [
        row["name"]
        for row in connection.execute(
            "PRAGMA table_info(tasks)"
        ).fetchall()
    ]

    if "category" not in columns:
        connection.execute("""
            ALTER TABLE tasks
            ADD COLUMN category TEXT NOT NULL DEFAULT 'personal'
        """)

    connection.commit()
    connection.close()


def create_task(
    db_path,
    title,
    description="",
    due_date=None,
    priority="medium",
    category="personal"
):
    connection = get_db_connection(db_path)

    cursor = connection.execute(
        """
        INSERT INTO tasks
        (title, description, due_date, priority, category)
        VALUES (?, ?, ?, ?, ?)
        """,
        (title, description, due_date, priority, category)
    )

    connection.commit()
    task_id = cursor.lastrowid
    connection.close()

    return task_id


def get_tasks(db_path):
    connection = get_db_connection(db_path)

    tasks = connection.execute(
        """
        SELECT * FROM tasks
        ORDER BY completed, due_date, id DESC
        """
    ).fetchall()

    connection.close()
    return tasks


def get_task(db_path, task_id):
    connection = get_db_connection(db_path)

    task = connection.execute(
        "SELECT * FROM tasks WHERE id = ?",
        (task_id,)
    ).fetchone()

    connection.close()
    return task


def update_task(
    db_path,
    task_id,
    title,
    description,
    due_date,
    priority,
    category
):
    connection = get_db_connection(db_path)

    cursor = connection.execute(
        """
        UPDATE tasks
        SET title = ?,
            description = ?,
            due_date = ?,
            priority = ?,
            category = ?
        WHERE id = ?
        """,
        (
            title,
            description,
            due_date,
            priority,
            category,
            task_id
        )
    )

    connection.commit()
    updated = cursor.rowcount > 0
    connection.close()

    return updated


def complete_task(db_path, task_id):
    connection = get_db_connection(db_path)

    cursor = connection.execute(
        "UPDATE tasks SET completed = 1 WHERE id = ?",
        (task_id,)
    )

    connection.commit()
    updated = cursor.rowcount > 0
    connection.close()

    return updated


def delete_task(db_path, task_id):
    connection = get_db_connection(db_path)

    cursor = connection.execute(
        "DELETE FROM tasks WHERE id = ?",
        (task_id,)
    )

    connection.commit()
    deleted = cursor.rowcount > 0
    connection.close()

    return deleted


def get_task_stats(db_path):
    connection = get_db_connection(db_path)

    stats = connection.execute("""
        SELECT
            COUNT(*) AS total,
            SUM(CASE WHEN completed = 1 THEN 1 ELSE 0 END) AS completed,
            SUM(CASE WHEN completed = 0 THEN 1 ELSE 0 END) AS pending
        FROM tasks
    """).fetchone()

    connection.close()

    return {
        "total": stats["total"],
        "completed": stats["completed"] or 0,
        "pending": stats["pending"] or 0
    }
