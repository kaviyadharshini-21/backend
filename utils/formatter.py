import re
from typing import Dict, Any

def clean_text(text: str) -> str:
    """
    Clean and normalize text by removing extra whitespace and special characters.
    
    Args:
        text (str): Text to clean
        
    Returns:
        str: Cleaned text
    """
    if not text:
        return ""
    
    # Convert to string if not already
    text = str(text)
    
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text)
    
    # Remove leading/trailing whitespace
    text = text.strip()
    
    # Remove special characters that might interfere with classification
    text = re.sub(r'[^\w\s\.,!?;:\-\'\"()]', '', text)
    
    return text

def format_email(email: Dict[str, Any]) -> str:
    """
    Format email data into a readable string representation.
    
    Args:
        email (dict): Email data dictionary
        
    Returns:
        str: Formatted email string
    """
    formatted = []
    
    # Add email ID if available
    if email.get('id'):
        formatted.append(f"ID: {email['id']}")
    
    # Add sender
    if email.get('from'):
        formatted.append(f"From: {email['from']}")
    
    # Add recipient if available
    if email.get('to'):
        formatted.append(f"To: {email['to']}")
    
    # Add subject
    if email.get('subject'):
        formatted.append(f"Subject: {email['subject']}")
    
    # Add date if available
    if email.get('date'):
        formatted.append(f"Date: {email['date']}")
    
    # Add body (truncated if too long)
    if email.get('body'):
        body = email['body']
        if len(body) > 500:
            body = body[:500] + "..."
        formatted.append(f"Body: {body}")
    
    return "\n".join(formatted)

def truncate_text(text: str, max_length: int = 1000) -> str:
    """
    Truncate text to a maximum length while trying to preserve word boundaries.
    
    Args:
        text (str): Text to truncate
        max_length (int): Maximum length of the text
        
    Returns:
        str: Truncated text
    """
    if not text or len(text) <= max_length:
        return text
    
    # Try to cut at a word boundary
    truncated = text[:max_length]
    last_space = truncated.rfind(' ')
    
    if last_space > max_length * 0.8:  # If we can cut within 80% of max length at word boundary
        truncated = truncated[:last_space]
    
    return truncated + "..."

def extract_email_address(email_string: str) -> str:
    """
    Extract just the email address from a string that might contain name and email.
    
    Args:
        email_string (str): String containing email (e.g., "John Doe <john@example.com>")
        
    Returns:
        str: Just the email address
    """
    if not email_string:
        return ""
    
    # Look for email in angle brackets
    match = re.search(r'<([^>]+)>', email_string)
    if match:
        return match.group(1).strip()
    
    # Look for email pattern without brackets
    match = re.search(r'[\w\.-]+@[\w\.-]+\.\w+', email_string)
    if match:
        return match.group(0).strip()
    
    return email_string.strip()

def format_email(subject: str, recipient_name: str, response_text: str, your_name: str) -> str:
    """
    Format an email response with proper greeting and signature.
    
    Args:
        subject (str): Email subject
        recipient_name (str): Name of the email recipient
        response_text (str): The main response content
        your_name (str): Your name for the signature
        
    Returns:
        str: Formatted email response
    """
    # Create greeting
    greeting = f"Dear {recipient_name}," if recipient_name else "Hello,"
    
    # Create signature
    signature = f"\n\nBest regards,\n{your_name}" if your_name else "\n\nBest regards"
    
    # Combine all parts
    formatted_response = f"{greeting}\n\n{response_text}{signature}"
    
    return formatted_response
