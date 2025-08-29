# Monk Commerce: Coupons Management API

This project is a RESTful API for managing and applying various types of discount coupons for an e-commerce platform, as per the task specification for Monk Commerce 2025.

The primary focus of this implementation is on creating a clean, maintainable, and extensible architecture using a **Strategy Design Pattern**. The solution is built with FastAPI for high performance and automatic API documentation, and includes a comprehensive suite of unit tests using Pytest.

**Live API Documentation (after running the server):** [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

---

## How to Run

1.  **Setup Virtual Environment:**
    ```bash
    python -m venv venv
    .\\venv\\Scripts\\activate
    ```
2.  **Install Dependencies:**
    ```bash
    pip install -r requirements.txt
    ```
3.  **Run Unit Tests (Optional but Recommended):**
    ```bash
    pytest
    ```
4.  **Start the Server:**
    ```bash
    uvicorn main:app --reload
    ```

---

## Examples of Implemented Coupon Cases

This section details how the API handles the specific examples provided in the task document.

### 1. Cart-wise Coupon: 10% off on carts over Rs. 100
* **Condition:** Cart total > 100
* **Discount:** 10% off the entire cart
* **Implementation:** This is achieved by creating a coupon with the following payload. The `CartWiseStrategy` correctly calculates the total cart value and applies the discount only if it exceeds the `threshold`.
    ```json
    {
      "type": "cart-wise",
      "details": {
        "threshold": 100,
        "discount": 10
      }
    }
    ```

### 2. Product-wise Coupon: 20% off on Product A
* **Condition:** Product A is in the cart
* **Discount:** 20% off Product A
* **Implementation:** This is handled by creating a coupon targeting a specific `product_id`. The `ProductWiseStrategy` checks for the presence of this product and applies the discount only to that item.
    ```json
    {
      "type": "product-wise",
      "details": {
        "product_id": 1,
        "discount": 20
      }
    }
    ```

### 3. BxGy Coupon: Buy 2, Get 1 Free (b2g1)
* **Condition:** Buy 2 products from a "buy" array (e.g., [X, Y, Z]) and get 1 product from a "get" array (e.g., [A, B, C]) for free.
* **Implementation:** The `BxGyStrategy` handles this by counting the total quantity of items from the `buy_products` list. If the count meets the `buy_quantity`, it makes the cheapest item from the `get_products` list free.
    ```json
    {
      "type": "bxgy",
      "details": {
        "buy_products": [1, 2, 3],
        "get_products": [4, 5, 6],
        "buy_quantity": 2,
        "get_quantity": 1,
        "repetition_limit": 1
      }
    }
    ```
* **Scenarios Handled:**
    * **Cart `[X, Y, A]`:** The coupon is **applicable**. The user has 2 items from the "buy" list, so item 'A' becomes free.
    * **Cart `[X, Z, C]`:** The coupon is **applicable**. The user has 2 items from the "buy" list, so item 'C' becomes free.
    * **Cart `[X, A, B]`:** The coupon is **not applicable**. The user only has 1 item from the "buy" list, which is less than the required `buy_quantity` of 2.

### 4. BxGy with Repetition Limit
* **Condition:** If the repetition limit is 3 for a "b2g1" coupon, a user can claim the offer up to 3 times.
* **Implementation:** The `BxGyStrategy` calculates how many times the offer can be applied (`applications = total_buy_quantity // buy_quantity_needed`) and caps this number at the `repetition_limit`.
* **Scenario Handled:**
    * **Cart with 6 "buy" items and 3 "get" items:** For a `b2g1` coupon with `repetition_limit: 3`, the logic calculates `6 // 2 = 3` applications. Since this does not exceed the limit, the user gets `3 * 1 = 3` items for free. The 3 cheapest items from the "get" list will be discounted.

---

## Implemented Features

### 1. Full Coupon CRUD API
A complete set of endpoints for managing the lifecycle of coupons is available:
* **`POST /coupons`**: Creates a new coupon.
* **`GET /coupons`**: Retrieves a list of all existing coupons.
* **`GET /coupons/{id}`**: Retrieves a single coupon by its unique ID.
* **`PUT /coupons/{id}`**: Updates the `type`, `details`, or dates of an existing coupon.
* **`DELETE /coupons/{id}`**: Removes a coupon from the system.

### 2. Bonus Features
* **Expiration Dates:** Coupons support optional `start_date` and `end_date` fields. The API automatically filters out coupons that are not yet active or have expired.
* **Unit Tests:** The project includes a comprehensive test suite using `pytest` to ensure the reliability of the API and business logic.

---

## Unimplemented Cases & Future Improvements

This section lists a wide variety of use cases and features that were considered but not implemented due to time constraints.

### Coupon Subtypes & Variations
* **Fixed Amount Discounts:** Instead of just percentages, allow for fixed discounts (e.g., "₹100 off on carts over ₹1000" or "₹50 off Product X").
* **Discount with Cap:** A common real-world scenario (e.g., "20% off, up to a maximum of ₹250").
* **Free Shipping:** A special coupon type that reduces the shipping cost to zero, potentially with conditions like a minimum cart value.
* **Category/Brand-Wide Discounts:** Applying a discount to all products belonging to a specific category ("15% off all Electronics") or brand ("10% off all Nike products").

### Advanced BxGy Scenarios
* **BOGO (Buy One, Get One) Variations:** "Buy One, Get One at 50% off".
* **Combination Deals:** "Buy a Laptop and get 50% off a Mouse".
* **Tiered BxGy:** "Buy 2, Get 1 Free. Buy 4, Get 3 Free."

### Coupon Constraints & Rules Engine
* **Coupon Stacking Rules:** Logic to define if and how multiple coupons can be applied to the same cart.
* **Usage Limits:** "Once per customer" or "First 100 customers only".
* **User/Segment-Specific Coupons:** "New User Discount" or "For Gold members only".

---

## Limitations of the Current Implementation

* **No Persistence:** The application uses an in-memory list as a database. All data is lost when the server restarts.
* **No User Context:** The API is not aware of users, so features like "once per customer" limits are not possible.
* **Stateless Cart:** The cart is passed in every API request. The server does not maintain any session state.
* **Simplified Product Model:** The system only knows about `product_id`, `quantity`, and `price`. It has no concept of categories or brands.

---

## Assumptions

To ensure the correct and predictable functionality of the implemented cases, the following assumptions have been made:

1.  **Single Coupon Application:** The `/apply-coupon/{id}` endpoint assumes only one coupon can be applied to a cart at a time.
2.  **Accurate Cart Data:** It is assumed that the product prices in the cart payload are accurate.
3.  **Integer Product IDs:** All `product_id` values are assumed to be integers.
4.  **Currency Consistency:** All monetary values are assumed to be in the same currency.
5.  **UTC Timezone:** All dates (`start_date`, `end_date`) are handled as timezone-aware UTC datetimes to ensure consistency.
