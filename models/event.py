from models import db
from datetime import datetime

class Event(db.Model):
    __tablename__ = 'events'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=True)
    venue = db.Column(db.String(200), nullable=False)
    event_date = db.Column(db.Date, nullable=False)
    event_time = db.Column(db.Time, nullable=False)
    max_capacity = db.Column(db.Integer, nullable=False)
    available_seats = db.Column(db.Integer, nullable=False)
    ticket_price = db.Column(db.Numeric(10, 2), nullable=False)
    status = db.Column(db.String(50), default='Active') # Active, Full, Cancelled
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Extended Enterprise Metadata Fields
    image_url = db.Column(db.String(500), nullable=True, default="https://images.unsplash.com/photo-1501281668745-f7f57925c3b4")
    organizer_name = db.Column(db.String(100), nullable=True, default="NexEvent Operations Division")
    organizer_email = db.Column(db.String(120), nullable=True, default="support@nexevent.com")
    sales_start_date = db.Column(db.Date, nullable=True)
    sales_end_date = db.Column(db.Date, nullable=True)

    # Balanced Explicit Relationships using back_populates
    category = db.relationship('Category', back_populates='events')
    bookings = db.relationship('Booking', back_populates='event', lazy=True)