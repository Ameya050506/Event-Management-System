from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from routes import user_bp
from models import db
from models.event import Event
from models.booking import Booking
from datetime import datetime

@user_bp.route('/dashboard')
@login_required
def dashboard():
    # FIXED: Query the user's actual bookings and pass them as 'bookings' to match the template
    user_bookings = Booking.query.filter_by(user_id=current_user.id).order_by(Booking.booking_date.desc()).all()
    return render_template('user/dashboard.html', bookings=user_bookings)

@user_bp.route('/event/<int:event_id>')
@login_required
def event_details(event_id):
    event = Event.query.get_or_404(event_id)
    return render_template('user/event_details.html', event=event)

@user_bp.route('/bookings')
@login_required
def bookings():
    user_bookings = Booking.query.filter_by(user_id=current_user.id).order_by(Booking.booking_date.desc()).all()
    return render_template('user/bookings.html', bookings=user_bookings)