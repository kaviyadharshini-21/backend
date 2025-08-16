"""
Pydantic schemas for calendar management API endpoints
"""

from datetime import datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field, validator


class CalendarEventRequest(BaseModel):
    """Request to create or update a calendar event"""
    summary: str = Field(..., max_length=255, description="Event title/summary")
    description: Optional[str] = Field(None, description="Event description")
    start_time: datetime = Field(..., description="Event start time")
    end_time: datetime = Field(..., description="Event end time")
    attendees: List[str] = Field(default=[], description="List of attendee email addresses")
    location: Optional[str] = Field(None, description="Event location")
    timezone: str = Field("UTC", description="Event timezone")
    recurrence: Optional[Dict[str, Any]] = Field(None, description="Recurrence rules")
    reminders: List[int] = Field(default=[15], description="Reminder times in minutes")

    @validator('end_time')
    def end_after_start(cls, v, values):
        if 'start_time' in values and v <= values['start_time']:
            raise ValueError('end_time must be after start_time')
        return v

    class Config:
        json_schema_extra = {
            "example": {
                "summary": "Team Meeting",
                "description": "Weekly team sync meeting",
                "start_time": "2024-01-15T10:00:00Z",
                "end_time": "2024-01-15T11:00:00Z",
                "attendees": ["john@company.com", "jane@company.com"],
                "location": "Conference Room A",
                "timezone": "UTC",
                "reminders": [15, 60]
            }
        }


class CalendarEventResponse(BaseModel):
    """Response for calendar event operations"""
    id: str = Field(..., description="Event ID")
    summary: str = Field(..., description="Event title")
    description: Optional[str] = Field(None, description="Event description")
    start_time: datetime = Field(..., description="Event start time")
    end_time: datetime = Field(..., description="Event end time")
    attendees: List[str] = Field(default=[], description="Event attendees")
    location: Optional[str] = Field(None, description="Event location")
    timezone: str = Field(..., description="Event timezone")
    status: str = Field(..., description="Event status")
    created: datetime = Field(..., description="Creation timestamp")
    updated: datetime = Field(..., description="Last update timestamp")
    link: Optional[str] = Field(None, description="Event link")


class FreeTimeSlotRequest(BaseModel):
    """Request to find free time slots"""
    start_date: datetime = Field(..., description="Search start date")
    end_date: datetime = Field(..., description="Search end date")
    duration_minutes: int = Field(..., gt=0, description="Required duration in minutes")
    calendars: List[str] = Field(default=[], description="Calendar IDs to check")
    working_hours_only: bool = Field(True, description="Only consider working hours")
    timezone: str = Field("UTC", description="Timezone for results")

    @validator('end_date')
    def end_after_start(cls, v, values):
        if 'start_date' in values and v <= values['start_date']:
            raise ValueError('end_date must be after start_date')
        return v

    @validator('duration_minutes')
    def reasonable_duration(cls, v):
        if v > 24 * 60:  # More than 24 hours
            raise ValueError('duration_minutes cannot exceed 24 hours')
        return v


class FreeTimeSlot(BaseModel):
    """Free time slot information"""
    start_time: datetime = Field(..., description="Slot start time")
    end_time: datetime = Field(..., description="Slot end time")
    duration_minutes: int = Field(..., description="Slot duration in minutes")


class FreeTimeSlotsResponse(BaseModel):
    """Response with available free time slots"""
    request_duration: int = Field(..., description="Requested duration in minutes")
    search_period: Dict[str, datetime] = Field(..., description="Search period")
    free_slots: List[FreeTimeSlot] = Field(..., description="Available free time slots")
    total_slots: int = Field(..., description="Total number of free slots found")


class ConflictDetectionRequest(BaseModel):
    """Request to detect calendar conflicts"""
    event: CalendarEventRequest = Field(..., description="Event to check for conflicts")
    calendars: List[str] = Field(default=[], description="Calendar IDs to check against")


class ConflictInfo(BaseModel):
    """Information about a calendar conflict"""
    conflicting_event_id: str = Field(..., description="ID of conflicting event")
    conflicting_event_title: str = Field(..., description="Title of conflicting event")
    conflict_start: datetime = Field(..., description="Conflict start time")
    conflict_end: datetime = Field(..., description="Conflict end time")
    overlap_duration: int = Field(..., description="Overlap duration in minutes")


class ConflictDetectionResponse(BaseModel):
    """Response for conflict detection"""
    has_conflicts: bool = Field(..., description="Whether conflicts were found")
    conflicts: List[ConflictInfo] = Field(default=[], description="List of conflicts")
    suggestions: List[CalendarEventRequest] = Field(default=[], description="Alternative time suggestions")


class CalendarListResponse(BaseModel):
    """Response with list of available calendars"""
    calendars: List[Dict[str, Any]] = Field(..., description="List of calendars")


class AISchedulingRequest(BaseModel):
    """Request for AI-powered scheduling"""
    command: str = Field(..., description="Natural language scheduling command")
    context: Optional[Dict[str, Any]] = Field(None, description="Additional context")

    class Config:
        json_schema_extra = {
            "example": {
                "command": "Schedule a meeting with John tomorrow at 2 PM for 1 hour",
                "context": {
                    "user_timezone": "America/New_York",
                    "default_duration": 60
                }
            }
        }


class AISchedulingResponse(BaseModel):
    """Response from AI scheduling"""
    success: bool = Field(..., description="Whether scheduling was successful")
    message: str = Field(..., description="Human-readable result message")
    created_event: Optional[CalendarEventResponse] = Field(None, description="Created event details")
    suggestions: List[str] = Field(default=[], description="AI suggestions or alternatives")
    confidence: float = Field(..., ge=0.0, le=1.0, description="AI confidence score")
    requires_confirmation: bool = Field(..., description="Whether user confirmation is needed")


class MeetingSummaryRequest(BaseModel):
    """Request to summarize meeting notes"""
    meeting_notes: str = Field(..., description="Meeting notes to summarize")
    event_id: Optional[str] = Field(None, description="Associated event ID")
    attendees: List[str] = Field(default=[], description="Meeting attendees")

    class Config:
        json_schema_extra = {
            "example": {
                "meeting_notes": "Discussed Q4 goals, action items: John to prepare budget, Jane to update timeline",
                "event_id": "event123",
                "attendees": ["john@company.com", "jane@company.com"]
            }
        }


class MeetingSummaryResponse(BaseModel):
    """Response with meeting summary"""
    summary: str = Field(..., description="Meeting summary")
    key_points: List[str] = Field(default=[], description="Key discussion points")
    action_items: List[Dict[str, Any]] = Field(default=[], description="Action items with assignees")
    decisions: List[str] = Field(default=[], description="Decisions made")
    next_steps: List[str] = Field(default=[], description="Next steps")
    follow_up_date: Optional[datetime] = Field(None, description="Suggested follow-up date")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Summary confidence score")



