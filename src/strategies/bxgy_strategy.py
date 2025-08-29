from src.strategies.base_strategy import BaseCouponStrategy
from src.schemas import Cart, CouponOut
from typing import List

class BxGyStrategy(BaseCouponStrategy):
    def _get_items_by_ids(self, cart: Cart, product_ids: List[int]):
        return [item for item in cart.items if item.product_id in product_ids]

    def is_applicable(self, cart: Cart, coupon: CouponOut) -> bool:
        if not self.is_date_valid(coupon):
            return False
        details = coupon.details
        buy_items_in_cart = self._get_items_by_ids(cart, details.get("buy_products", []))
        get_items_in_cart = self._get_items_by_ids(cart, details.get("get_products", []))
        total_buy_quantity = sum(item.quantity for item in buy_items_in_cart)
        total_get_quantity = sum(item.quantity for item in get_items_in_cart)
        return (total_buy_quantity >= details.get("buy_quantity", 1) and
                total_get_quantity >= details.get("get_quantity", 1))

    def calculate_discount(self, cart: Cart, coupon: CouponOut) -> float:
        if not self.is_applicable(cart, coupon):
            return 0.0
        details = coupon.details
        buy_items_in_cart = self._get_items_by_ids(cart, details.get("buy_products", []))
        get_items_in_cart = self._get_items_by_ids(cart, details.get("get_products", []))
        total_buy_quantity = sum(item.quantity for item in buy_items_in_cart)

        applications = min(
            total_buy_quantity // details.get("buy_quantity", 1),
            details.get("repetition_limit", 1)
        )
        free_items_count = applications * details.get("get_quantity", 1)

        get_items_expanded = []
        for item in get_items_in_cart:
            get_items_expanded.extend([item] * item.quantity)
        get_items_expanded.sort(key=lambda x: x.price)

        discount = sum(item.price for item in get_items_expanded[:free_items_count])
        return discount