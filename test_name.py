import pytest
import requests

BASE_URL = "http://localhost:5000/api"  # Предполагаемый адрес API

# Позитивные тесты с параметризацией и проверкой БД
@pytest.mark.parametrize("name, email", [
    ("John Doe", "john@example.com"),
    ("A", "a@b.com"),           # Граничное значение: минимальная длина имени
    ("X" * 50, "long@example.com"),  # Граничное значение: максимальная длина имени (если есть ограничение)
])
def test_create_user_positive(db_connection, name, email):
    # 1. Отправляем запрос на создание пользователя
    response = requests.post(f"{BASE_URL}/users", json={"name": name, "email": email})
    
    # 2. Проверяем статус-код и JSON
    assert response.status_code == 201
    json_data = response.json()
    assert "id" in json_data
    assert json_data["name"] == name
    assert json_data["email"] == email
    
    # 3. Проверяем, что данные действительно сохранились в БД
    user_id = json_data["id"]
    cursor = db_connection.execute("SELECT name, email FROM users WHERE id = ?", (user_id,))
    db_user = cursor.fetchone()
    assert db_user is not None
    assert db_user[0] == name
    assert db_user[1] == email


# Негативные тесты: классы эквивалентности для email
@pytest.mark.parametrize("invalid_email, expected_status", [
    ("not-an-email", 400),      # Неверный формат email
    ("", 400),                  # Пустой email (граничное значение)
    ("a@b", 400),               # Неполный email
])
def test_create_user_invalid_email(db_connection, invalid_email, expected_status):
    response = requests.post(f"{BASE_URL}/users", json={"name": "Test User", "email": invalid_email})
    
    # Проверяем статус и наличие сообщения об ошибке в JSON
    assert response.status_code == expected_status
    json_data = response.json()
    assert "error" in json_data


# Тест на получение пользователя по ID
def test_get_user_by_id(db_connection):
    # Предварительно создаем пользователя через API
    create_response = requests.post(f"{BASE_URL}/users", json={"name": "Get Test", "email": "get@test.com"})
    assert create_response.status_code == 201
    user_id = create_response.json()["id"]
    
    # Получаем пользователя
    response = requests.get(f"{BASE_URL}/users/{user_id}")
    assert response.status_code == 200
    json_data = response.json()
    assert json_data["id"] == user_id
    assert json_data["name"] == "Get Test"
    assert json_data["email"] == "get@test.com"
    
    # Проверяем через БД, что данные совпадают
    cursor = db_connection.execute("SELECT name, email FROM users WHERE id = ?", (user_id,))
    db_user = cursor.fetchone()
    assert db_user[0] == "Get Test"
    assert db_user[1] == "get@test.com"


# Тест на обновление пользователя
def test_update_user(db_connection):
    # Создаем пользователя
    create_response = requests.post(f"{BASE_URL}/users", json={"name": "Old Name", "email": "old@mail.com"})
    user_id = create_response.json()["id"]
    
    # Обновляем
    update_response = requests.put(f"{BASE_URL}/users/{user_id}", json={"name": "New Name", "email": "new@mail.com"})
    assert update_response.status_code == 200
    json_data = update_response.json()
    assert json_data["name"] == "New Name"
    assert json_data["email"] == "new@mail.com"
    
    # Проверяем в БД
    cursor = db_connection.execute("SELECT name, email FROM users WHERE id = ?", (user_id,))
    db_user = cursor.fetchone()
    assert db_user[0] == "New Name"
    assert db_user[1] == "new@mail.com"


# Тест на удаление пользователя
def test_delete_user(db_connection):
    # Создаем пользователя
    create_response = requests.post(f"{BASE_URL}/users", json={"name": "To Delete", "email": "delete@me.com"})
    user_id = create_response.json()["id"]
    
    # Удаляем
    delete_response = requests.delete(f"{BASE_URL}/users/{user_id}")
    assert delete_response.status_code == 204
    
    # Проверяем, что в БД пользователя больше нет
    cursor = db_connection.execute("SELECT * FROM users WHERE id = ?", (user_id,))
    assert cursor.fetchone() is None