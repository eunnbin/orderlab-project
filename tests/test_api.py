import pytest
from fastapi.testclient import TestClient

from orderlab.api import create_app


@pytest.fixture
def client():
    return TestClient(create_app())


@pytest.fixture
def created_order(client):
    response = client.post("/orders", json={"price": 10000, "quantity": 2})
    assert response.status_code == 201
    return response.json()


def test_create_and_get(client):
    r = client.post("/orders", json={"price": 10000, "quantity": 2})
    assert r.status_code == 201
    assert r.json() == {"id": 1, "subtotal": 20000}

    g = client.get("/orders/1")
    assert g.status_code == 200
    assert g.json() == {"id": 1, "subtotal": 20000}


def test_get_created_order(client, created_order):
    response = client.get(f"/orders/{created_order['id']}")
    assert response.status_code == 200
    assert response.json() == created_order


def test_ids_increase(client, created_order):
    second = client.post("/orders", json={"price": 500, "quantity": 3})
    assert second.status_code == 201
    assert second.json() == {"id": created_order["id"] + 1, "subtotal": 1500}


def test_state_is_isolated_between_apps():
    # 새 app 마다 저장소가 비어 있어야 한다 (테스트 간 상태 오염 방지)
    first = TestClient(create_app())
    first.post("/orders", json={"price": 100, "quantity": 1})
    second = TestClient(create_app())
    assert second.get("/orders/1").status_code == 404


def test_list_orders_empty(client):
    response = client.get("/orders")
    assert response.status_code == 200
    assert response.json() == []


def test_list_orders(client, created_order):
    client.post("/orders", json={"price": 500, "quantity": 3})
    response = client.get("/orders")
    assert response.status_code == 200
    assert response.json() == [created_order, {"id": 2, "subtotal": 1000}]


def test_zero_price_allowed(client):
    response = client.post("/orders", json={"price": 0, "quantity": 1})
    assert response.status_code == 201
    assert response.json()["subtotal"] == 0


@pytest.mark.parametrize(
    "payload",
    [
        {"price": 100, "quantity": 0},  # 수량 > 0 위반
        {"price": -1, "quantity": 1},  # 가격 >= 0 위반
        {"price": 100},  # 필수 필드 누락
        {"price": "abc", "quantity": 1},  # 타입 오류
    ],
)
def test_invalid_order(client, payload):
    response = client.post("/orders", json=payload)
    assert response.status_code == 422


def test_invalid_quantity(client):
    response = client.post("/orders", json={"price": 100, "quantity": 0})
    assert response.status_code == 422


def test_not_found(client):
    response = client.get("/orders/999")
    assert response.status_code == 404
    assert response.json() == {"detail": "Not found"}
