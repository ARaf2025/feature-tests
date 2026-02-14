import pytest
import requests
import jwt  # pip install pyjwt
import time

BASE_URL = "http://2.59.41.2:7320"
LOGIN_URL = f"{BASE_URL}/api/auth/login"
PROTECTED_URL = f"{BASE_URL}/api/profile"  # или /api/user, /api/me

@pytest.fixture
def headers():
    return {"Content-Type": "application/json"}

@pytest.mark.parametrize(
    "test_name, email, password, expected_status",
    [
        pytest.param("short_email", "b@mail.ru", "12344321", 401, id="1_short_email"),
        pytest.param("short_password", "bravo@mail.ru", "1", 400, id="2_short_pass"),
        pytest.param("invalid_email_domain", "bravomail.ru", "12344321", 400, id="3_bad_domain"),
        pytest.param("password_with_hyphen", "bravo@mail.ru", "1234-4321", 401, id="4_invalid_pass"),
    ]
)
def test_negative_auth_login(test_name, email, password, expected_status, headers):
    payload = {"email": email, "password": password}
    try:
        response = requests.post(LOGIN_URL, json=payload, headers=headers, timeout=10)
        print(f"✅ {test_name}: статус {response.status_code}, ответ: {response.json()}")
        assert response.status_code == expected_status, f"Ожидали {expected_status}, получили {response.status_code}"
    except requests.exceptions.ConnectionError:
        pytest.skip("Сервер недоступен")

def test_expired_bearer_token():
    # Генерируем фейковый expired JWT (exp в прошлом)
    expired_token = jwt.encode(
        {"sub": "test_user", "exp": int(time.time()) - 3600},  # exp 1 час назад
        "secret_key",  # фейковый secret, реальный не нужен для теста
        algorithm="HS256"
    )
    headers = {
        "Authorization": f"Bearer {expired_token}",
        "Content-Type": "application/json"
    }
    try:
        response = requests.get(PROTECTED_URL, headers=headers, timeout=10)
        print(f"✅ Expired token: статус {response.status_code}")
        assert response.status_code == 404, "404 для /api/profile с expired token"
    except requests.exceptions.ConnectionError:
        pytest.skip("Сервер недоступен")