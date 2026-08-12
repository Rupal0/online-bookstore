from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'super-secret-bookstore-key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///bookstore.db'
db = SQLAlchemy(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# --- Database Models ---
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(150), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)

class Book(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    author = db.Column(db.String(200), nullable=False)
    price = db.Column(db.Float, nullable=False)
    stock = db.Column(db.Integer, default=10)

class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    total_price = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(50), default='Completed')

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# --- Routes ---
@app.route('/')
def index():
    books = Book.query.all()
    return render_template('index.html', books=books)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password, password):
            login_user(user)
            return redirect(url_for('index'))
        flash('Invalid credentials. Please try again.')
    return render_template('auth.html', action='Login')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        if User.query.filter_by(username=username).first():
            flash('Username already exists.')
            return redirect(url_for('register'))
        new_user = User(username=username, password=generate_password_hash(password, method='pbkdf2:sha256'))
        db.session.add(new_user)
        db.session.commit()
        login_user(new_user)
        return redirect(url_for('index'))
    return render_template('auth.html', action='Register')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    session.pop('cart', None)
    return redirect(url_for('index'))

# --- Cart & Checkout Routes ---
@app.route('/add_to_cart/<int:book_id>', methods=['POST'])
@login_required
def add_to_cart(book_id):
    if 'cart' not in session:
        session['cart'] = []
    
    book = Book.query.get_or_404(book_id)
    if book.stock > 0:
        session['cart'].append(book_id)
        session.modified = True
        flash(f'"{book.title}" added to your cart!')
    else:
        flash('Sorry, this book is out of stock.')
    return redirect(url_for('index'))

@app.route('/cart')
@login_required
def cart():
    cart_item_ids = session.get('cart', [])
    cart_items = []
    total = 0
    for book_id in cart_item_ids:
        book = Book.query.get(book_id)
        if book:
            cart_items.append(book)
            total += book.price
    return render_template('cart.html', cart_items=cart_items, total=total)

@app.route('/remove_from_cart/<int:book_id>', methods=['POST'])
@login_required
def remove_from_cart(book_id):
    if 'cart' in session and book_id in session['cart']:
        session['cart'].remove(book_id)
        session.modified = True
        flash('Item removed from cart.')
    return redirect(url_for('cart'))

@app.route('/checkout', methods=['POST'])
@login_required
def checkout():
    cart_item_ids = session.get('cart', [])
    if not cart_item_ids:
        flash('Your cart is empty.')
        return redirect(url_for('cart'))
    
    total = 0
    for book_id in cart_item_ids:
        book = Book.query.get(book_id)
        if book and book.stock > 0:
            book.stock -= 1
            total += book.price
            
    if total > 0:
        new_order = Order(user_id=current_user.id, total_price=total)
        db.session.add(new_order)
        db.session.commit()
        session.pop('cart', None) # Clear the cart
        flash('Checkout successful! Thank you for your purchase.')
    else:
        flash('Checkout failed. Items may be out of stock.')
        
    return redirect(url_for('index'))

# --- Admin Routes ---
@app.route('/admin', methods=['GET', 'POST'])
@login_required
def admin():
    if not current_user.is_admin:
        flash('Access denied. Admins only.')
        return redirect(url_for('index'))
        
    if request.method == 'POST':
        title = request.form.get('title')
        author = request.form.get('author')
        price = float(request.form.get('price'))
        stock = int(request.form.get('stock'))
        
        new_book = Book(title=title, author=author, price=price, stock=stock)
        db.session.add(new_book)
        db.session.commit()
        flash('New book added to inventory!')
        return redirect(url_for('admin'))
        
    books = Book.query.all()
    return render_template('admin.html', books=books)

@app.route('/admin/delete/<int:book_id>', methods=['POST'])
@login_required
def delete_book(book_id):
    if not current_user.is_admin:
        return redirect(url_for('index'))
        
    book = Book.query.get_or_404(book_id)
    db.session.delete(book)
    db.session.commit()
    flash('Book deleted successfully.')
    return redirect(url_for('admin'))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        # Create a default admin if none exists
        if not User.query.filter_by(username='admin').first():
            admin = User(username='admin', password=generate_password_hash('admin123', method='pbkdf2:sha256'), is_admin=True)
            db.session.add(admin)
            db.session.commit()
    app.run(debug=True)