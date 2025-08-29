import pytest
from fastapi.testclient import TestClient
from datetime import datetime, timedelta, timezone

from main import app
from src.database import COUPONS_DB

client = TestClient(app)

@pytest.fixture(autouse=True)
def clear_db():
    # Clear the in-memory DB before each test
    COUPONS_DB.clear()
    yield

def test_create_and_get_coupon():
    # Create a coupon
    response = client.post(
        "/coupons",
        json={"type": "cart-wise", "details": {"threshold": 100, "discount": 10}},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["type"] == "cart-wise"
    assert "id" in data
    coupon_id = data["id"]

    # Get the specific coupon
    response = client.get(f"/coupons/{coupon_id}")
    assert response.status_code == 200
    assert response.json()["id"] == coupon_id

    # Get all coupons
    response = client.get("/coupons")
    assert response.status_code == 200
    assert len(response.json()) == 1

def test_delete_coupon():
    response = client.post(
        "/coupons",
        json={"type": "product-wise", "details": {"product_id": 1, "discount": 20}},
    )
    coupon_id = response.json()["id"]

    delete_response = client.delete(f"/coupons/{coupon_id}")
    assert delete_response.status_code == 204

    get_response = client.get(f"/coupons/{coupon_id}")
    assert get_response.status_code == 404

def test_update_coupon():
    response = client.post(
        "/coupons",
        json={"type": "cart-wise", "details": {"threshold": 100, "discount": 10}},
    )
    coupon_id = response.json()["id"]

    update_response = client.put(
        f"/coupons/{coupon_id}",
        json={"details": {"threshold": 200, "discount": 15}},
    )
    assert update_response.status_code == 200
    data = update_response.json()
    assert data["details"]["threshold"] == 200
    assert data["details"]["discount"] == 15

def test_apply_coupon_with_expiration():
    # 1. Create an expired coupon
    yesterday = (datetime.now(timezone.utc) - timedelta(days=1)).isoformat()
    client.post(
        "/coupons",
        json={
            "type": "cart-wise",
            "details": {"threshold": 50, "discount": 10},
            "end_date": yesterday,
        },
    )

    # 2. Create a future coupon
    tomorrow = (datetime.now(timezone.utc) + timedelta(days=1)).isoformat()
    client.post(
        "/coupons",
        json={
            "type": "product-wise",
            "details": {"product_id": 1, "discount": 99},
            "start_date": tomorrow,
        },
    )

    # 3. Create a valid, active coupon
    response = client.post(
        "/coupons",
        json={
            "type": "cart-wise",
            "details": {"threshold": 50, "discount": 20},
        },
    )
    active_coupon_id = response.json()["id"]

    cart = {"items": [{"product_id": 1, "quantity": 1, "price": 100}]}

    # Check applicable coupons - should only find the active one
    response = client.post("/applicable-coupons", json={"items": cart["items"]})
    assert response.status_code == 200
    applicable_coupons = response.json()
    assert len(applicable_coupons) == 1
    assert applicable_coupons[0]["coupon_id"] == active_coupon_id

    # Apply the active coupon
    response = client.post(f"/apply-coupon/{active_coupon_id}", json=cart)
    assert response.status_code == 200
    updated_cart = response.json()
    assert updated_cart["total_discount"] == 20.0 # 20% of 100
    assert updated_cart["final_price"] == 80.0