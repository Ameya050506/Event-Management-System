from models import db

class Category(db.Model):
    __tablename__ = 'categories'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    description = db.Column(db.Text, nullable=True)
    
    # Explicitly map back-population parameters with the Event model
    events = db.relationship('Event', back_populates='category', lazy=True)

    def __repr__(self):
        return f"<Category {self.name}>"