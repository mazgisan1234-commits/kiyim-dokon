import os
import sqlite3
import uuid
from flask import Flask, render_template, request, redirect, url_for, session, flash, g

from payments.click import init_click_payment
from payments.payme import init_payme_payment

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-oʻzgartiring")

DB_PATH = os.path.join(os.path.dirname(__file__), "store.db")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "admin123")


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(exception=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    db = sqlite3.connect(DB_PATH)
    db.executescript(
        """
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT,
            price INTEGER NOT NULL,
            size TEXT,
            image_url TEXT,
            in_stock INTEGER DEFAULT 1
        );

        CREATE TABLE IF NOT EXISTS orders (
            id TEXT PRIMARY KEY,
            customer_name TEXT,
            phone TEXT,
            address TEXT,
            items_json TEXT,
            total INTEGER,
            payment_method TEXT,
            status TEXT DEFAULT 'kutilmoqda'
        );
        """
    )
    # Namuna mahsulotlar (agar boʻsh boʻlsa)
    count = db.execute("SELECT COUNT(*) FROM products").fetchone()[0]
    if count == 0:
        db.executemany(
            "INSERT INTO products (name, description, price, size, image_url) VALUES (?, ?, ?, ?, ?)",
            [
                ("Oversize futbolka", "100% paxta, erkin fason", 89000, "S/M/L/XL", "https://placehold.co/500x650?text=Futbolka"),
                ("Klassik jinsi shim", "Toʻgʻri kesim, koʻk rang", 249000, "28-34", "https://placehold.co/500x650?text=Jinsi"),
                ("Yengil kurtka", "Bahor-kuz mavsumiga moʻljallangan", 349000, "S/M/L", "https://placehold.co/500x650?text=Kurtka"),
            ],
        )
        db.commit()
    db.close()


def get_cart_items(db):
    cart = session.get("cart", {})
    items = []
    total = 0
    for pid, qty in cart.items():
        p = db.execute("SELECT * FROM products WHERE id = ?", (pid,)).fetchone()
        if p:
            subtotal = p["price"] * qty
            total += subtotal
            items.append({"product": p, "qty": qty, "subtotal": subtotal})
    return items, total


@app.route("/")
def index():
    db = get_db()
    products = db.execute("SELECT * FROM products WHERE in_stock = 1").fetchall()
    return render_template("index.html", products=products)


@app.route("/mahsulot/<int:product_id>")
def product_detail(product_id):
    db = get_db()
    product = db.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
    if not product:
        flash("Mahsulot topilmadi")
        return redirect(url_for("index"))
    return render_template("product.html", product=product)


@app.route("/savatga-qoshish/<int:product_id>", methods=["POST"])
def add_to_cart(product_id):
    cart = session.get("cart", {})
    key = str(product_id)
    cart[key] = cart.get(key, 0) + 1
    session["cart"] = cart
    flash("Mahsulot savatga qoʻshildi")
    return redirect(request.referrer or url_for("index"))


@app.route("/savat")
def cart_view():
    db = get_db()
    items, total = get_cart_items(db)
    return render_template("cart.html", items=items, total=total)


@app.route("/savat/olib-tashlash/<int:product_id>", methods=["POST"])
def remove_from_cart(product_id):
    cart = session.get("cart", {})
    cart.pop(str(product_id), None)
    session["cart"] = cart
    return redirect(url_for("cart_view"))


@app.route("/checkout", methods=["GET", "POST"])
def checkout():
    db = get_db()
    items, total = get_cart_items(db)
    if not items:
        flash("Savat boʻsh")
        return redirect(url_for("index"))

    if request.method == "POST":
        order_id = str(uuid.uuid4())[:8]
        name = request.form.get("name")
        phone = request.form.get("phone")
        address = request.form.get("address")
        payment_method = request.form.get("payment_method")

        import json
        items_json = json.dumps(
            [{"id": it["product"]["id"], "name": it["product"]["name"], "qty": it["qty"], "price": it["product"]["price"]} for it in items]
        )

        db.execute(
            "INSERT INTO orders (id, customer_name, phone, address, items_json, total, payment_method) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (order_id, name, phone, address, items_json, total, payment_method),
        )
        db.commit()
        session["cart"] = {}

        if payment_method == "click":
            pay_url = init_click_payment(order_id, total)
        elif payment_method == "payme":
            pay_url = init_payme_payment(order_id, total)
        else:
            pay_url = None

        return render_template("order_success.html", order_id=order_id, pay_url=pay_url, payment_method=payment_method)

    return render_template("checkout.html", items=items, total=total)


# ---- Oddiy admin panel (mahsulot qoʻshish) ----
@app.route("/admin", methods=["GET", "POST"])
def admin():
    if request.method == "POST":
        if request.form.get("password") != ADMIN_PASSWORD:
            flash("Parol notoʻgʻri")
            return redirect(url_for("admin"))
        session["is_admin"] = True
        return redirect(url_for("admin"))

    if not session.get("is_admin"):
        return render_template("admin_login.html")

    db = get_db()
    products = db.execute("SELECT * FROM products").fetchall()
    return render_template("admin.html", products=products)


@app.route("/admin/mahsulot-qoshish", methods=["POST"])
def admin_add_product():
    if not session.get("is_admin"):
        return redirect(url_for("admin"))
    db = get_db()
    db.execute(
        "INSERT INTO products (name, description, price, size, image_url) VALUES (?, ?, ?, ?, ?)",
        (
            request.form.get("name"),
            request.form.get("description"),
            int(request.form.get("price", 0)),
            request.form.get("size"),
            request.form.get("image_url") or "https://placehold.co/500x650?text=Mahsulot",
        ),
    )
    db.commit()
    flash("Mahsulot qoʻshildi")
    return redirect(url_for("admin"))


# ---- Toʻlov tizimlaridan qaytadigan webhook'lar (Click / Payme) ----
@app.route("/payments/click/callback", methods=["POST"])
def click_callback():
    # Click.uz PREPARE/COMPLETE soʻrovlarini shu yerda qayta ishlaysiz.
    # Rasmiy hujjat: https://docs.click.uz -> Merchant API
    return {"error": 0, "error_note": "Success"}


@app.route("/payments/payme/callback", methods=["POST"])
def payme_callback():
    # Payme Merchant API (JSON-RPC) soʻrovlarini shu yerda qayta ishlaysiz.
    # Rasmiy hujjat: https://developer.help.paycom.uz
    return {"result": {"success": True}}


if __name__ == "__main__":
    init_db()
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
else:
    init_db()
