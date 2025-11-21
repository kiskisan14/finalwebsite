import json
from datetime import datetime
from flask import Flask, render_template, request, redirect, session, url_for, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.secret_key = "kiskisan_kian_secret"

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///breada.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)

ORDER_STATUS_CHOICES = ["Pending", "Preparing", "Out for Delivery", "Completed"]


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="customer")  # customer or admin
    approved = db.Column(db.Boolean, default=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    price = db.Column(db.Float, nullable=False)
    stock = db.Column(db.Integer, nullable=False, default=0)
    is_active = db.Column(db.Boolean, default=True)
    date_created = db.Column(db.DateTime, default=db.func.current_timestamp())


class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    customer_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    product_name = db.Column(db.String(100), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    total_price = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), default="Pending")
    date_created = db.Column(db.DateTime, default=db.func.current_timestamp())

    # Delivery & payment info
    full_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    address = db.Column(db.String(255), nullable=False)
    city = db.Column(db.String(50), nullable=False)
    postal_code = db.Column(db.String(20), nullable=False)
    delivery_date = db.Column(db.Date, nullable=False)
    payment_method = db.Column(db.String(20), nullable=False)

    customer = db.relationship('User', backref='orders')
    items = db.relationship('OrderItem', backref='order', cascade='all, delete-orphan')


class OrderItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('order.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'), nullable=False)
    product_name = db.Column(db.String(100), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    unit_price = db.Column(db.Float, nullable=False)

    product = db.relationship('Product', backref='order_items')


def build_order_from_form(form_data, customer_id, product_meta=None):

    product_meta = product_meta or {}

    product_name = product_meta.get('product_name') or form_data.get('product_name')
    quantity_raw = product_meta.get('quantity') or form_data.get('quantity')
    total_price_raw = product_meta.get('total_price') or form_data.get('total_price')
    full_name = form_data.get('full_name')
    email = form_data.get('email')
    phone = form_data.get('phone')
    address = form_data.get('address')
    city = form_data.get('city')
    postal_code = form_data.get('postal_code')
    delivery_date_raw = form_data.get('delivery_date')
    payment_method = form_data.get('payment_method')

    if not product_name:
        raise ValueError("Missing product information.")

    try:
        quantity = int(quantity_raw)
    except (TypeError, ValueError):
        raise ValueError("Invalid quantity supplied.")

    try:
        total_price = float(total_price_raw)
    except (TypeError, ValueError):
        raise ValueError("Invalid total price supplied.")

    try:
        delivery_date = datetime.strptime(delivery_date_raw, "%Y-%m-%d").date()
    except (TypeError, ValueError):
        raise ValueError("Invalid delivery date supplied.")

    required_fields = {
        "full_name": full_name,
        "email": email,
        "phone": phone,
        "address": address,
        "city": city,
        "postal_code": postal_code,
        "payment_method": payment_method,
    }

    missing = [field for field, value in required_fields.items() if not value]
    if missing:
        raise ValueError(f"Missing required fields: {', '.join(missing)}.")

    product_name = product_name[:100]

    return Order(
        customer_id=customer_id,
        product_name=product_name,
        quantity=int(quantity),
        total_price=float(total_price),
        full_name=full_name,
        email=email,
        phone=phone,
        address=address,
        city=city,
        postal_code=postal_code,
        delivery_date=delivery_date,
        payment_method=payment_method
    )


def parse_order_payload(payload_raw):
    try:
        raw_items = json.loads(payload_raw) if payload_raw else []
    except (TypeError, ValueError):
        raise ValueError("Invalid cart data. Please refresh and try again.")

    if not raw_items:
        raise ValueError("Your cart is empty.")

    aggregated = {}
    for item in raw_items:
        name = (item.get('name') or '').strip()
        quantity_raw = item.get('quantity')
        if not name:
            continue
        try:
            quantity = int(quantity_raw)
        except (TypeError, ValueError):
            raise ValueError(f"Invalid quantity for {name}.")
        if quantity < 1:
            continue
        aggregated[name] = aggregated.get(name, 0) + quantity

    if not aggregated:
        raise ValueError("Your cart is empty.")

    return [{"name": name, "quantity": qty} for name, qty in aggregated.items()]


def normalized_items_from_form(form_data):
    payload_raw = form_data.get('order_payload')
    if payload_raw:
        return parse_order_payload(payload_raw)

    product_name = form_data.get('product_name')
    quantity_raw = form_data.get('quantity')
    if not product_name:
        raise ValueError("Missing product information.")
    try:
        quantity = int(quantity_raw)
    except (TypeError, ValueError):
        raise ValueError("Invalid quantity supplied.")
    if quantity < 1:
        raise ValueError("Quantity must be at least 1.")
    return [{"name": product_name, "quantity": quantity}]


def inventory_reservations(normalized_items):
    reservations = []
    errors = []

    for item in normalized_items:
        product = Product.query.filter_by(name=item['name']).first()
        if not product or not product.is_active:
            errors.append(f"{item['name']} is unavailable right now.")
            continue
        if product.stock < item['quantity']:
            errors.append(f"{item['name']} has only {product.stock} left.")
            continue
        reservations.append({"product": product, "quantity": item['quantity']})

    if errors:
        raise ValueError(" ".join(errors))

    return reservations


def product_meta_from_reservations(reservations):
    summary_parts = [f"{info['quantity']}× {info['product'].name}" for info in reservations]
    product_summary = ", ".join(summary_parts)
    total_quantity = sum(info['quantity'] for info in reservations)
    total_price = sum(info['product'].price * info['quantity'] for info in reservations)

    return {
        "product_name": product_summary,
        "quantity": str(total_quantity),
        "total_price": f"{total_price:.2f}"
    }


def create_order_with_inventory(customer, form_data):
    normalized = normalized_items_from_form(form_data)
    reservations = inventory_reservations(normalized)
    meta = product_meta_from_reservations(reservations)

    new_order = build_order_from_form(form_data, customer.id, product_meta=meta)
    db.session.add(new_order)
    db.session.flush()

    for info in reservations:
        product = info['product']
        quantity = info['quantity']
        order_item = OrderItem(
            order_id=new_order.id,
            product_id=product.id,
            product_name=product.name,
            quantity=quantity,
            unit_price=product.price
        )
        db.session.add(order_item)

        product.stock -= quantity
        if product.stock < 0:
            raise ValueError(f"{product.name} just went out of stock. Please try again.")

    return new_order


def redirect_for_role(role):
    if role == 'admin':
        return redirect(url_for('admin'))
    return redirect(url_for('index'))


@app.route('/')
def login():
    if 'username' in session:
        return redirect_for_role(session.get('role'))
    return render_template('login.html')


@app.route('/index')
def index():
    if 'username' not in session:
        return redirect(url_for('login'))
    if session.get('role') == 'admin':
        return redirect(url_for('admin'))
    return render_template('index.html', username=session['username'])

@app.route('/customer')
def customer():
    # Must be logged in
    if 'username' not in session:
        return redirect(url_for('login'))

    # Must be customer
    if session.get('role') != 'customer':
        return "Access Denied", 403

    return render_template('customer.html', username=session['username'])



@app.route('/products')
def products():
    if 'username' not in session:
        return redirect(url_for('login'))
    return render_template('products.html')


@app.route('/about')
def about():
    return render_template('about.html')


@app.route('/contact')
def contact():
    return render_template('contact.html')


@app.route('/order')
def order():
    if 'username' not in session:
        return redirect(url_for('login'))
    return render_template('order.html')


@app.route('/checkout', methods=['GET', 'POST'])
def checkout():
    if 'username' not in session:
        return redirect(url_for('login'))

    customer = User.query.filter_by(username=session['username']).first()

    if request.method == 'POST':
        try:
            new_order = create_order_with_inventory(customer, request.form)
            db.session.commit()
            return render_template('checkout.html', confirmation=True, order=new_order)
        except ValueError as ve:
            db.session.rollback()
            return render_template('checkout.html', confirmation=False, error=str(ve)), 400
        except Exception as e:
            db.session.rollback()
            return f"Error saving order: {e}", 500

    return render_template('checkout.html', confirmation=False)


@app.route('/admin')
def admin():
    if 'role' not in session or session['role'] != 'admin':
        return "Access Denied", 403

    orders = Order.query.order_by(Order.date_created.desc()).all()
    products = Product.query.order_by(Product.name).all()
    return render_template(
        'admin.html',
        users=[],
        orders=orders,
        products=products,
        order_status_choices=ORDER_STATUS_CHOICES
    )


def require_admin():
    if 'role' not in session or session['role'] != 'admin':
        return False
    return True


@app.route('/admin/products/<int:product_id>/stock', methods=['POST'])
def update_product_stock(product_id):
    if not require_admin():
        return "Access Denied", 403

    product = Product.query.get_or_404(product_id)
    stock_raw = request.form.get('stock')

    try:
        stock_value = int(stock_raw)
    except (TypeError, ValueError):
        return "Invalid stock value.", 400

    if stock_value < 0:
        return "Stock cannot be negative.", 400

    product.stock = stock_value
    db.session.commit()

    return redirect(url_for('admin'))


@app.route('/admin/products', methods=['POST'])
def add_product():
    if not require_admin():
        return "Access Denied", 403

    name = (request.form.get('name') or "").strip()
    price_raw = request.form.get('price')
    stock_raw = request.form.get('stock')

    if not name:
        return "Product name is required.", 400

    existing = Product.query.filter_by(name=name).first()
    if existing:
        return "Product with that name already exists.", 400

    try:
        price = float(price_raw)
        stock = int(stock_raw)
    except (TypeError, ValueError):
        return "Invalid price or stock.", 400

    if price < 0 or stock < 0:
        return "Price and stock must be positive.", 400

    product = Product(name=name, price=price, stock=stock)
    db.session.add(product)
    db.session.commit()

    return redirect(url_for('admin'))


@app.route('/api/products/status')
def product_status():
    products = Product.query.order_by(Product.name).all()
    payload = [
        {
            "id": product.id,
            "name": product.name,
            "price": product.price,
            "stock": product.stock,
            "is_active": product.is_active
        }
        for product in products
    ]
    return jsonify(payload)


@app.route('/register')
def register():
    admin_exists = User.query.filter_by(role="admin").first() is not None
    return render_template('register.html', admin_exists=admin_exists)


@app.route('/login', methods=['POST'])
def do_login():
    username = request.form['username']
    password = request.form['password']
    user = User.query.filter_by(username=username).first()

    if not user or not user.check_password(password):
        return render_template('login.html', error="Invalid username or password.")

    session['username'] = user.username
    session['role'] = user.role

    return redirect_for_role(user.role)




@app.route('/register', methods=['POST'])
def do_register():
    username = request.form['new_username']
    password = request.form['new_password']
    role = request.form.get('role', 'customer').strip().lower()
    role = 'admin' if role == 'admin' else 'customer'

    # Check if username already exists
    user = User.query.filter_by(username=username).first()
    if user:
        admin_exists = User.query.filter_by(role="admin").first() is not None
        return render_template('register.html', error="Username already exists.", admin_exists=admin_exists)

    if role == 'admin':
        admin_exists = User.query.filter_by(role="admin").first()
        if admin_exists:
            return render_template('register.html', error="An admin account already exists. Please register as a customer.", admin_exists=True)

    new_user = User(
        username=username,
        role=role,
        approved=True
    )
    new_user.set_password(password)
    db.session.add(new_user)
    db.session.commit()

    session['username'] = username
    session['role'] = role

    return redirect_for_role(role)


@app.route('/manage_accounts')
def manage_accounts():
    if 'role' not in session or session['role'] != 'admin':
        return "Access Denied", 403

    users = User.query.all()  # Fetch all users
    return render_template('manage_accounts.html', users=users)


@app.route('/delete_user/<int:user_id>')
def delete_user(user_id):
    if 'role' not in session or session['role'] != 'admin':
        return "Access Denied", 403

    user = User.query.get(user_id)
    if user:
        db.session.delete(user)
        db.session.commit()

    return redirect(url_for('manage_accounts'))


@app.route('/place_order', methods=['POST'])
def place_order():
    if 'username' not in session:
        return redirect(url_for('login'))

    customer = User.query.filter_by(username=session['username']).first()

    try:
        new_order = create_order_with_inventory(customer, request.form)
        db.session.commit()

        return render_template('order_success.html', order=new_order)

    except ValueError as ve:
        db.session.rollback()
        return str(ve), 400
    except Exception as e:
        db.session.rollback()
        return f"Error saving order: {e}", 500

@app.route('/admin/orders/<int:order_id>/status', methods=['POST'])
def update_order_status(order_id):
    if 'role' not in session or session['role'] != 'admin':
        return "Access Denied", 403

    new_status = request.form.get('status')
    if new_status not in ORDER_STATUS_CHOICES:
        return "Invalid status", 400

    order = Order.query.get_or_404(order_id)
    order.status = new_status
    db.session.commit()

    return redirect(url_for('admin'))

@app.route('/admin/orders')
def admin_orders():
    if 'role' not in session or session['role'] != 'admin':
        return "Access Denied", 403

    orders = Order.query.order_by(Order.date_created.desc()).all()
    products = Product.query.order_by(Product.name).all()
    return render_template(
        'admin.html',
        orders=orders,
        users=[],
        products=products,
        order_status_choices=ORDER_STATUS_CHOICES
    )


@app.route('/logout')
def logout():
    session.pop('username', None)
    session.pop('role', None)  # add this
    return redirect(url_for('login'))



@app.route('/<page>.html')
def html_redirect(page):
    return redirect(url_for(page))


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
