from abc import ABC, abstractmethod
from src.schemas import Cart, CouponOut
from typing import Dict, Any
from datetime import datetime, timezone

class BaseCouponStrategy(ABC):
    """Abstract base class for all coupon strategies."""

    def is_date_valid(self, coupon: CouponOut) -> bool:
        """Checks if the coupon is within its valid date range."""
        now = datetime.now(timezone.utc)
        if coupon.start_date and now < coupon.start_date:
            return False
        if coupon.end_date and now > coupon.end_date:
            return False
        return True

    @abstractmethod
    def is_applicable(self, cart: Cart, coupon: CouponOut) -> bool:
        """Checks if the coupon can be applied to the given cart."""
        pass

    @abstractmethod
    def calculate_discount(self, cart: Cart, coupon: CouponOut) -> float:
        """Calculates the discount amount for the given cart."""
        pass

    def _calculate_cart_total(self, cart: Cart) -> float:
        """Helper to calculate the total price of the cart."""
        return sum(item.price * item.quantity for item in cart.items)

    def apply_discount(self, cart: Cart, coupon: CouponOut) -> Dict[str, Any]:
        """Applies the discount and returns the updated cart details."""
        total_price = self._calculate_cart_total(cart)
        total_discount = self.calculate_discount(cart, coupon)
        final_price = total_price - total_discount

        updated_cart_dict = {
            "items": [item.model_dump() for item in cart.items],
            "total_price": total_price,
            "total_discount": total_discount,
            "final_price": final_price,
        }
        return updated_cart_dict