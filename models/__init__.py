"""
Models package for the Google Calendar API backend.
Contains all data models and schemas.
"""

from .calendar_models import CalendarEvent, CalendarEventResponse, CalendarListResponse
from .ai_models import CommandRequest, CommandResponse, MeetingSummaryRequest, MeetingSummaryResponse
from .conflict_models import ConflictInfo, AlternativeTime

__all__ = [
    'CalendarEvent',
    'CalendarEventResponse', 
    'CalendarListResponse',
    'CommandRequest',
    'CommandResponse',
    'MeetingSummaryRequest',
    'MeetingSummaryResponse',
    'ConflictInfo',
    'AlternativeTime'
]




