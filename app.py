from flask import Flask, render_template, request, session, redirect, url_for, jsonify, flash
from datetime import datetime
import json

# Initialize the Flask application
app = Flask(__name__)
app.secret_key = 'your-secret-key-change-in-production-2025'

# Simple user database (in production, use a real database)
USERS = {
    'admin@bakery.com': {'password': 'admin123', 'name': 'Admin User'},
    'customer@example.com': {'password': 'customer123', 'name': 'Customer User'},
    'test@gmail.com': {'password': 'test123', 'name': 'Test User'},
    'user@gmail.com': {'password': 'password123', 'name': 'Demo User'},
    'demo@example.com': {'password': 'demo123', 'name': 'Demo Account'}
}

# --- Helper Functions ---

def is_logged_in():
    """Check if user is logged in"""
    return 'user_email' in session

def get_cart():
    """Get current user's cart from session"""
    if 'cart' not in session:
        session['cart'] = []
    return session['cart']

def save_cart(cart):
    """Save cart to session"""
    session['cart'] = cart

# --- Route Definitions ---

@app.route('/')
@app.route('/home')
def home():
    # Render the main homepage template
    cart = get_cart()
    user_name = session.get('user_name', '') if is_logged_in() else ''
    return render_template('home.html', logged_in=is_logged_in(), cart_count=len(cart), user_name=user_name)

@app.route('/menu')
def menu():
    # Render the Menu page template
    cart = get_cart()
    return render_template('Menu.html', logged_in=is_logged_in(), cart_count=len(cart))

@app.route('/contact')
def contact():
    # Render the contact page template
    return render_template('contact.html', logged_in=is_logged_in())

@app.route('/records')
def records():
    # Render the records page template
    cart = get_cart()
    orders = session.get('orders', [])
    final_orders = session.get('final_orders', [])
    custom_orders = session.get('custom_orders', [])
    return render_template('records.html', logged_in=is_logged_in(), cart=cart, orders=orders, final_orders=final_orders, custom_orders=custom_orders, cart_count=len(cart))

@app.route('/customize')
def customize():
    # Render the customize page template
    return render_template('customize.html', logged_in=is_logged_in())

