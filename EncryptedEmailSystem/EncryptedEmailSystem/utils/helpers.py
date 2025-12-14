import re

def is_valid_email(email):
    """Check if email format is valid"""
    pattern = r"^[\w\.-]+@[\w\.-]+\.\w+$"
    return re.match(pattern, email) is not None

def truncate_text(text, length=50):
    """Truncate long email snippets"""
    if len(text) > length:
        return text[:length] + "..."
    return text
