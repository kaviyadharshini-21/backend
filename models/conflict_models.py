"""
Models for scheduling conflicts and alternatives.
"""

from datetime import datetime
from typing import List, Dict, Optional
from dataclasses import dataclass, field
from .calendar_models import CalendarEvent


@dataclass
class ConflictInfo:
    """Model for scheduling conflict information"""
    calendar_id: str
    conflicting_event: Dict
    overlap_start: datetime
    overlap_end: datetime


@dataclass
class AlternativeTime:
    """Model for alternative time suggestions"""
    start: datetime
    end: datetime
    start_formatted: str
    end_formatted: str
    calendar_event: Optional[CalendarEvent] = None


@dataclass
class ConflictResponse:
    """Response model for conflict detection"""
    has_conflicts: bool
    conflicts: List[ConflictInfo] = field(default_factory=list)
    alternatives: List[AlternativeTime] = field(default_factory=list)
    message: str = ""


@dataclass
class SchedulingRequest:
    """Request model for scheduling with conflict detection"""
    event: CalendarEvent
    check_conflicts: bool = True
    suggest_alternatives: bool = True
    num_alternatives: int = 3


@dataclass
class SchedulingResponse:
    """Response model for scheduling operations"""
    success: bool
    message: str
    event_id: Optional[str] = None
    event_details: Optional[Dict] = None
    conflicts: Optional[ConflictResponse] = None




