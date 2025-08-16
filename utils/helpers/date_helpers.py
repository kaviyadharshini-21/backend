"""
Helper functions for date and time operations.
"""

from datetime import datetime
from typing import Optional, Union
import pytz
from config import DEFAULT_TIMEZONE


def parse_datetime(date_string: str, timezone: Optional[str] = None) -> Optional[datetime]:
    """Parse datetime string with timezone support"""
    try:
        # Parse the datetime
        dt = datetime.fromisoformat(date_string.replace('Z', '+00:00'))
        
        # If timezone is specified, convert to that timezone
        if timezone:
            tz = pytz.timezone(timezone)
            if dt.tzinfo is None:
                dt = pytz.UTC.localize(dt)
            dt = dt.astimezone(tz)
        elif dt.tzinfo is None:
            # If no timezone info and no timezone specified, use default
            tz = pytz.timezone(DEFAULT_TIMEZONE)
            dt = tz.localize(dt)
        
        return dt
        
    except (ValueError, pytz.exceptions.PytzError) as e:
        return None


def format_datetime(dt: datetime, format_string: str = '%Y-%m-%d %H:%M:%S') -> str:
    """Format datetime to string"""
    try:
        return dt.strftime(format_string)
    except Exception:
        return str(dt)


def get_timezone_aware_datetime(
    dt: Union[datetime, str], 
    timezone: Optional[str] = None
) -> Optional[datetime]:
    """Convert datetime to timezone-aware datetime"""
    try:
        # If it's a string, parse it first
        if isinstance(dt, str):
            dt = parse_datetime(dt, timezone)
            if dt is None:
                return None
        
        # If datetime is naive, add timezone
        if dt.tzinfo is None:
            tz = pytz.timezone(timezone or DEFAULT_TIMEZONE)
            dt = tz.localize(dt)
        
        return dt
        
    except Exception:
        return None


def convert_timezone(dt: datetime, target_timezone: str) -> Optional[datetime]:
    """Convert datetime to target timezone"""
    try:
        # If datetime is naive, assume it's in UTC
        if dt.tzinfo is None:
            dt = pytz.UTC.localize(dt)
        
        # Convert to target timezone
        target_tz = pytz.timezone(target_timezone)
        return dt.astimezone(target_tz)
        
    except Exception:
        return None


def is_working_hours(
    dt: datetime, 
    working_hours: tuple = (9, 17),
    working_days: list = [0, 1, 2, 3, 4]  # Monday-Friday
) -> bool:
    """Check if datetime is within working hours"""
    try:
        # Check if it's a working day (0=Monday, 6=Sunday)
        if dt.weekday() not in working_days:
            return False
        
        # Check if it's within working hours
        hour = dt.hour
        return working_hours[0] <= hour < working_hours[1]
        
    except Exception:
        return False


def get_date_range_bounds(
    start_date: Optional[Union[str, datetime]] = None,
    end_date: Optional[Union[str, datetime]] = None,
    default_days: int = 7
) -> tuple[datetime, datetime]:
    """Get normalized date range bounds"""
    now = datetime.now(pytz.timezone(DEFAULT_TIMEZONE))
    
    # Parse start date
    if start_date:
        if isinstance(start_date, str):
            start_dt = parse_datetime(start_date)
        else:
            start_dt = get_timezone_aware_datetime(start_date)
    else:
        start_dt = now.replace(hour=0, minute=0, second=0, microsecond=0)
    
    # Parse end date
    if end_date:
        if isinstance(end_date, str):
            end_dt = parse_datetime(end_date)
        else:
            end_dt = get_timezone_aware_datetime(end_date)
    else:
        end_dt = start_dt.replace(hour=23, minute=59, second=59) if start_date else \
                 start_dt.replace(hour=23, minute=59, second=59) + \
                 datetime.timedelta(days=default_days-1)
    
    return start_dt or now, end_dt or now




