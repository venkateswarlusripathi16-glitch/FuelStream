from app import db
from flask_login import UserMixin
from datetime import datetime
from sqlalchemy import func

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    phone = db.Column(db.String(20))
    address = db.Column(db.Text)
    is_admin = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationship with orders
    orders = db.relationship('Order', backref='customer', lazy=True)

class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    fuel_type = db.Column(db.String(10), nullable=False)  # 'petrol' or 'diesel'
    quantity = db.Column(db.Float, nullable=False)  # in liters
    price_per_liter = db.Column(db.Float, nullable=False)
    total_amount = db.Column(db.Float, nullable=False)
    delivery_address = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(20), default='pending')  # pending, confirmed, delivering, delivered, cancelled
    payment_status = db.Column(db.String(20), default='pending')  # pending, completed, failed
    order_date = db.Column(db.DateTime, default=datetime.utcnow)
    delivery_date = db.Column(db.DateTime)
    notes = db.Column(db.Text)

class FuelPrice(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    fuel_type = db.Column(db.String(10), nullable=False)
    price_per_liter = db.Column(db.Float, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    @staticmethod
    def get_current_price(fuel_type):
        price_record = FuelPrice.query.filter_by(fuel_type=fuel_type).order_by(FuelPrice.updated_at.desc()).first()
        if price_record:
            return price_record.price_per_liter
        # Default prices if not set
        return 95.50 if fuel_type == 'petrol' else 88.75

class Inventory(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    fuel_type = db.Column(db.String(10), nullable=False)
    available_quantity = db.Column(db.Float, nullable=False)  # in liters
    last_updated = db.Column(db.DateTime, default=datetime.utcnow)
    
    @staticmethod
    def get_available_quantity(fuel_type):
        inventory = Inventory.query.filter_by(fuel_type=fuel_type).first()
        if inventory:
            return inventory.available_quantity
        # Default inventory if not set
        return 10000.0
