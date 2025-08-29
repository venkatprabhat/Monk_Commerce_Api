from fastapi import FastAPI, HTTPException, Body, Path
from typing import List

from src import schemas, services

app = FastAPI(
    title="Monk Commerce Coupon Management API",
    description="A RESTful API to manage and apply e-commerce discount coupons.",
)

# --- Coupon Management CRUD Endpoints ---

@app.post("/coupons", response_model=schemas.CouponOut, status_code=201, tags=["Coupon Management"])
def create_new_coupon(coupon: schemas.CouponCreate):
    """Create a new coupon of a specific type."""
    try:
        return services.create_coupon(coupon)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/coupons", response_model=List[schemas.CouponOut], tags=["Coupon Management"])
def retrieve_all_coupons():
    """Retrieve a list of all created coupons."""
    return services.get_all_coupons()

@app.get("/coupons/{coupon_id}", response_model=schemas.CouponOut, tags=["Coupon Management"])
def retrieve_single_coupon(coupon_id: str = Path(..., description="The ID of the coupon to retrieve.")):
    """Retrieve a specific coupon by its ID."""
    try:
        return services.find_coupon_by_id(coupon_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@app.put("/coupons/{coupon_id}", response_model=schemas.CouponOut, tags=["Coupon Management"])
def update_specific_coupon(
    coupon_data: schemas.CouponUpdate,
    coupon_id: str = Path(..., description="The ID of the coupon to update.")
):
    """Update an existing coupon's details by its ID."""
    try:
        return services.update_coupon(coupon_id, coupon_data)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@app.delete("/coupons/{coupon_id}", status_code=204, tags=["Coupon Management"])
def delete_specific_coupon(coupon_id: str = Path(..., description="The ID of the coupon to delete.")):
    """Delete a specific coupon by its ID."""
    try:
        services.delete_coupon(coupon_id)
        return None # Return a 204 No Content response on success
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


# --- Coupon Application Endpoints ---

@app.post("/applicable-coupons", response_model=List[schemas.ApplicableCoupon], tags=["Coupon Application"])
def get_applicable_coupons(cart: schemas.Cart):
    """
    Fetch all coupons applicable to a given cart and see the potential discount from each.
    """
    return services.find_applicable_coupons(cart)

@app.post("/apply-coupon/{coupon_id}", response_model=schemas.UpdatedCart, tags=["Coupon Application"])
def apply_specific_coupon(
    cart: schemas.Cart,
    coupon_id: str = Path(..., description="The ID of the coupon to apply.")
):
    """
    Apply a specific coupon to the cart and return the updated cart with the final discounted price.
    """
    try:
        updated_cart = services.apply_coupon_to_cart(coupon_id, cart)
        return updated_cart
    except ValueError as e:
        status_code = 404 if "not found" in str(e).lower() else 400
        raise HTTPException(status_code=status_code, detail=str(e))