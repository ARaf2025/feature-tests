





import requests
import pytest
import os

ACCESS_TOKEN = os.getenv("ACCESS_TOKEN")
USER_ID = 16821
EXPIRED_TOKEN = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIiwibmFtZSI6IkpvaG4gRG9lIiwiaWF0IjoxNTE2MjM5MDIyfQ.invalid_token"

@pytest.fixture
def api_base_url():
    """Фикстура с базовым URL API"""
    return "http://2.59.41.2:4300/api/todos"

@pytest.fixture
def auth_headers():
    """Фикстура с заголовками авторизации (валидный токен)"""
    return {
        "Authorization": f"Bearer {ACCESS_TOKEN}",
        "Content-Type": "application/json"
    }

@pytest.fixture
def expired_auth_headers():
    """Фикстура с истекшим токеном"""
    return {
        "Authorization": f"Bearer {EXPIRED_TOKEN}",
        "Content-Type": "application/json"
    }

@pytest.mark.skipif(not ACCESS_TOKEN, reason="ACCESS_TOKEN не установлен")
@pytest.mark.parametrize(
    "payload, expected_status, description, use_expired_token", 
    [
        # Позитивные сценарии (201) — валидный токен
        ({"user_id": USER_ID, "title": "Пройти урок по API"}, 201, "Валидный title", False),
        ({"user_id": USER_ID, "title": "Перед прохождением урока по API нужно подготовиться дополнительно"}, 201, "Валидный title (подготовка)", False),
        ({"user_id": USER_ID, "title": "Перед прохождением урока по API нужно подготовиться"}, 201, "Валидный title (подготовка)", False),
        ({"user_id": USER_ID, "title": "Закончить урок по API"}, 201, "Другой валидный title", False),
        ({"user_id": USER_ID, "title": "П"}, 201, "Минимальный title (1 символ)", False),
        ({"user_id": USER_ID, "title": "012345678901234567890123456789"}, 201, "Title ровно 30 символов", False),
        ({"user_id": USER_ID, "title": 456}, 201, "Title число вместо строки", False),
        ({"user_id": USER_ID, "title": ""}, 201, "Пустой title", False),
        
        # Негативные сценарии (400, 401, 500) — валидный токен
        ({"user_id": USER_ID, "title": "0123456789012345678901234567891"}, 400, "Title 31 символ", False),
        ({"user_id": USER_ID, "title": "0123456789012345678901234567890123456789"}, 400, "Title 40 символов", False),
        ({"title": "Пройти урок по API"}, 401, "Без user_id", False),
        ({"user_id": 60, "title": "Пройти урок по API"}, 401, "Чужой user_id=60", False),
        ({"user_id": USER_ID}, 500, "Без title", False),
        
        # Тест с истекшим токеном (401)
        ({"user_id": USER_ID, "title": "Пройти урок по API"}, 401, "Истёкший ACCESS_TOKEN", True),
    ]
)
def test_create_todo_scenarios(payload, expected_status, description, use_expired_token, api_base_url, auth_headers, expired_auth_headers):
    """Один тест для всех 12 сценариев создания todos с использованием фикстур"""
    
    # Выбираем нужные заголовки через фикстуру
    headers = expired_auth_headers if use_expired_token else auth_headers
    
    response = requests.post(api_base_url, json=payload, headers=headers)
    
    assert response.status_code == expected_status, \
        f"❌ [{description}] Ожидали {expected_status}, получили {response.status_code}\nResponse: {response.text}"
    
    print(f"✅ [{description}] Status: {response.status_code}")
