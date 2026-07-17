"""Input validation utilities."""

import re
from typing import Optional

def validate_email(email: str) -> bool:
    """
    Validate an email address.
    
    Args:
        email: Email address to validate
        
    Returns:
        True if valid, False otherwise
    """
    if not email:
        return False
    
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))

def validate_url(url: str) -> bool:
    """
    Validate a URL.
    
    Args:
        url: URL to validate
        
    Returns:
        True if valid, False otherwise
    """
    if not url:
        return False
    
    pattern = r'^https?://[^\s/$.?#].[^\s]*$'
    return bool(re.match(pattern, url, re.IGNORECASE))

def validate_phone(phone: str) -> bool:
    """
    Validate a phone number.
    
    Args:
        phone: Phone number to validate
        
    Returns:
        True if valid, False otherwise
    """
    if not phone:
        return False
    
    # Remove common separators
    cleaned = re.sub(r'[\s\-\(\)\.]', '', phone)
    
    # Check if it contains mostly digits
    digit_count = sum(c.isdigit() for c in cleaned)
    return digit_count >= 7

def validate_positive_integer(value: any) -> Optional[int]:
    """
    Validate and convert to positive integer.
    
    Args:
        value: Value to validate
        
    Returns:
        Positive integer or None if invalid
    """
    try:
        num = int(value)
        if num > 0:
            return num
    except (ValueError, TypeError):
        pass
    return None
