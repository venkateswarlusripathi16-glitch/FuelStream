from flask import render_template, url_for, flash, redirect, request, session
from flask_login import login_user, current_user, logout_user, login_required
from werkzeug.security import generate_password_hash, check_password_hash
from app import app, db
from models import User, Order, FuelPrice, Inventory
from forms import LoginForm, RegistrationForm, OrderForm, PaymentForm, AdminOrderUpdateForm
from datetime import datetime

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and check_password_hash(user.password_hash, form.password.data):
            login_user(user)
            next_page = request.args.get('next')
            flash('Login successful!', 'success')
            if user.is_admin:
                return redirect(url_for('admin_dashboard'))
            return redirect(next_page) if next_page else redirect(url_for('index'))
        else:
            flash('Invalid email or password', 'danger')
    
    return render_template('login.html', form=form)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(
            username=form.username.data,
            email=form.email.data,
            phone=form.phone.data,
            address=form.address.data,
            password_hash=generate_password_hash(form.password.data)
        )
        db.session.add(user)
        db.session.commit()
        flash('Registration successful! You can now log in.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html', form=form)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))

@app.route('/order', methods=['GET', 'POST'])
@login_required
def order_fuel():
    if current_user.is_admin:
        flash('Admins cannot place orders. Please use a customer account.', 'warning')
        return redirect(url_for('admin_dashboard'))
    
    form = OrderForm()
    if form.validate_on_submit():
        fuel_type = form.fuel_type.data
        quantity = form.quantity.data
        
        # Check inventory
        available = Inventory.get_available_quantity(fuel_type)
        if quantity > available:
            flash(f'Insufficient {fuel_type} inventory. Available: {available} liters', 'danger')
            return render_template('order.html', form=form)
        
        # Calculate pricing
        price_per_liter = FuelPrice.get_current_price(fuel_type)
        total_amount = quantity * price_per_liter
        
        # Store order data in session for payment
        session['order_data'] = {
            'fuel_type': fuel_type,
            'quantity': quantity,
            'price_per_liter': price_per_liter,
            'total_amount': total_amount,
            'delivery_address': form.delivery_address.data,
            'notes': form.notes.data
        }
        
        return redirect(url_for('payment'))
    
    return render_template('order.html', form=form)

@app.route('/payment', methods=['GET', 'POST'])
@login_required
def payment():
    if current_user.is_admin:
        return redirect(url_for('admin_dashboard'))
    
    order_data = session.get('order_data')
    if not order_data:
        flash('No order data found. Please place an order first.', 'warning')
        return redirect(url_for('order_fuel'))
    
    form = PaymentForm()
    if form.validate_on_submit():
        # Create order in database
        order = Order(
            user_id=current_user.id,
            fuel_type=order_data['fuel_type'],
            quantity=order_data['quantity'],
            price_per_liter=order_data['price_per_liter'],
            total_amount=order_data['total_amount'],
            delivery_address=order_data['delivery_address'],
            notes=order_data['notes'],
            status='confirmed',
            payment_status='completed'
        )
        db.session.add(order)
        
        # Update inventory
        inventory = Inventory.query.filter_by(fuel_type=order_data['fuel_type']).first()
        if inventory:
            inventory.available_quantity -= order_data['quantity']
            inventory.last_updated = datetime.utcnow()
        else:
            # Create inventory record
            inventory = Inventory(
                fuel_type=order_data['fuel_type'],
                available_quantity=10000.0 - order_data['quantity'],
                last_updated=datetime.utcnow()
            )
            db.session.add(inventory)
        
        db.session.commit()
        
        # Clear session data
        session.pop('order_data', None)
        
        flash('Payment successful! Your fuel delivery order has been confirmed.', 'success')
        return redirect(url_for('order_history'))
    
    return render_template('payment.html', form=form, order_data=order_data)

@app.route('/order-history')
@login_required
def order_history():
    if current_user.is_admin:
        return redirect(url_for('admin_dashboard'))
    
    orders = Order.query.filter_by(user_id=current_user.id).order_by(Order.order_date.desc()).all()
    return render_template('order_history.html', orders=orders)

@app.route('/admin')
@login_required
def admin_dashboard():
    if not current_user.is_admin:
        flash('Access denied. Admin privileges required.', 'danger')
        return redirect(url_for('index'))
    
    # Get statistics
    total_orders = Order.query.count()
    pending_orders = Order.query.filter_by(status='pending').count()
    completed_orders = Order.query.filter_by(status='delivered').count()
    total_customers = User.query.filter_by(is_admin=False).count()
    
    # Get recent orders
    recent_orders = Order.query.order_by(Order.order_date.desc()).limit(10).all()
    
    # Get inventory status
    petrol_inventory = Inventory.get_available_quantity('petrol')
    diesel_inventory = Inventory.get_available_quantity('diesel')
    
    return render_template('admin.html', 
                         total_orders=total_orders,
                         pending_orders=pending_orders,
                         completed_orders=completed_orders,
                         total_customers=total_customers,
                         recent_orders=recent_orders,
                         petrol_inventory=petrol_inventory,
                         diesel_inventory=diesel_inventory)

@app.route('/admin/order/<int:order_id>/update', methods=['POST'])
@login_required
def update_order_status(order_id):
    if not current_user.is_admin:
        flash('Access denied. Admin privileges required.', 'danger')
        return redirect(url_for('index'))
    
    order = Order.query.get_or_404(order_id)
    new_status = request.form.get('status')
    
    if new_status in ['pending', 'confirmed', 'delivering', 'delivered', 'cancelled']:
        order.status = new_status
        if new_status == 'delivered':
            order.delivery_date = datetime.utcnow()
        db.session.commit()
        flash(f'Order #{order_id} status updated to {new_status}', 'success')
    else:
        flash('Invalid status', 'danger')
    
    return redirect(url_for('admin_dashboard'))

@app.context_processor
def inject_fuel_prices():
    return {
        'petrol_price': FuelPrice.get_current_price('petrol'),
        'diesel_price': FuelPrice.get_current_price('diesel')
    }
