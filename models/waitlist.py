from models import db
from datetime import datetime

class Waitlist(db.Model):
    __tablename__ = 'waitlists'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    event_id = db.Column(db.Integer, db.ForeignKey('events.id'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False, default=1)
    joined_at = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(50), default='Waiting') # Waiting, Promoted, Expired

    # Explicit Relationships
    user = db.relationship('User', backref=db.backref('waitlist_entries', lazy=True))
    event = db.relationship('Event', backref=db.backref('waitlist_entries', lazy=True))