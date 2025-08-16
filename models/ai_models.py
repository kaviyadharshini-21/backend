"""
AI and natural language processing models.
"""

from datetime import datetime
from typing import List, Dict, Optional, Any
from dataclasses import dataclass, field


@dataclass
class CommandRequest:
    """Request model for natural language commands"""
    command: str
    user_id: Optional[str] = None
    timezone: Optional[str] = None


@dataclass
class ParsedCommand:
    """Model for parsed natural language command"""
    action: str  # create|update|delete|find|list
    title: Optional[str] = None
    description: Optional[str] = None
    date: Optional[str] = None
    start_time: Optional[str] = None
    end_time: Optional[str] = None
    duration_minutes: Optional[int] = None
    location: Optional[str] = None
    attendees: List[str] = field(default_factory=list)
    recurrence: Optional[str] = None
    reminders: List[int] = field(default_factory=list)
    timezone: Optional[str] = None


@dataclass
class CommandResponse:
    """Response model for command execution"""
    success: bool
    message: str
    data: Optional[Dict[str, Any]] = None
    conflicts: Optional[List[Dict]] = None
    alternatives: Optional[List[Dict]] = None


@dataclass
class MeetingSummaryRequest:
    """Request model for meeting notes summarization"""
    meeting_notes: str
    user_id: Optional[str] = None


@dataclass
class ActionItem:
    """Model for action items from meeting summary"""
    task: str
    assignee: Optional[str] = None
    due_date: Optional[str] = None
    priority: str = "medium"


@dataclass
class MeetingSummary:
    """Model for meeting summary data"""
    summary: str
    action_items: List[ActionItem] = field(default_factory=list)
    key_decisions: List[str] = field(default_factory=list)
    follow_ups: List[str] = field(default_factory=list)
    next_meeting: Optional[str] = None


@dataclass
class MeetingSummaryResponse:
    """Response model for meeting summary"""
    success: bool
    message: str = ""
    summary_data: Optional[MeetingSummary] = None


@dataclass
class FreeTimeRequest:
    """Request model for finding free time"""
    duration_minutes: int = 60
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    calendars: List[str] = field(default_factory=list)


@dataclass
class FreeTimeSlot:
    """Model for free time slots"""
    start: datetime
    end: datetime
    start_formatted: str
    end_formatted: str
    duration_minutes: int


@dataclass
class FreeTimeResponse:
    """Response model for free time search"""
    success: bool
    message: str
    free_slots: List[FreeTimeSlot] = field(default_factory=list)
    duration_requested: int = 60




