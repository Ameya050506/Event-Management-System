from flask import Blueprint
# Inside models/__init__.py (add this if not present)
from models.waitlist import Waitlist

# Instantiate separate architectural Blueprints
auth_bp = Blueprint('auth', __name__)
admin_bp = Blueprint('admin', __name__, url_prefix='/admin')
user_bp = Blueprint('user', __name__, url_prefix='/user')
booking_bp = Blueprint('booking', __name__, url_prefix='/booking')