@app.route('/submit_custom_order', methods=['POST'])
def submit_custom_order():
    """Save customized cake order to records"""
    if not is_logged_in():
        return jsonify({'success': False, 'message': 'Please login to submit custom orders'}), 401
    
    data = request.json
    
    # Get order details
    size = data.get('size', {})
    flavor = data.get('flavor', {})
    frosting = data.get('frosting', {})
    filling = data.get('filling', {})
    custom_message = data.get('custom_message', '')
    total_price = data.get('total_price', '0.00')
    
    # Create custom order record
    if 'custom_orders' not in session:
        session['custom_orders'] = []
    
    custom_order = {
        'order_id': len(session['custom_orders']) + 1,
        'order_type': 'Custom Cake',
        'user_email': session['user_email'],
        'user_name': session.get('user_name', 'Customer'),
        'size': size.get('name', ''),
        'size_price': size.get('value', 0),
        'flavor': flavor.get('name', ''),
        'flavor_price': flavor.get('value', 0),
        'frosting': frosting.get('name', ''),
        'frosting_price': frosting.get('value', 0),
        'filling': filling.get('name', ''),
        'filling_price': filling.get('value', 0),
        'custom_message': custom_message,
        'total_price': total_price,
        'date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'status': 'Quote Requested'
    }
    
    session['custom_orders'].append(custom_order)
    
    # Also add to cart if user wants
    cart = get_cart()
    cart_item = {
        'id': len(cart) + 1,
        'product_name': f"Custom Cake - {size.get('name', '')}",
        'quantity': 1,
        'size': f"{size.get('name', '')} | {flavor.get('name', '')} | {frosting.get('name', '')}",
        'price': total_price,
        'added_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    }
    cart.append(cart_item)
    save_cart(cart)
    
    # Auto-save to regular orders as well
    if 'orders' not in session:
        session['orders'] = []
    
    order = {
        'order_id': len(session['orders']) + 1,
        'user_email': session['user_email'],
        'user_name': session.get('user_name', 'Customer'),
        'product': f"Custom Cake - {size.get('name', '')}",
        'quantity': 1,
        'size': f"{flavor.get('name', '')} | {frosting.get('name', '')} | {filling.get('name', '')}",
        'price': total_price,
        'date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'status': 'Quote Requested'
    }
    
    session['orders'].append(order)
    
    return jsonify({
        'success': True,
        'message': 'Your custom cake order has been saved!',
        'order_id': custom_order['order_id']
    })

@app.route('/login', methods=['GET', 'POST'])
def login():
    # If already logged in, redirect to account
    if is_logged_in():
        return redirect(url_for('records'))
    
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        
        # Debug: Print received values (remove in production)
        print(f"Login attempt: email={email}, password_length={len(password)}")
        
        # Validate inputs
        if not email or not password:
            flash('Please enter both email and password', 'error')
            return render_template('login.html', logged_in=False)
        
        # Check credentials (case-insensitive email matching)
        email_lower = email.lower()
        if email_lower in USERS:
            if USERS[email_lower]['password'] == password:
                session['user_email'] = email_lower
                session['user_name'] = USERS[email_lower]['name']
                session.permanent = True
                print(f"Login successful for: {email_lower}")
                # Automatically redirect to account/records page after login
                return redirect(url_for('records'))
            else:
                flash('Invalid password', 'error')
                print(f"Login failed: wrong password for {email_lower}")
        else:
            flash('Invalid email or password', 'error')
            print(f"Login failed: email not found {email_lower}")
        
        return render_template('login.html', logged_in=False)
    
    # Render the login page template
    return render_template('login.html', logged_in=False)

@app.route('/logout')
def logout():
    # Clear session and redirect to home
    session.clear()
    return redirect(url_for('home'))

@app.route('/add_to_cart', methods=['POST'])
def add_to_cart():
    """Add item to cart (only if logged in)"""
    if not is_logged_in():
        return jsonify({'success': False, 'message': 'Please login to add items to cart'}), 401
    
    data = request.json
    product_name = data.get('product_name')
    quantity = int(data.get('quantity', 1))
    size = data.get('size', '')
    price = data.get('price', '0.00')
    
    cart = get_cart()
    
    # Add item to cart
    cart_item = {
        'id': len(cart) + 1,
        'product_name': product_name,
        'quantity': quantity,
        'size': size,
        'price': price,
        'added_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    }
    
    cart.append(cart_item)
    save_cart(cart)
    
    # Auto-save to orders/records
    if 'orders' not in session:
        session['orders'] = []
    
    order = {
        'order_id': len(session['orders']) + 1,
        'user_email': session['user_email'],
        'user_name': session.get('user_name', 'Customer'),
        'product': product_name,
        'quantity': quantity,
        'size': size,
        'price': price,
        'date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'status': 'Pending'
    }
    
    session['orders'].append(order)
    
    return jsonify({
        'success': True,
        'message': f'{product_name} added to cart!',
        'cart_count': len(cart)
    })

@app.route('/remove_from_cart', methods=['POST'])
def remove_from_cart():
    """Remove item from cart"""
    if not is_logged_in():
        return jsonify({'success': False, 'message': 'Please login'}), 401
    
    data = request.json
    item_id = int(data.get('item_id'))
    
    cart = get_cart()
    cart = [item for item in cart if item['id'] != item_id]
    save_cart(cart)
    
    return jsonify({
        'success': True,
        'message': 'Item removed from cart',
        'cart_count': len(cart)
    })

@app.route('/clear_cart', methods=['POST'])
def clear_cart():
    """Clear entire cart"""
    if not is_logged_in():
        return jsonify({'success': False, 'message': 'Please login'}), 401
    
    save_cart([])
    return jsonify({'success': True, 'message': 'Cart cleared', 'cart_count': 0})

@app.route('/submit_order', methods=['POST'])
def submit_order():
    """Submit final order with customer details"""
    if not is_logged_in():
        return jsonify({'success': False, 'message': 'Please login'}), 401
    
    data = request.json
    cart = get_cart()
    
    if not cart:
        return jsonify({'success': False, 'message': 'Cart is empty'}), 400
    
    # Create final order with customer details
    final_order = {
        'order_id': len(session.get('final_orders', [])) + 1,
        'user_email': session['user_email'],
        'user_name': data.get('name', session.get('user_name', 'Customer')),
        'phone': data.get('phone', ''),
        'address': data.get('address', ''),
        'items': cart.copy(),
        'total_items': sum(item['quantity'] for item in cart),
        'date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'status': 'Submitted'
    }
    
    if 'final_orders' not in session:
        session['final_orders'] = []
    
    session['final_orders'].append(final_order)
    
    # Clear cart after order submission
    save_cart([])
    
    return jsonify({
        'success': True,
        'message': 'Order submitted successfully!',
        'order_id': final_order['order_id']
    })

@app.route('/search', methods=['GET'])
def search():
    # Handle search queries
    query = request.args.get('search')
    return render_template('search_results.html', query=query)

if __name__ == '__main__':
    # Run the application with debug mode enabled
    app.run(debug=True)
