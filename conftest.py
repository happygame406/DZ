import pytest
import sqlite3
import requests

# Хук для добавления командной строки
def pytest_addoption(parser):
    parser.addoption(
        "--db-url",
        action="store",
        default="sqlite:///test.db",  # Для примера используем SQLite файл
        help="Database connection URL"
    )

# Фикстура для подключения к БД
@pytest.fixture
def db_connection(request):
    # Получаем строку подключения из опции
    db_url = request.config.getoption("--db-url")
    
    # Для простоты парсим SQLite URL (sqlite:///path)
    if db_url.startswith("sqlite:///"):
        db_path = db_url.replace("sqlite:///", "")
        conn = sqlite3.connect(db_path)
    else:
        # Для других БД можно расширить, но для примера оставим так
        raise ValueError(f"Unsupported database URL: {db_url}")
    
    # Создаем таблицу users, если её нет
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE
        )
    """)
    conn.commit()
    
    yield conn
    
    # Очистка после тестов
    conn.execute("DELETE FROM users")
    conn.commit()
    conn.close()