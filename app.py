from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
from functools import wraps
from pathlib import Path

app = Flask(__name__)
app.secret_key = "change-this-secret-key-for-classroom-demo"
BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "database" / "food_ordering.db"

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    (BASE_DIR / "database").mkdir(exist_ok=True)
    with get_db() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL, email TEXT UNIQUE NOT NULL, password TEXT NOT NULL,
            phone TEXT DEFAULT '', address TEXT DEFAULT ''
        );
        CREATE TABLE IF NOT EXISTS restaurants (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL, location TEXT NOT NULL, description TEXT DEFAULT ''
        );
        CREATE TABLE IF NOT EXISTS menu_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            restaurant_id INTEGER NOT NULL, name TEXT NOT NULL,
            description TEXT DEFAULT '', price REAL NOT NULL,
            FOREIGN KEY(restaurant_id) REFERENCES restaurants(id)
        );
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
            total REAL NOT NULL, status TEXT NOT NULL DEFAULT 'Placed',
            payment_status TEXT NOT NULL DEFAULT 'Pending',
            delivery_status TEXT NOT NULL DEFAULT 'Not assigned',
            delivery_person TEXT DEFAULT '', delivery_phone TEXT DEFAULT '',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(user_id) REFERENCES users(id)
        );
        CREATE TABLE IF NOT EXISTS order_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT, order_id INTEGER NOT NULL,
            item_name TEXT NOT NULL, quantity INTEGER NOT NULL, price REAL NOT NULL,
            FOREIGN KEY(order_id) REFERENCES orders(id)
        );
        """)
        if db.execute("SELECT COUNT(*) FROM restaurants").fetchone()[0] == 0:
            r1 = db.execute("INSERT INTO restaurants(name,location,description) VALUES(?,?,?)",
                            ("Dosa Delight", "Coimbatore", "South Indian favourites")).lastrowid
            r2 = db.execute("INSERT INTO restaurants(name,location,description) VALUES(?,?,?)",
                            ("Spice Hub", "Coimbatore", "Popular meals and fried rice")).lastrowid
            db.executemany("INSERT INTO menu_items(restaurant_id,name,description,price) VALUES(?,?,?,?)", [
                (r1, "Masala Dosa", "Crispy dosa with potato masala", 80),
                (r1, "Idli (2 pcs)", "Steamed idlis with chutney", 40),
                (r2, "Veg Fried Rice", "Rice tossed with vegetables", 110),
                (r2, "Paneer Butter Masala", "Paneer in creamy tomato gravy", 150)
            ])
init_db()
def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get("user_id"):
            flash("Please log in first.")
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapper

@app.route("/")
def index():
    with get_db() as db:
        restaurants = db.execute("SELECT * FROM restaurants ORDER BY name").fetchall()
        menu = db.execute("""SELECT m.*, r.name AS restaurant_name
                             FROM menu_items m JOIN restaurants r ON r.id=m.restaurant_id
                             ORDER BY r.name, m.name""").fetchall()
    return render_template("index.html", restaurants=restaurants, menu=menu)

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name, email = request.form["name"].strip(), request.form["email"].strip().lower()
        password = request.form["password"]
        if not name or not email or not password:
            flash("Please fill in all required fields.")
        else:
            try:
                with get_db() as db:
                    db.execute("INSERT INTO users(name,email,password,phone,address) VALUES(?,?,?,?,?)",
                               (name, email, password, request.form.get("phone",""), request.form.get("address","")))
                flash("Registration successful. Please log in.")
                return redirect(url_for("login"))
            except sqlite3.IntegrityError:
                flash("That email is already registered.")
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        with get_db() as db:
            user = db.execute("SELECT * FROM users WHERE email=? AND password=?",
                              (request.form["email"].strip().lower(), request.form["password"])).fetchone()
        if user:
            session["user_id"], session["user_name"] = user["id"], user["name"]
            return redirect(url_for("index"))
        flash("Invalid email or password.")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))

@app.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    with get_db() as db:
        if request.method == "POST":
            db.execute("UPDATE users SET name=?, phone=?, address=? WHERE id=?",
                       (request.form["name"], request.form.get("phone",""),
                        request.form.get("address",""), session["user_id"]))
            session["user_name"] = request.form["name"]
            flash("Customer details updated.")
        user = db.execute("SELECT * FROM users WHERE id=?", (session["user_id"],)).fetchone()
    return render_template("profile.html", user=user)

@app.route("/restaurant/add", methods=["POST"])
def add_restaurant():
    name, location = request.form.get("name","").strip(), request.form.get("location","").strip()
    if name and location:
        with get_db() as db:
            db.execute("INSERT INTO restaurants(name,location,description) VALUES(?,?,?)",
                       (name, location, request.form.get("description","")))
        flash("Restaurant added.")
    return redirect(url_for("index"))

@app.route("/menu/add", methods=["POST"])
def add_menu_item():
    try:
        with get_db() as db:
            db.execute("INSERT INTO menu_items(restaurant_id,name,description,price) VALUES(?,?,?,?)",
                       (int(request.form["restaurant_id"]), request.form["name"].strip(),
                        request.form.get("description",""), float(request.form["price"])))
        flash("Menu item added.")
    except (ValueError, KeyError, sqlite3.Error):
        flash("Could not add menu item. Check the details.")
    return redirect(url_for("index"))

def get_cart():
    return session.setdefault("cart", {})

@app.route("/cart/add/<int:item_id>", methods=["POST"])
def cart_add(item_id):
    with get_db() as db:
        item = db.execute("SELECT * FROM menu_items WHERE id=?", (item_id,)).fetchone()
    if item:
        cart = get_cart()
        key = str(item_id)
        cart[key] = cart.get(key, 0) + 1
        session.modified = True
        flash("Item added to cart.")
    return redirect(url_for("index"))

@app.route("/cart")
def cart():
    cart_data, total = [], 0
    ids = session.get("cart", {})
    with get_db() as db:
        for item_id, quantity in ids.items():
            item = db.execute("SELECT * FROM menu_items WHERE id=?", (int(item_id),)).fetchone()
            if item:
                subtotal = item["price"] * quantity
                total += subtotal
                cart_data.append({"item": item, "quantity": quantity, "subtotal": subtotal})
    return render_template("cart.html", cart_data=cart_data, total=total)

@app.route("/cart/update/<int:item_id>", methods=["POST"])
def cart_update(item_id):
    quantity = int(request.form.get("quantity", 0))
    cart = get_cart()
    if quantity <= 0:
        cart.pop(str(item_id), None)
    else:
        cart[str(item_id)] = min(quantity, 20)
    session.modified = True
    return redirect(url_for("cart"))

@app.route("/checkout", methods=["POST"])
@login_required
def checkout():
    ids = session.get("cart", {})
    if not ids:
        flash("Your cart is empty.")
        return redirect(url_for("cart"))
    with get_db() as db:
        rows, total = [], 0
        for item_id, quantity in ids.items():
            item = db.execute("SELECT * FROM menu_items WHERE id=?", (int(item_id),)).fetchone()
            if item:
                rows.append((item["name"], quantity, item["price"]))
                total += item["price"] * quantity
        if not rows:
            flash("Your cart is empty.")
            return redirect(url_for("cart"))
        order_id = db.execute("INSERT INTO orders(user_id,total) VALUES(?,?)",
                              (session["user_id"], total)).lastrowid
        db.executemany("INSERT INTO order_items(order_id,item_name,quantity,price) VALUES(?,?,?,?)",
                       [(order_id, name, qty, price) for name, qty, price in rows])
    session["cart"] = {}
    flash("Order placed successfully. Complete the simulated payment below.")
    return redirect(url_for("order_detail", order_id=order_id))

@app.route("/orders")
@login_required
def orders():
    with get_db() as db:
        orders = db.execute("SELECT * FROM orders WHERE user_id=? ORDER BY id DESC",
                            (session["user_id"],)).fetchall()
    return render_template("orders.html", orders=orders)

@app.route("/order/<int:order_id>")
@login_required
def order_detail(order_id):
    with get_db() as db:
        order = db.execute("SELECT * FROM orders WHERE id=? AND user_id=?",
                           (order_id, session["user_id"])).fetchone()
        if not order:
            flash("Order not found.")
            return redirect(url_for("orders"))
        items = db.execute("SELECT * FROM order_items WHERE order_id=?", (order_id,)).fetchall()
    return render_template("order_detail.html", order=order, items=items)

@app.route("/payment/<int:order_id>", methods=["POST"])
@login_required
def payment(order_id):
    result = request.form.get("result", "success")
    with get_db() as db:
        order = db.execute("SELECT * FROM orders WHERE id=? AND user_id=?",
                           (order_id, session["user_id"])).fetchone()
        if order:
            status = "Paid" if result == "success" else "Failed"
            db.execute("UPDATE orders SET payment_status=? WHERE id=?", (status, order_id))
            flash("Simulated payment " + status.lower() + ".")
    return redirect(url_for("order_detail", order_id=order_id))

@app.route("/order/<int:order_id>/tracking", methods=["POST"])
@login_required
def tracking(order_id):
    status = request.form.get("status", "Preparing")
    allowed = ["Placed", "Preparing", "Out for delivery", "Delivered", "Cancelled"]
    if status in allowed:
        with get_db() as db:
            db.execute("UPDATE orders SET status=? WHERE id=? AND user_id=?",
                       (status, order_id, session["user_id"]))
        flash("Order tracking status updated (classroom demo).")
    return redirect(url_for("order_detail", order_id=order_id))

@app.route("/order/<int:order_id>/delivery", methods=["POST"])
@login_required
def delivery(order_id):
    with get_db() as db:
        db.execute("""UPDATE orders SET delivery_person=?, delivery_phone=?, delivery_status=?
                      WHERE id=? AND user_id=?""",
                   (request.form.get("delivery_person",""), request.form.get("delivery_phone",""),
                    request.form.get("delivery_status","Assigned"), order_id, session["user_id"]))
    flash("Delivery details updated.")
    return redirect(url_for("order_detail", order_id=order_id))

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
