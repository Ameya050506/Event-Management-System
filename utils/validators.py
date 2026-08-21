import re

def validate_email(email):
    """Simple regex evaluation to sanity-check incoming email patterns."""
    pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'
    return bool(re.match(pattern, email))

def validate_password_strength(password):
    """Enforces a basic password length check (minimum 6 characters)."""
    return len(password) >= 6