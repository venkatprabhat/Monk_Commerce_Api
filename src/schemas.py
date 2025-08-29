import uuid
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Literal, Optional
from datetime import datetime

# --- Cart Schemas ---

class CartItem(BaseModel):
    product_id: int
    quantity: int
    price: float

class Cart(BaseModel):
    items: List[CartItem]

# --- Coupon Schemas ---

class CouponBase(BaseModel):
    type: Literal['cart-wise', 'product-wise', 'bxgy']
    details: Dict[str, Any]
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None

class CouponCreate(CouponBase):
    pass

# Schema for updating a coupon. All fields are optional.
class CouponUpdate(BaseModel):
    type: Optional[Literal['cart-wise', 'product-wise', 'bxgy']] = None
    details: Optional[Dict[str, Any]] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None

class CouponOut(CouponBase):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))

# --- API Response Schemas ---

class ApplicableCoupon(BaseModel):
    coupon_id: str
    type: str
    discount: float

class UpdatedCart(BaseModel):
    items: List[Dict[str, Any]]
    total_price: float
    total_discount: float
    final_price: float