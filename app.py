from flask import Flask, render_template, redirect, url_for
from config import Config
from models import db
from models.user import User
from flask_login import LoginManager
import pymysql

# Import Blueprints
from routes import auth_bp, admin_bp, user_bp, booking_bp
import routes.auth
import routes.admin
import routes.user
import routes.booking

def create_database_if_not_exists():
    """Connects directly to MySQL server root layer to ensure schema container is built."""
    connection = pymysql.connect(
        host='localhost',
        user='root',
        password='dfcc2103',
        charset='utf8mb4'
    )
    try:
        with connection.cursor() as cursor:
            cursor.execute("CREATE DATABASE IF NOT EXISTS event_management_db;")
        connection.commit()
    finally:
        connection.close()

def create_app():
    # Auto-bootstrap the database schema container
    create_database_if_not_exists()

    app = Flask(__name__)
    app.config.from_object(Config)

    # Initialize extensions within app context
    db.init_app(app)
    
    login_manager = LoginManager()
    login_manager.login_view = 'auth.login'
    login_manager.login_message_category = 'danger'
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # Register application blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(user_bp)
    app.register_blueprint(booking_bp)

    # Base Public Landing Route with Role-Based Redirection Guard
    @app.route('/')
    def index():
        from flask_login import current_user
        from models.event import Event
        from datetime import datetime
        
        # ONLY redirect Administrators to their command center dashboard
        if current_user.is_authenticated and current_user.is_admin:
            return redirect(url_for('admin.dashboard'))
            
        # Standard logged-in users and anonymous guests stay on the public discovery page
        active_events = Event.query.filter(
            Event.event_date >= datetime.today().date(), 
            Event.status == 'Active'
        ).all()
        
        return render_template('index.html', events=active_events)

    # Automatically construct tables and seed initial discovery data inside MySQL
    with app.app_context():
        db.create_all()
        
        # --- DATA SEEDING ENGINE FOR DISCOVERY FILTERS ---
        from models.category import Category
        from models.event import Event
        from datetime import datetime, timedelta

        if Category.query.count() == 0:
            # 1. Provision Core System Filter Categories
            tech_cat = Category(name="Technology / Hackathons", description="Developer sprints, code challenges, and tech reviews.")
            conf_cat = Category(name="Conferences", description="Academic, commercial, and technical speech roundtables.")
            ent_cat = Category(name="Entertainment", description="Live music concerts, digital festivals, and community popups.")
            
            db.session.add_all([tech_cat, conf_cat, ent_cat])
            db.session.commit()

            # 2. Provision 3 Matching Default Events
            today = datetime.today().date()
            
            event1 = Event(
                name="Global AI Hackathon 2026",
                description="Join hundreds of engineer squads to prototype next-generation edge applications using decentralized LLM tools.",
                category_id=tech_cat.id,
                venue="Silicon Innovation Core Lab, Room 404",
                event_date=today + timedelta(days=5),
                event_time=datetime.strptime("09:00", "%H:%M").time(),
                max_capacity=150,
                available_seats=150,
                ticket_price=49.99,
                status="Active"
            )

            event2 = Event(
                name="Annual Tech Leadership Conference",
                description="Keynote panel tracks covering corporate scaling strategies, DevOps operations governance, and full-stack architecture paradigms.",
                category_id=conf_cat.id,
                venue="Metropolitan Grand Exhibition Hall B",
                event_date=today + timedelta(days=12),
                event_time=datetime.strptime("10:30", "%H:%M").time(),
                max_capacity=300,
                available_seats=300,
                ticket_price=120.00,
                status="Active"
            )

            event3 = Event(
                name="Cyberpunk Symphony Live Concert",
                description="An immersive, multi-sensory laser audio experience presenting synthesizers synchronized perfectly alongside local orchestration teams.",
                category_id=ent_cat.id,
                venue="Downtown Arena Stage 3",
                event_date=today + timedelta(days=20),
                event_time=datetime.strptime("20:00", "%H:%M").time(),
                max_capacity=500,
                available_seats=500,
                ticket_price=25.50,
                status="Active"
            )

            db.session.add_all([event1, event2, event3])
            db.session.commit()

    return app

# --- APP EXECUTION FORCING RUNNER ---
app = create_app()
app.run(debug=True)