<<<<<<< HEAD
# Online Food Ordering Application – Monolithic Architecture

A classroom demonstration built with **Python Flask**, HTML/CSS and SQLite. All eight features are implemented inside one Flask application and use one shared SQLite database.

## Features
1. Customer registration, login and profile management
2. Restaurant listing and adding restaurant details
3. Menu display and adding menu items
4. Shopping cart: add, update quantity and remove
5. Order placement and order details
6. Simulated payment with Paid / Failed status
7. Order tracking with status updates
8. Delivery assignment and delivery status updates

## Requirements
- Python 3.10 or newer
- pip

## Run on Windows
Open Command Prompt in this folder and run:

```cmd
py -m venv venv
venv\Scripts\activate
py -m pip install -r requirements.txt
py app.py
```

Open `http://127.0.0.1:5000` in your browser.

The SQLite database is created automatically at `database/food_ordering.db` the first time the app starts. Sample restaurants and menu items are inserted automatically.

## Demo flow
1. Register a customer and log in.
2. Add menu items to the cart and update quantities.
3. Place an order.
4. Use the order page to simulate payment.
5. Update order tracking and delivery information.
6. View the order again from My Orders.

## Important classroom note
This is a local educational demo. Payment is simulated; no real money is charged. For production use, passwords must be securely hashed, role-based admin/delivery access must be added, and a real payment gateway must be integrated.
=======
# food-ordering-monolithic-URK24CS1263
Online Food Ordering Application developed using Flask and SQLite with a Monolithic Architecture. Includes user management, restaurant management, menu management, shopping cart, order management, simulated payment, order tracking, and delivery management.
>>>>>>> 89a4caa0c444746d0905dfbd355c803000ee0bd6
