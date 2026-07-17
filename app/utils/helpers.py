"""General helper utilities."""

import re
import slugify as slugify_lib
from typing import Optional, Any, List, Dict
from datetime import datetime

def generate_slug(text: str) -> str:
    """
    Generate a URL-friendly slug from text.
    
    Args:
        text: Text to slugify
        
    Returns:
        URL-friendly slug
    """
    if not text:
        return ''
    
    return slugify_lib.slugify(text)

def truncate_text(text: str, length: int = 100, suffix: str = '...') -> str:
    """
    Truncate text to a maximum length.
    
    Args:
        text: Text to truncate
        length: Maximum length
        suffix: Suffix to add when truncated
        
    Returns:
        Truncated text
    """
    if not text:
        return ''
    
    if len(text) <= length:
        return text
    
    return text[:length - len(suffix)].rstrip() + suffix

def clean_text(text: str) -> str:
    """
    Clean text by removing extra whitespace and special characters.
    
    Args:
        text: Text to clean
        
    Returns:
        Cleaned text
    """
    if not text:
        return ''
    
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text)
    
    # Remove control characters
    text = ''.join(char for char in text if ord(char) >= 32 or char in '\n\r\t')
    
    return text.strip()

def extract_domain(url: str) -> Optional[str]:
    """
    Extract domain from URL.
    
    Args:
        url: URL to extract from
        
    Returns:
        Domain name or None
    """
    if not url:
        return None
    
    match = re.search(r'https?://(?:www\.)?([^/]+)', url)
    if match:
        return match.group(1)
    
    return None

def chunk_list(lst: List[Any], chunk_size: int) -> List[List[Any]]:
    """
    Split a list into chunks.
    
    Args:
        lst: List to chunk
        chunk_size: Size of each chunk
        
    Returns:
        List of chunks
    """
    return [lst[i:i + chunk_size] for i in range(0, len(lst), chunk_size)]

def merge_dicts(*dicts: Dict) -> Dict:
    """
    Merge multiple dictionaries.
    
    Args:
        *dicts: Dictionaries to merge
        
    Returns:
        Merged dictionary
    """
    result = {}
    for d in dicts:
        if d:
            result.update(d)
    return result

def safe_get(dictionary: Dict, *keys, default=None) -> Any:
    """
    Safely get a value from nested dictionaries.
    
    Args:
        dictionary: Dictionary to get from
        *keys: Nested keys
        default: Default value if not found
        
    Returns:
        Value or default
    """
    result = dictionary
    for key in keys:
        if isinstance(result, dict):
            result = result.get(key)
        else:
            return default
        if result is None:
            return default
    return result

def parse_date(date_string: str, formats: List[str] = None) -> Optional[datetime]:
    """
    Parse a date string into a datetime object.
    
    Args:
        date_string: Date string to parse
        formats: List of format strings to try
        
    Returns:
        datetime object or None
    """
    if not date_string:
        return None
    
    if formats is None:
        formats = [
            '%Y-%m-%d',
            '%d/%m/%Y',
            '%m/%d/%Y',
            '%Y/%m/%d',
            '%d-%m-%Y',
            '%m-%d-%Y',
            '%B %d, %Y',
            '%d %B %Y'
        ]
    
    for fmt in formats:
        try:
            return datetime.strptime(date_string, fmt)
        except ValueError:
            continue
    
    return None

def is_valid_json(text: str) -> bool:
    """
    Check if text is valid JSON.
    
    Args:
        text: Text to check
        
    Returns:
        True if valid JSON, False otherwise
    """
    import json
    
    if not text:
        return False
    
    try:
        json.loads(text)
        return True
    except (json.JSONDecodeError, TypeError):
        return False
