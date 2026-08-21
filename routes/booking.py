from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from routes import booking_bp 
from models import db
from models.event import Event
from models.booking import Booking
from models.waitlist import Waitlist
from models.coupon import Coupon
from decimal import Decimal

@booking_bp.route('/booking/reserve/<int:event_id>', methods=['POST'])
@login_required
def reserve(event_id):
    event = Event.query.get_or_404(event_id)
    quantity = int(request.form.get('quantity', 1))
    promo_code_input = request.form.get('promo_code', '').strip().upper()
    
    # Calculate base price
    base_price = event.ticket_price * quantity
    discount_amount = Decimal('0.00')
    
    # Process optional promo coupon deduction
    if promo_code_input and event.available_seats >= quantity:
        coupon = Coupon.query.filter_by(code=promo_code_input, is_active=True).first()
        if coupon:
            if coupon.uses_count < coupon.max_uses:
                discount_multiplier = Decimal(str(coupon.discount_percent)) / Decimal('100')
                discount_amount = base_price * discount_multiplier
                coupon.uses_count += 1
                flash(f"Promo code '{coupon.code}' applied! Saved ${discount_amount:.2f}", "success")
            else:
                flash("This promotional code has reached its usage limit.", "warning")
        else:
            flash("Invalid or expired promotional code.", "danger")

    final_cost = base_price - discount_amount

    # Scenario A: Seats are available for direct purchase
    if event.available_seats >= quantity:
        new_booking = Booking(
            user_id=current_user.id,
            event_id=event.id,
            quantity=quantity,
            total_price=final_cost,
            status='Confirmed'
        )
        event.available_seats -= quantity
        db.session.add(new_booking)
        db.session.commit()
        flash(f"Success! Your booking for {event.name} has been confirmed.", "success")
        return redirect(url_for('user.bookings'))

    # Scenario B: Event is full, add user to Waitlist cleanly
    else:
        new_waitlist = Waitlist(
            user_id=current_user.id,
            event_id=event.id,
            quantity=quantity,
            status='Waiting'
        )
        db.session.add(new_waitlist)
        db.session.commit()
        flash(f"{event.name} is currently full. You have been placed on the waitlist queue!", "info")
        return redirect(url_for('index'))

@booking_bp.route('/booking/cancel/<int:booking_id>', methods=['POST'])
@login_required
def cancel_booking(booking_id):
    booking = Booking.query.get_or_404(booking_id)

    if booking.user_id != current_user.id:
        flash("Unauthorized cancellation request.", "danger")
        return redirect(url_for('user.bookings'))

    event = booking.event
    booking.status = 'Cancelled'
    event.available_seats += booking.quantity

    next_in_line = Waitlist.query.filter_by(event_id=event.id, status='Waiting')\
                                 .order_by(Waitlist.joined_at.asc()).first()

    if next_in_line and event.available_seats >= next_in_line.quantity:
        auto_booking = Booking(
            user_id=next_in_line.user_id,
            event_id=event.id,
            quantity=next_in_line.quantity,
            total_price=event.ticket_price * next_in_line.quantity,
            status='Confirmed'
        )
        event.available_seats -= next_in_line.quantity
        next_in_line.status = 'Promoted'
        db.session.add(auto_booking)

    db.session.commit()
    flash("Your admission reservation has been cancelled. Seat returned to active inventory pool.", "warning")
    return redirect(url_for('user.bookings'))