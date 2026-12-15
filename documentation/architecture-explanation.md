# Monolithic Architecture – Explanation

The Online Food Ordering Application follows a **monolithic architecture**. The complete system is developed and deployed as one Flask application. The frontend pages send HTTP requests to routes in the same Flask application. Those routes perform the application logic and access one shared SQLite database.

## Main components
- **Customer / Browser:** The customer opens the application, registers or logs in, browses restaurants and menu items, manages the cart, places orders and checks order status.
- **Frontend:** HTML templates in `templates/` and CSS in `static/`. Forms and links send requests to Flask routes.
- **Single Flask Application (`app.py`):** Contains all eight feature modules: User Management, Restaurant Management, Menu Management, Shopping Cart, Order Management, Payment Management, Order Tracking and Delivery Management.
- **Shared Database:** SQLite database at `database/food_ordering.db`. All modules read and update shared tables such as users, restaurants, menu_items, orders and order_items.

## Internal communication
The feature modules communicate through Python functions and Flask routes within the same application. For example, checkout reads cart items, creates an order and order items in the shared database. Payment, tracking and delivery routes update the same order record.

## Why this is monolithic
All features are packaged in one application, share one codebase and use one database. The application is started with one command (`py app.py`); the features are not separately deployed services.

## Advantages
- Simple to develop, run and demonstrate for a small project.
- Internal function calls are straightforward.
- One database makes order and payment-status data easy to access.

## Limitations
- A change or failure in the single application can affect the whole system.
- Scaling one feature independently is difficult.
- As the application grows, `app.py` can become harder to maintain.
