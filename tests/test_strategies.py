import pytest
from datetime import datetime, timedelta, timezone
from src.schemas import Cart, CouponOut
from src.strategies.cart_wise_strategy import CartWiseStrategy
from src.strategies.product_wise_strategy import ProductWiseStrategy
from src.strategies.bxgy_strategy import BxGyStrategy

# --- Fixtures ---

@pytest.fixture
def sample_cart():
    return Cart(items=[
        {"product_id": 1, "quantity": 2, "price": 50},  # Total 100
        {"product_id": 2, "quantity": 1, "price": 150}, # Total 150
    ]) # Grand Total 250

@pytest.fixture
def bxgy_cart():
    return Cart(items=[
        {"product_id": 10, "quantity": 2, "price": 100}, # Buy item
        {"product_id": 11, "quantity": 1, "price": 100}, # Buy item
        {"product_id": 20, "quantity": 1, "price": 50},  # Get item (cheaper)
        {"product_id": 21, "quantity": 1, "price": 60},  # Get item (pricier)
    ])

# --- Test Cases ---

def test_cart_wise_strategy(sample_cart):
    strategy = CartWiseStrategy()
    coupon = CouponOut(
        type="cart-wise",
        details={"threshold": 200, "discount": 10}
    )
    assert strategy.is_applicable(sample_cart, coupon) is True
    assert strategy.calculate_discount(sample_cart, coupon) == 25.0

def test_product_wise_strategy(sample_cart):
    strategy = ProductWiseStrategy()
    coupon = CouponOut(
        type="product-wise",
        details={"product_id": 2, "discount": 20}
    )
    assert strategy.is_applicable(sample_cart, coupon) is True
    assert strategy.calculate_discount(sample_cart, coupon) == 30.0 # 20% of 150

def test_bxgy_strategy(bxgy_cart):
    strategy = BxGyStrategy()
    coupon = CouponOut(
        type="bxgy",
        details={
            "buy_products": [10, 11], "buy_quantity": 3,
            "get_products": [20, 21], "get_quantity": 1,
            "repetition_limit": 1
        }
    )
    assert strategy.is_applicable(bxgy_cart, coupon) is True
    # Discount should be the price of the cheapest "get" item
    assert strategy.calculate_discount(bxgy_cart, coupon) == 50.0

def test_date_validation():
    strategy = CartWiseStrategy()
    cart = Cart(items=[{"product_id": 1, "quantity": 1, "price": 100}])

    # Expired coupon
    expired_coupon = CouponOut(
        type="cart-wise", details={"threshold": 50, "discount": 10},
        end_date=datetime.now(timezone.utc) - timedelta(days=1)
    )
    assert strategy.is_applicable(cart, expired_coupon) is False

    # Future coupon
    future_coupon = CouponOut(
        type="cart-wise", details={"threshold": 50, "discount": 10},
        start_date=datetime.now(timezone.utc) + timedelta(days=1)
    )
    assert strategy.is_applicable(cart, future_coupon) is False

    # Active coupon
    active_coupon = CouponOut(
        type="cart-wise", details={"threshold": 50, "discount": 10},
        start_date=datetime.now(timezone.utc) - timedelta(days=1),
        end_date=datetime.now(timezone.utc) + timedelta(days=1)
    )
    assert strategy.is_applicable(cart, active_coupon) is True