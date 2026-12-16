"""API 层集成测试：走真实路由 + 中间件 + 全局异常处理器，
但底层 service 被替换成内存实现，所以依然不碰数据库。
"""
from fastapi.testclient import TestClient

API = "/api/v1/users"


def test_create_user(client: TestClient) -> None:
    resp = client.post(API, json={"name": "小明", "email": "ming@example.com"})

    assert resp.status_code == 201
    body = resp.json()
    assert body["id"] == 1
    assert body["role"] == "member"
    assert resp.headers["X-Request-ID"]  # 中间件生效


def test_duplicate_email_returns_409(client: TestClient) -> None:
    client.post(API, json={"name": "小明", "email": "a@b.com"})
    resp = client.post(API, json={"name": "小红", "email": "a@b.com"})

    assert resp.status_code == 409
    # 统一错误结构来自 core.exceptions
    assert resp.json()["error"]["code"] == "email_already_exists"


def test_invalid_body_returns_422(client: TestClient) -> None:
    resp = client.post(API, json={"name": "", "email": "not-an-email"})

    assert resp.status_code == 422
    assert resp.json()["error"]["code"] == "validation_error"


def test_get_missing_user_returns_404(client: TestClient) -> None:
    resp = client.get(f"{API}/9999")

    assert resp.status_code == 404
    assert resp.json()["error"]["code"] == "user_not_found"


def test_list_users_with_pagination(client: TestClient) -> None:
    for i in range(3):
        client.post(API, json={"name": f"用户{i}", "email": f"u{i}@b.com"})

    resp = client.get(API, params={"offset": 1, "limit": 1})

    assert resp.status_code == 200
    assert resp.json()["total"] == 3
    assert [u["name"] for u in resp.json()["items"]] == ["用户1"]


def test_delete_requires_api_key(client: TestClient) -> None:
    user_id = client.post(API, json={"name": "小明", "email": "x@b.com"}).json()["id"]

    # 没有 API Key → 401
    assert client.delete(f"{API}/{user_id}").status_code == 401

    # 带上正确 Key → 204
    resp = client.delete(f"{API}/{user_id}", headers={"X-API-Key": "demo-key"})
    assert resp.status_code == 204
    assert client.get(f"{API}/{user_id}").status_code == 404