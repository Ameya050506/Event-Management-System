import os

class Config:
    # Secret key for signing session cookies
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'super-secret-dev-key-change-in-production'
    
    # Updated MySQL Database URI Configuration with your password
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'mysql+pymysql://root:dfcc2103@localhost/event_management_db'
    
    # Disable tracking overhead for performance
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Upload configurations for event banners
    UPLOAD_FOLDER = os.path.join(os.path.abspath(os.path.dirname(__file__)), 'static/uploads')
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}