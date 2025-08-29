from src.strategies.base_strategy import BaseCouponStrategy
from src.schemas import Cart, CouponOut

class ProductWiseStrategy(BaseCouponStrategy):
    def is_applicable(self, cart: Cart, coupon: CouponOut) -> bool:
        if not self.is_date_valid(coupon):
            return False
        product_id = coupon.details.get("product_id")
        return any(item.product_id == product_id for item in cart.items)

    def calculate_discount(self, cart: Cart, coupon: CouponOut) -> float:
        if not self.is_applicable(cart, coupon):
            return 0.0
        product_id = coupon.details.get("product_id")
        discount_percentage = coupon.details.get("discount", 0)
        discount = 0.0
        for item in cart.items:
            if item.product_id == product_id:
                item_total = item.price * item.quantity
                discount += (item_total * discount_percentage) / 100
        return discount