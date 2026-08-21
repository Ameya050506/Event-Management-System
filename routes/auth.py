from flask import render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, current_user, login_required
from werkzeug.security import generate_password_hash, check_password_hash
from routes import auth_bp
from models import db
from models.user import User
from utils.validators import validate_email, validate_password_strength

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    # Redirect if already logged in
    if current_user.is_authenticated:
        if current_user.is_admin:
            return redirect(url_for('admin.dashboard'))
        return redirect(url_for('index')) # FIXED: Standard users are kept on the home deck

    if request.method == 'POST':
        full_name = request.form.get('full_name', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')

        # Business Validation Rules
        if not full_name or not email or not password:
            flash('All fields are required.', 'danger')
            return render_template('register.html')

        if not validate_email(email):
            flash('Please enter a valid email address.', 'danger')
            return render_template('register.html')

        if not validate_password_strength(password):
            flash('Password must be at least 6 characters long.', 'danger')
            return render_template('register.html')

        if password != confirm_password:
            flash('Passwords do not match.', 'danger')
            return render_template('register.html')

        # Check for duplicate email addresses
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            flash('Email address is already registered.', 'danger')
            return render_template('register.html')

        # Securely hash password and save user context
        hashed_pw = generate_password_hash(password, method='scrypt')
        
        # Check if this is the first user ever registered (automatically upgrade to Admin for convenience)
        is_first_user = User.query.count() == 0
        
        new_user = User(
            full_name=full_name,
            email=email,
            password_hash=hashed_pw,
            is_admin=is_first_user
        )
        
        db.session.add(new_user)
        db.session.commit()

        if is_first_user:
            flash('First account created successfully as Admin! Please log in.', 'success')
        else:
            flash('Registration successful! Please log in.', 'success')
            
        return redirect(url_for('auth.login'))

    return render_template('register.html')


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        if current_user.is_admin:
            return redirect(url_for('admin.dashboard'))
        return redirect(url_for('index')) # FIXED: Logged-in users hitting login go home

    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')

        user = User.query.filter_by(email=email).first()

        # Validate existence and verify password hash match securely
        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            flash(f'Welcome back, {user.full_name}!', 'success')
            
            # Context-sensitive dashboard redirection
            if user.is_admin:
                return redirect(url_for('admin.dashboard'))
            return redirect(url_for('index')) # FIXED: New logins route smoothly to Home catalog instead of booking lists
        
        flash('Invalid email or password.', 'danger')

    return render_template('login.html')


@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out successfully.', 'info')
    return redirect(url_for('auth.login'))