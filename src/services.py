from typing import Dict, Any, List
from datetime import datetime, timezone

from src.database import COUPONS_DB
from src.schemas import CouponOut, CouponCreate, CouponUpdate, Cart, ApplicableCoupon
from src.strategies.base_strategy import BaseCouponStrategy
from src.strategies.cart_wise_strategy import CartWiseStrategy
from src.strategies.product_wise_strategy import ProductWiseStrategy
from src.strategies.bxgy_strategy import BxGyStrategy

# Strategy mapping
STRATEGIES: Dict[str, BaseCouponStrategy] = {
    "cart-wise": CartWiseStrategy(),
    "product-wise": ProductWiseStrategy(),
    "bxgy": BxGyStrategy(),
}

def get_strategy(coupon_type: str) -> BaseCouponStrategy:
    strategy = STRATEGIES.get(coupon_type)
    if not strategy:
        raise ValueError(f"Invalid coupon type: {coupon_type}")
    return strategy

def find_coupon_by_id(coupon_id: str) -> CouponOut:
    coupon = next((c for c in COUPONS_DB if c.id == coupon_id), None)
    if not coupon:
        raise ValueError("Coupon not found")
    return coupon

def create_coupon(coupon_data: CouponCreate) -> CouponOut:
    get_strategy(coupon_data.type)  # Validate type
    new_coupon = CouponOut(**coupon_data.model_dump())
    COUPONS_DB.append(new_coupon)
    return new_coupon

def get_all_coupons() -> List[CouponOut]:
    return COUPONS_DB

def update_coupon(coupon_id: str, coupon_data: CouponUpdate) -> CouponOut:
    coupon_to_update = find_coupon_by_id(coupon_id)
    update_data = coupon_data.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        if key == 'type':
            get_strategy(value) # Validate new type
        setattr(coupon_to_update, key, value)

    return coupon_to_update

def delete_coupon(coupon_id: str) -> None:
    coupon_index = next((i for i, c in enumerate(COUPONS_DB) if c.id == coupon_id), -1)
    if coupon_index == -1:
        raise ValueError("Coupon not found")
    COUPONS_DB.pop(coupon_index)

def find_applicable_coupons(cart: Cart) -> List[ApplicableCoupon]:
    applicable_list = []
    for coupon in COUPONS_DB:
        strategy = get_strategy(coupon.type)
        if strategy.is_applicable(cart, coupon):
            discount = strategy.calculate_discount(cart, coupon)
            applicable_list.append(
                ApplicableCoupon(coupon_id=coupon.id, type=coupon.type, discount=discount)
            )
    return applicable_list

def apply_coupon_to_cart(coupon_id: str, cart: Cart) -> Dict[str, Any]:
    coupon = find_coupon_by_id(coupon_id)
    strategy = get_strategy(coupon.type)

    if not strategy.is_applicable(cart, coupon):
        raise ValueError("Coupon is not applicable to this cart")

    return strategy.apply_discount(cart, coupon)