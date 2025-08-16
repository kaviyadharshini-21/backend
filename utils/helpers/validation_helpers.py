"""
Helper functions for data validation.
"""

import re
from datetime import datetime
from typing import Dict, Any, List, Optional


def validate_email(email: str) -> bool:
    """Validate email address format"""
    if not email:
        return False
    
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def validate_datetime_string(date_string: str) -> bool:
    """Validate datetime string format"""
    if not date_string:
        return False
    
    try:
        datetime.fromisoformat(date_string.replace('Z', '+00:00'))
        return True
    except ValueError:
        return False


def validate_required_fields(data: Dict[str, Any], required_fields: List[str]) -> List[str]:
    """Validate that required fields are present and not empty"""
    missing_fields = []
    
    for field in required_fields:
        if field not in data or data[field] is None or data[field] == '':
            missing_fields.append(field)
    
    return missing_fields


def validate_event_data(event_data: Dict[str, Any]) -> List[str]:
    """Validate calendar event data"""
    errors = []
    
    # Required fields
    required_fields = ['summary', 'start_datetime', 'end_datetime']
    missing_fields = validate_required_fields(event_data, required_fields)
    errors.extend([f"Missing required field: {field}" for field in missing_fields])
    
    # Validate datetime fields
    if 'start_datetime' in event_data and not validate_datetime_string(event_data['start_datetime']):
        errors.append("Invalid start_datetime format")
    
    if 'end_datetime' in event_data and not validate_datetime_string(event_data['end_datetime']):
        errors.append("Invalid end_datetime format")
    
    # Validate email addresses in attendees
    if 'attendees' in event_data and isinstance(event_data['attendees'], list):
        for attendee in event_data['attendees']:
            if not validate_email(attendee):
                errors.append(f"Invalid email address: {attendee}")
    
    # Validate summary length
    if 'summary' in event_data and len(event_data['summary']) > 255:
        errors.append("Summary too long (max 255 characters)")
    
    # Validate that end time is after start time
    if ('start_datetime' in event_data and 'end_datetime' in event_data and
        validate_datetime_string(event_data['start_datetime']) and
        validate_datetime_string(event_data['end_datetime'])):
        
        start_dt = datetime.fromisoformat(event_data['start_datetime'].replace('Z', '+00:00'))
        end_dt = datetime.fromisoformat(event_data['end_datetime'].replace('Z', '+00:00'))
        
        if end_dt <= start_dt:
            errors.append("End time must be after start time")
    
    return errors


def validate_calendar_id(calendar_id: str) -> bool:
    """Validate calendar ID format"""
    if not calendar_id:
        return False
    
    # Allow 'primary' or email-like format
    if calendar_id == 'primary':
        return True
    
    return validate_email(calendar_id)


def validate_timezone(timezone: str) -> bool:
    """Validate timezone string"""
    if not timezone:
        return False
    
    try:
        import pytz
        pytz.timezone(timezone)
        return True
    except pytz.exceptions.UnknownTimeZoneError:
        return False


def validate_duration(duration_minutes: int) -> bool:
    """Validate event duration"""
    if not isinstance(duration_minutes, int):
        return False
    
    # Duration should be between 1 minute and 24 hours
    return 1 <= duration_minutes <= 1440


def validate_recurrence_rule(recurrence: str) -> bool:
    """Validate recurrence rule"""
    if not recurrence:
        return True
    
    valid_frequencies = ['daily', 'weekly', 'monthly', 'yearly', 'none']
    return recurrence.lower() in valid_frequencies


def sanitize_string(text: str, max_length: Optional[int] = None) -> str:
    """Sanitize string input"""
    if not text:
        return ""
    
    # Remove leading/trailing whitespace
    text = text.strip()
    
    # Remove control characters
    text = re.sub(r'[\x00-\x1f\x7f-\x9f]', '', text)
    
    # Limit length if specified
    if max_length and len(text) > max_length:
        text = text[:max_length]
    
    return text


def validate_command_request(data: Dict[str, Any]) -> List[str]:
    """Validate natural language command request"""
    errors = []
    
    # Required fields
    required_fields = ['command']
    missing_fields = validate_required_fields(data, required_fields)
    errors.extend([f"Missing required field: {field}" for field in missing_fields])
    
    # Validate command length
    if 'command' in data:
        command = data['command']
        if not isinstance(command, str):
            errors.append("Command must be a string")
        elif len(command.strip()) == 0:
            errors.append("Command cannot be empty")
        elif len(command) > 1000:
            errors.append("Command too long (max 1000 characters)")
    
    # Validate timezone if provided
    if 'timezone' in data and data['timezone']:
        if not validate_timezone(data['timezone']):
            errors.append("Invalid timezone")
    
    return errors




