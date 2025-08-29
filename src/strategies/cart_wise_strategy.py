from src.strategies.base_strategy import BaseCouponStrategy
from src.schemas import Cart, CouponOut

class CartWiseStrategy(BaseCouponStrategy):
    def is_applicable(self, cart: Cart, coupon: CouponOut) -> bool:
        if not self.is_date_valid(coupon):
            return False
        cart_total = self._calculate_cart_total(cart)
        return cart_total > coupon.details.get("threshold", 0)

    def calculate_discount(self, cart: Cart, coupon: CouponOut) -> float:
        if not self.is_applicable(cart, coupon):
            return 0.0
        cart_total = self._calculate_cart_total(cart)
        discount_percentage = coupon.details.get("discount", 0)
        return (cart_total * discount_percentage) / 100