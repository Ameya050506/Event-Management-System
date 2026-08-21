from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from routes import admin_bp
from models import db
from models.event import Event
from models.booking import Booking
from models.category import Category
from sqlalchemy import func
from datetime import datetime

# A simple custom decorator rule to lock down endpoints to Admins only
def admin_required(func):
    def wrapper(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            flash("Access denied. Administrative privileges required.", "danger")
            return redirect(url_for('auth.login'))
        return func(*args, **kwargs)
    wrapper.__name__ = func.__name__
    return wrapper

@admin_bp.route('/dashboard')
@login_required
@admin_required
def dashboard():
    # 1. High-Level Metrics Calculations
    total_events = Event.query.count()
    total_tickets_sold = db.session.query(func.sum(Booking.quantity)).scalar() or 0
    total_revenue = db.session.query(func.sum(Booking.total_price)).scalar() or 0.00
    
    # 2. Extract Sales Data Points Over Time (For Line Graph Analytics)
    sales_timeline = db.session.query(
        func.date(Booking.booking_date).label('date'),
        func.sum(Booking.total_price).label('daily_revenue')
    ).filter(Booking.status == 'Confirmed')\
     .group_by(func.date(Booking.booking_date))\
     .order_by(func.date(Booking.booking_date)).all()
     
    timeline_labels = [row.date.strftime('%Y-%m-%d') for row in sales_timeline]
    timeline_data = [float(row.daily_revenue) for row in sales_timeline]

    # 3. Extract Category Popularity Split Distribution (For Pie Chart Analytics)
    category_split = db.session.query(
        Category.name,
        func.sum(Booking.quantity).label('tickets_sold')
    ).join(Event, Event.category_id == Category.id)\
     .join(Booking, Booking.event_id == Event.id)\
     .group_by(Category.name).all()
     
    category_labels = [row.name.split(' / ')[0] for row in category_split]
    category_data = [int(row.tickets_sold) for row in category_split]

    # Fallbacks if no ticket transactions exist yet to prevent blank displays
    if not timeline_labels:
        timeline_labels = [datetime.today().strftime('%Y-%m-%d')]
        timeline_data = [0.00]
    if not category_labels:
        category_labels = ["No Data Logged"]
        category_data = [0]

    # Fetch recent lists to display on table cards
    recent_events = Event.query.order_by(Event.created_at.desc()).limit(5).all()

    return render_template(
        'admin/dashboard.html',
        total_events=total_events,
        total_tickets_sold=total_tickets_sold,
        total_revenue=total_revenue,
        timeline_labels=timeline_labels,
        timeline_data=timeline_data,
        category_labels=category_labels,
        category_data=category_data,
        recent_events=recent_events
    )

@admin_bp.route('/events')
@login_required
@admin_required
def events():
    # Pull down every single event tracking entry
    all_events = Event.query.order_by(Event.event_date.desc()).all()
    return render_template('admin/events.html', events=all_events)

@admin_bp.route('/event/add', methods=['GET', 'POST'])
@login_required
@admin_required
def add_event():
    from models.category import Category
    from models.event import Event
    
    if request.method == 'POST':
        name = request.form.get('name')
        description = request.form.get('description')
        category_id = request.form.get('category_id')
        venue = request.form.get('venue')
        
        # Core Parameters
        event_date = datetime.strptime(request.form.get('event_date'), '%Y-%m-%d').date()
        event_time = datetime.strptime(request.form.get('event_time'), '%H:%M').time()
        max_capacity = int(request.form.get('max_capacity', 0))
        ticket_price = float(request.form.get('ticket_price', 0.00))
        
        # Field Extraction Parsers (Includes the image_url collected from form)
        image_url = request.form.get('image_url') or "https://images.unsplash.com/photo-1501281668745-f7f57925c3b4"
        organizer_name = request.form.get('organizer_name') or "NexEvent Team"
        organizer_email = request.form.get('organizer_email') or "ops@nexevent.com"
        
        sales_start_date = datetime.strptime(request.form.get('sales_start_date'), '%Y-%m-%d').date() if request.form.get('sales_start_date') else None
        sales_end_date = datetime.strptime(request.form.get('sales_end_date'), '%Y-%m-%d').date() if request.form.get('sales_end_date') else None

        new_event = Event(
            name=name,
            description=description,
            category_id=category_id if category_id else None,
            venue=venue,
            event_date=event_date,
            event_time=event_time,
            max_capacity=max_capacity,
            available_seats=max_capacity,
            ticket_price=ticket_price,
            status='Active',
            image_url=image_url,
            organizer_name=organizer_name,
            organizer_email=organizer_email,
            sales_start_date=sales_start_date,
            sales_end_date=sales_end_date
        )
        
        db.session.add(new_event)
        db.session.commit()
        
        flash(f"Event '{name}' successfully provisioned live!", "success")
        return redirect(url_for('admin.dashboard'))

    categories = Category.query.all()
    return render_template('admin/add_event.html', categories=categories)

@admin_bp.route('/categories/add', methods=['POST'])
@login_required
@admin_required
def add_category():
    name = request.form.get('name')
    description = request.form.get('description')

    if name:
        # Check if category already exists to avoid duplicates
        existing_cat = Category.query.filter_by(name=name).first()
        if not existing_cat:
            new_cat = Category(name=name, description=description)
            db.session.add(new_cat)
            db.session.commit()
            flash(f"Category '{name}' successfully created!", "success")
        else:
            flash(f"Category '{name}' already exists.", "warning")
            
    return redirect(url_for('admin.add_event'))