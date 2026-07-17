"""Data formatting utilities."""

from typing import Optional
import re

def format_phone(phone: str) -> str:
    """
    Format a phone number for display.
    
    Args:
        phone: Raw phone number
        
    Returns:
        Formatted phone number
    """
    if not phone:
        return '-'
    
    # Already formatted
    if re.match(r'^[\+\d][\d\s\-\(\)]{6,}$', phone):
        return phone
    
    # Try to format
    digits = re.sub(r'\D', '', phone)
    
    if len(digits) == 10:
        return f"({digits[:3]}) {digits[3:6]}-{digits[6:]}"
    elif len(digits) == 11 and digits[0] == '1':
        return f"+1 ({digits[1:4]}) {digits[4:7]}-{digits[7:]}"
    
    return phone

def format_currency(amount: float, currency: str = 'USD') -> str:
    """
    Format a currency amount for display.
    
    Args:
        amount: Amount to format
        currency: Currency code
        
    Returns:
        Formatted currency string
    """
    if amount is None:
        return '-'
    
    symbols = {
        'USD': '$',
        'EUR': '€',
        'GBP': '£',
        'JPY': '¥',
        'CNY': '¥'
    }
    
    symbol = symbols.get(currency, currency + ' ')
    return f"{symbol}{amount:,.2f}"

def format_percentage(value: float, decimals: int = 1) -> str:
    """
    Format a percentage value.
    
    Args:
        value: Value to format (0-100 or 0-1)
        decimals: Number of decimal places
        
    Returns:
        Formatted percentage string
    """
    if value is None:
        return '-'
    
    # If value is less than 1, assume it's a decimal (0.75 = 75%)
    if value < 1:
        value = value * 100
    
    return f"{value:.{decimals}f}%"

def format_file_size(bytes: int) -> str:
    """
    Format file size for display.
    
    Args:
        bytes: Size in bytes
        
    Returns:
        Human-readable file size
    """
    if bytes is None:
        return '-'
    
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if bytes < 1024:
            return f"{bytes:.1f} {unit}"
        bytes /= 1024
    
    return f"{bytes:.1f} PB"

def format_number(num: int) -> str:
    """
    Format a number with thousands separators.
    
    Args:
        num: Number to format
        
    Returns:
        Formatted number string
    """
    if num is None:
        return '-'
    
    return f"{num:,}"
