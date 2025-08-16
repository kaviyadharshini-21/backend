"""
Calendar data models and schemas.
"""

from datetime import datetime
from typing import List, Dict, Optional
from dataclasses import dataclass, field
from config import DEFAULT_TIMEZONE


@dataclass
class CalendarEvent:
    """Data class for calendar events"""
    id: Optional[str] = None
    summary: str = ""
    description: str = ""
    start_datetime: Optional[datetime] = None
    end_datetime: Optional[datetime] = None
    location: str = ""
    attendees: List[str] = field(default_factory=list)
    recurrence: List[str] = field(default_factory=list)
    reminders: List[Dict] = field(default_factory=list)
    calendar_id: str = "primary"
    timezone: str = DEFAULT_TIMEZONE
    
    def __post_init__(self):
        if self.attendees is None:
            self.attendees = []
        if self.reminders is None:
            self.reminders = []

    def to_google_calendar_format(self) -> Dict:
        """Convert to Google Calendar API format"""
        event_body = {
            'summary': self.summary,
            'description': self.description,
            'location': self.location,
            'start': {
                'dateTime': self.start_datetime.isoformat(),
                'timeZone': self.timezone,
            },
            'end': {
                'dateTime': self.end_datetime.isoformat(),
                'timeZone': self.timezone,
            },
        }
        
        # Add attendees
        if self.attendees:
            event_body['attendees'] = [{'email': email} for email in self.attendees]
        
        # Add recurrence
        if self.recurrence:
            event_body['recurrence'] = self.recurrence
        
        # Add reminders
        if self.reminders:
            event_body['reminders'] = {
                'useDefault': False,
                'overrides': self.reminders
            }
        
        return event_body

    @classmethod
    def from_google_calendar_format(cls, event_data: Dict) -> 'CalendarEvent':
        """Create CalendarEvent from Google Calendar API response"""
        start = event_data['start'].get('dateTime', event_data['start'].get('date'))
        end = event_data['end'].get('dateTime', event_data['end'].get('date'))
        
        return cls(
            id=event_data['id'],
            summary=event_data.get('summary', 'No Title'),
            description=event_data.get('description', ''),
            start_datetime=datetime.fromisoformat(start.replace('Z', '+00:00')) if start else None,
            end_datetime=datetime.fromisoformat(end.replace('Z', '+00:00')) if end else None,
            location=event_data.get('location', ''),
            attendees=[att.get('email') for att in event_data.get('attendees', [])],
            timezone=event_data['start'].get('timeZone', DEFAULT_TIMEZONE)
        )


@dataclass
class CalendarInfo:
    """Data class for calendar information"""
    id: str
    name: str
    description: str = ""
    primary: bool = False
    access_role: str = ""
    color: str = "#ffffff"


@dataclass
class CalendarEventResponse:
    """Response model for calendar event operations"""
    success: bool
    message: str
    event_id: Optional[str] = None
    event_details: Optional[Dict] = None


@dataclass
class CalendarListResponse:
    """Response model for calendar list operations"""
    success: bool
    calendars: List[CalendarInfo] = field(default_factory=list)
    message: str = ""


@dataclass
class EventListResponse:
    """Response model for event list operations"""
    success: bool
    events: List[Dict] = field(default_factory=list)
    date: str = ""
    message: str = ""
