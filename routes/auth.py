from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SelectField, BooleanField, DateField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Email, Length, EqualTo, Optional
from extensions import db
from models import User, BuyerProfile, SellerProfile
from flask_login import login_user, logout_user
from utils.notification import send_verification_email
from itsdangerous import URLSafeTimedSerializer

auth_bp = Blueprint('auth', __name__)


# Forms ------------------------------------------------
class BuyerRegistrationForm(FlaskForm):
    full_name = StringField('Full Name', validators=[DataRequired()])
    email = StringField('Email Address', validators=[DataRequired(), Email()])
    phone = StringField('Phone Number', validators=[DataRequired(), Length(min=10, max=20)])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=8)])
    confirm_password = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password')])
    city = StringField('City/Location', validators=[DataRequired()])
    state = StringField('State', validators=[DataRequired()])
    pincode = StringField('Pincode', validators=[DataRequired(), Length(min=6, max=10)])
    date_of_birth = DateField('Date of Birth', validators=[Optional()])
    gender = SelectField('Gender', choices=[('', 'Select'), ('Male', 'Male'), ('Female', 'Female'), ('Other', 'Other')], validators=[Optional()])
    preferred_language = SelectField('Preferred Language', choices=[('English', 'English')], default='English')
    terms = BooleanField('Accept Terms & Conditions', validators=[DataRequired()])
    submit = SubmitField('Register')


class SellerRegistrationForm(FlaskForm):
    business_name = StringField('Business Name', validators=[DataRequired()])
    owner_name = StringField('Owner Name', validators=[DataRequired()])
    email = StringField('Email Address', validators=[DataRequired(), Email()])
    phone = StringField('Phone Number', validators=[DataRequired(), Length(min=10, max=20)])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=8)])
    confirm_password = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password')])
    business_type = SelectField('Business Type', choices=[('Retailer', 'Retailer'), ('Wholesaler', 'Wholesaler'), ('Manufacturer', 'Manufacturer')], validators=[DataRequired()])
    gst_number = StringField('GST Number', validators=[Optional()])
    business_address = TextAreaField('Business Address', validators=[DataRequired()])
    city = StringField('City', validators=[DataRequired()])
    state = StringField('State', validators=[DataRequired()])
    pincode = StringField('Pincode', validators=[DataRequired(), Length(min=6, max=10)])
    business_category = StringField('Business Category', validators=[DataRequired()])
    years_in_business = SelectField('Years in Business', choices=[('1-2', '1-2'), ('3-5', '3-5'), ('5+', '5+')], validators=[DataRequired()])
    terms = BooleanField('Accept Terms & Conditions', validators=[DataRequired()])
    submit = SubmitField('Register')


class LoginForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Login')


# Routes ------------------------------------------------
@auth_bp.route('/register/buyer', methods=['GET', 'POST'])
def register_buyer():
    form = BuyerRegistrationForm()
    if form.validate_on_submit():
        existing_user = User.query.filter_by(email=form.email.data).first()
        if existing_user:
            flash('Email already registered.', 'danger')
            return redirect(url_for('auth.register_buyer'))

        user = User(
            email=form.email.data,
            user_type='buyer',
            full_name=form.full_name.data,
            phone=form.phone.data,
            city=form.city.data,
            state=form.state.data,
            pincode=form.pincode.data
        )
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()

        buyer_profile = BuyerProfile(
            user_id=user.id,
            date_of_birth=form.date_of_birth.data,
            gender=form.gender.data,
            preferred_language=form.preferred_language.data
        )
        db.session.add(buyer_profile)
        db.session.commit()

        send_verification_email(user)
        flash('Registration successful! Please check your email to verify.', 'success')
        return redirect(url_for('auth.login'))

    return render_template('auth/register_buyer.html', form=form)


@auth_bp.route('/register/seller', methods=['GET', 'POST'])
def register_seller():
    form = SellerRegistrationForm()
    if form.validate_on_submit():
        existing_user = User.query.filter_by(email=form.email.data).first()
        if existing_user:
            flash('Email already registered.', 'danger')
            return redirect(url_for('auth.register_seller'))

        user = User(
            email=form.email.data,
            user_type='seller',
            full_name=form.owner_name.data,
            phone=form.phone.data,
            city=form.city.data,
            state=form.state.data,
            pincode=form.pincode.data
        )
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()

        seller_profile = SellerProfile(
            user_id=user.id,
            business_name=form.business_name.data,
            business_type=form.business_type.data,
            gst_number=form.gst_number.data,
            business_address=form.business_address.data,
            business_category=form.business_category.data,
            years_in_business=form.years_in_business.data
        )
        db.session.add(seller_profile)
        db.session.commit()

        send_verification_email(user)
        flash('Registration successful! Please check your email to verify.', 'success')
        return redirect(url_for('auth.login'))

    return render_template('auth/register_seller.html', form=form)


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and user.check_password(form.password.data):
            if not user.email_verified:
                flash('Please verify your email first.', 'warning')
                return redirect(url_for('auth.login'))

            login_user(user)
            if user.user_type == 'buyer':
                return redirect(url_for('dashboard.buyer_dashboard'))
            elif user.user_type == 'seller':
                return redirect(url_for('dashboard.seller_dashboard'))
        else:
            flash('Invalid email or password.', 'danger')

    return render_template('auth/login.html', form=form)


@auth_bp.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('auth.login'))


@auth_bp.route('/verify/<token>')
def verify_email(token):
    serializer = URLSafeTimedSerializer(current_app.secret_key)
    try:
        email = serializer.loads(token, salt='email-verify', max_age=3600)
        user = User.query.filter_by(email=email).first()
        if user:
            user.email_verified = True
            db.session.commit()
            flash('Email verified successfully!', 'success')
            return redirect(url_for('auth.login'))
    except:
        flash('Invalid or expired token.', 'danger')
    return redirect(url_for('auth.login'))
