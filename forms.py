from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, FloatField, SelectField, TextAreaField, SubmitField
from wtforms.validators import DataRequired, Email, Length, NumberRange, ValidationError
from models import User

class LoginForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Sign In')

class RegistrationForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=4, max=20)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    phone = StringField('Phone Number', validators=[DataRequired(), Length(min=10, max=15)])
    address = TextAreaField('Address', validators=[DataRequired(), Length(min=10, max=200)])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])
    submit = SubmitField('Register')
    
    def validate_username(self, username):
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError('Username already taken. Please choose a different one.')
    
    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('Email already registered. Please choose a different one.')

class OrderForm(FlaskForm):
    fuel_type = SelectField('Fuel Type', 
                           choices=[('petrol', 'Petrol'), ('diesel', 'Diesel')], 
                           validators=[DataRequired()])
    quantity = FloatField('Quantity (Liters)', 
                         validators=[DataRequired(), NumberRange(min=5, max=500, 
                                   message="Quantity must be between 5 and 500 liters")])
    delivery_address = TextAreaField('Delivery Address', 
                                   validators=[DataRequired(), Length(min=10, max=300)])
    notes = TextAreaField('Special Instructions (Optional)', 
                         validators=[Length(max=200)])
    submit = SubmitField('Proceed to Payment')

class PaymentForm(FlaskForm):
    payment_method = SelectField('Payment Method', 
                                choices=[('card', 'Credit/Debit Card'), 
                                        ('upi', 'UPI'), 
                                        ('wallet', 'Digital Wallet')], 
                                validators=[DataRequired()])
    submit = SubmitField('Complete Payment')

class AdminOrderUpdateForm(FlaskForm):
    status = SelectField('Order Status', 
                        choices=[('pending', 'Pending'), 
                                ('confirmed', 'Confirmed'), 
                                ('delivering', 'Out for Delivery'), 
                                ('delivered', 'Delivered'), 
                                ('cancelled', 'Cancelled')], 
                        validators=[DataRequired()])
    submit = SubmitField('Update Status')
