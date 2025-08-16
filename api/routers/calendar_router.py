"""
Calendar management API router
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from typing import List, Optional
from datetime import datetime, timedelta

from api.schemas.calendar_schemas import (
    CalendarEventRequest, CalendarEventResponse, FreeTimeSlotRequest,
    FreeTimeSlotsResponse, ConflictDetectionRequest, ConflictDetectionResponse,
    CalendarListResponse, AISchedulingRequest, AISchedulingResponse,
    MeetingSummaryRequest, MeetingSummaryResponse
)
from api.deps.services import (
    get_calendar_manager, get_scheduler, get_ai_assistant
)
from services.calendar_service import GoogleCalendarManager
from services.scheduler_service import SmartScheduler
from services.ai_service import AICalendarAssistant
from models.calendar_models import CalendarEvent
from utils.logger import get_logger

logger = get_logger(__name__)

router = APIRouter()


@router.get("/calendars", response_model=CalendarListResponse)
async def list_calendars(
    calendar_manager: GoogleCalendarManager = Depends(get_calendar_manager)
):
    """
    Get list of available Google Calendars
    
    - **Calendar Discovery**: List all accessible calendars
    - **Access Control**: Show calendar permissions and roles
    - **Primary Calendar**: Identify user's primary calendar
    """
    try:
        # Ensure authentication
        if not calendar_manager.authenticate():
            raise HTTPException(status_code=401, detail="Google Calendar authentication failed")
        
        calendars = calendar_manager.get_calendars()
        
        return CalendarListResponse(calendars=calendars)
        
    except Exception as e:
        logger.error(f"Error listing calendars: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to list calendars: {str(e)}")


@router.post("/events", response_model=CalendarEventResponse)
async def create_event(
    request: CalendarEventRequest,
    calendar_manager: GoogleCalendarManager = Depends(get_calendar_manager),
    scheduler: SmartScheduler = Depends(get_scheduler)
):
    """
    Create a new calendar event
    
    - **Event Creation**: Create events with full details
    - **Conflict Detection**: Check for scheduling conflicts
    - **Recurrence Support**: Handle recurring events
    - **Attendee Management**: Add and manage attendees
    """
    try:
        # Ensure authentication
        if not calendar_manager.authenticate():
            raise HTTPException(status_code=401, detail="Google Calendar authentication failed")
        
        # Create calendar event object
        event = CalendarEvent(
            summary=request.summary,
            description=request.description,
            start_datetime=request.start_time,
            end_datetime=request.end_time,
            location=request.location,
            attendees=request.attendees,
            timezone=request.timezone,
            calendar_id="primary"  # Default to primary calendar
        )
        
        # Add recurrence if specified
        if request.recurrence:
            event.recurrence = [f"RRULE:{request.recurrence}"]
        
        # Add reminders
        if request.reminders:
            event.reminders = [{'method': 'email', 'minutes': minutes} 
                             for minutes in request.reminders]
        
        # Check for conflicts
        conflicts = scheduler.detect_conflicts(event)
        
        if conflicts:
            # Suggest alternatives
            alternatives = scheduler.suggest_alternatives(event)
            
            return ConflictDetectionResponse(
                has_conflicts=True,
                conflicts=[
                    {
                        "conflicting_event_id": conflict["conflicting_event"]["id"],
                        "conflicting_event_title": conflict["conflicting_event"]["summary"],
                        "conflict_start": conflict["overlap_start"],
                        "conflict_end": conflict["overlap_end"],
                        "overlap_duration": int((conflict["overlap_end"] - conflict["overlap_start"]).total_seconds() / 60)
                    }
                    for conflict in conflicts
                ],
                suggestions=alternatives
            )
        
        # Create the event
        event_id = calendar_manager.create_event(event)
        
        if not event_id:
            raise HTTPException(status_code=500, detail="Failed to create event")
        
        # Get the created event details
        events = calendar_manager.get_events(
            start_date=event.start_datetime,
            end_date=event.end_datetime,
            max_results=1
        )
        
        if not events:
            raise HTTPException(status_code=500, detail="Event created but not found")
        
        created_event = events[0]
        
        return CalendarEventResponse(
            id=created_event["id"],
            summary=created_event["summary"],
            description=created_event.get("description", ""),
            start_time=datetime.fromisoformat(created_event["start"].replace('Z', '+00:00')),
            end_time=datetime.fromisoformat(created_event["end"].replace('Z', '+00:00')),
            attendees=created_event.get("attendees", []),
            location=created_event.get("location", ""),
            timezone=request.timezone,
            status=created_event.get("status", "confirmed"),
                            created=datetime.now().replace(tzinfo=None),
                updated=datetime.now().replace(tzinfo=None),
                link=created_event.get("html_link", "")
        )
        
    except Exception as e:
        logger.error(f"Error creating event: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to create event: {str(e)}")


@router.get("/events", response_model=List[CalendarEventResponse])
async def list_events(
    start_date: Optional[datetime] = Query(None, description="Start date for event search"),
    end_date: Optional[datetime] = Query(None, description="End date for event search"),
    calendar_id: str = Query("primary", description="Calendar ID to search"),
    max_results: int = Query(100, ge=1, le=1000, description="Maximum number of events to return"),
    calendar_manager: GoogleCalendarManager = Depends(get_calendar_manager)
):
    """
    List calendar events
    
    - **Date Range**: Filter events by date range
    - **Calendar Selection**: Choose specific calendar
    - **Event Details**: Get full event information
    - **Pagination**: Control number of results
    """
    try:
        # Ensure authentication
        if not calendar_manager.authenticate():
            raise HTTPException(status_code=401, detail="Google Calendar authentication failed")
        
        # Set default date range if not provided
        if not start_date:
            start_date = datetime.now().replace(tzinfo=None)  # Remove timezone for processing
        if not end_date:
            end_date = start_date + timedelta(days=30)
        
        events = calendar_manager.get_events(
            start_date=start_date,
            end_date=end_date,
            calendar_id=calendar_id,
            max_results=max_results
        )
        
        # Convert to response format
        response_events = []
        for event in events:
            start_dt = datetime.fromisoformat(event["start"].replace('Z', '+00:00'))
            end_dt = datetime.fromisoformat(event["end"].replace('Z', '+00:00'))
            
            response_events.append(CalendarEventResponse(
                id=event["id"],
                summary=event["summary"],
                description=event.get("description", ""),
                start_time=start_dt,
                end_time=end_dt,
                attendees=event.get("attendees", []),
                location=event.get("location", ""),
                timezone="UTC",  # Default timezone
                status=event.get("status", "confirmed"),
                created=datetime.now().replace(tzinfo=None),  # Placeholder
                updated=datetime.now().replace(tzinfo=None),  # Placeholder
                link=event.get("html_link", "")
            ))
        
        return response_events
        
    except Exception as e:
        logger.error(f"Error listing events: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to list events: {str(e)}")


@router.get("/events/{event_id}", response_model=CalendarEventResponse)
async def get_event(
    event_id: str,
    calendar_id: str = Query("primary", description="Calendar ID"),
    calendar_manager: GoogleCalendarManager = Depends(get_calendar_manager)
):
    """
    Get specific calendar event details
    
    - **Event Details**: Get complete event information
    - **Attendee Status**: Check attendee responses
    - **Event Link**: Get Google Calendar link
    """
    try:
        # Ensure authentication
        if not calendar_manager.authenticate():
            raise HTTPException(status_code=401, detail="Google Calendar authentication failed")
        
        # Get events around the specified time to find the event
        # This is a simplified approach - in production you'd want a direct event lookup
        events = calendar_manager.get_events(
            start_date=datetime.now().replace(tzinfo=None) - timedelta(days=365),
            end_date=datetime.now().replace(tzinfo=None) + timedelta(days=365),
            calendar_id=calendar_id,
            max_results=1000
        )
        
        # Find the specific event
        target_event = None
        for event in events:
            if event["id"] == event_id:
                target_event = event
                break
        
        if not target_event:
            raise HTTPException(status_code=404, detail="Event not found")
        
        # Convert to response format
        start_dt = datetime.fromisoformat(target_event["start"].replace('Z', '+00:00'))
        end_dt = datetime.fromisoformat(target_event["end"].replace('Z', '+00:00'))
        
        return CalendarEventResponse(
            id=target_event["id"],
            summary=target_event["summary"],
            description=target_event.get("description", ""),
            start_time=start_dt,
            end_time=end_dt,
            attendees=target_event.get("attendees", []),
            location=target_event.get("location", ""),
            timezone="UTC",
            status=target_event.get("status", "confirmed"),
            created=datetime.now().replace(tzinfo=None),
            updated=datetime.now().replace(tzinfo=None),
            link=target_event.get("html_link", "")
        )
        
    except Exception as e:
        logger.error(f"Error getting event {event_id}: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get event: {str(e)}")


@router.put("/events/{event_id}", response_model=CalendarEventResponse)
async def update_event(
    event_id: str,
    request: CalendarEventRequest,
    calendar_manager: GoogleCalendarManager = Depends(get_calendar_manager)
):
    """
    Update an existing calendar event
    
    - **Event Updates**: Modify event details
    - **Attendee Updates**: Add/remove attendees
    - **Time Changes**: Update event timing
    - **Recurrence Changes**: Modify recurrence rules
    """
    try:
        # Ensure authentication
        if not calendar_manager.authenticate():
            raise HTTPException(status_code=401, detail="Google Calendar authentication failed")
        
        # Create calendar event object for update
        event = CalendarEvent(
            summary=request.summary,
            description=request.description,
            start_datetime=request.start_time,
            end_datetime=request.end_time,
            location=request.location,
            attendees=request.attendees,
            timezone=request.timezone,
            calendar_id="primary"
        )
        
        # Update the event
        success = calendar_manager.update_event(event_id, event)
        
        if not success:
            raise HTTPException(status_code=500, detail="Failed to update event")
        
        # Get the updated event
        events = calendar_manager.get_events(
            start_date=event.start_datetime,
            end_date=event.end_datetime,
            max_results=1
        )
        
        if not events:
            raise HTTPException(status_code=500, detail="Event updated but not found")
        
        updated_event = events[0]
        
        # Convert to response format
        start_dt = datetime.fromisoformat(updated_event["start"].replace('Z', '+00:00'))
        end_dt = datetime.fromisoformat(updated_event["end"].replace('Z', '+00:00'))
        
        return CalendarEventResponse(
            id=updated_event["id"],
            summary=updated_event["summary"],
            description=updated_event.get("description", ""),
            start_time=start_dt,
            end_time=end_dt,
            attendees=updated_event.get("attendees", []),
            location=updated_event.get("location", ""),
            timezone=request.timezone,
            status=updated_event.get("status", "confirmed"),
            created=datetime.now().replace(tzinfo=None),
            updated=datetime.now().replace(tzinfo=None),
            link=updated_event.get("html_link", "")
        )
        
    except Exception as e:
        logger.error(f"Error updating event {event_id}: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to update event: {str(e)}")


@router.delete("/events/{event_id}")
async def delete_event(
    event_id: str,
    calendar_id: str = Query("primary", description="Calendar ID"),
    calendar_manager: GoogleCalendarManager = Depends(get_calendar_manager)
):
    """
    Delete a calendar event
    
    - **Event Deletion**: Remove event from calendar
    - **Attendee Notification**: Notify attendees of cancellation
    - **Recurrence Handling**: Handle recurring event deletion
    """
    try:
        # Ensure authentication
        if not calendar_manager.authenticate():
            raise HTTPException(status_code=401, detail="Google Calendar authentication failed")
        
        success = calendar_manager.delete_event(event_id, calendar_id)
        
        if not success:
            raise HTTPException(status_code=500, detail="Failed to delete event")
        
        return {
            "message": "Event deleted successfully",
            "event_id": event_id,
            "status": "deleted"
        }
        
    except Exception as e:
        logger.error(f"Error deleting event {event_id}: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to delete event: {str(e)}")


@router.post("/free-time", response_model=FreeTimeSlotsResponse)
async def find_free_time(
    request: FreeTimeSlotRequest,
    scheduler: SmartScheduler = Depends(get_scheduler)
):
    """
    Find available free time slots
    
    - **Smart Scheduling**: Find optimal time slots
    - **Working Hours**: Respect working hours and breaks
    - **Multi-Calendar**: Check across multiple calendars
    - **Duration Matching**: Find slots matching required duration
    """
    try:
        free_slots = scheduler.find_free_slots(
            start_date=request.start_date,
            end_date=request.end_date,
            duration_minutes=request.duration_minutes,
            calendars=request.calendars
        )
        
        # Convert to response format
        formatted_slots = []
        for start, end in free_slots:
            formatted_slots.append({
                "start_time": start,
                "end_time": end,
                "duration_minutes": request.duration_minutes
            })
        
        return FreeTimeSlotsResponse(
            request_duration=request.duration_minutes,
            search_period={
                "start": request.start_date,
                "end": request.end_date
            },
            free_slots=formatted_slots,
            total_slots=len(formatted_slots)
        )
        
    except Exception as e:
        logger.error(f"Error finding free time: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to find free time: {str(e)}")


@router.post("/conflicts", response_model=ConflictDetectionResponse)
async def detect_conflicts(
    request: ConflictDetectionRequest,
    scheduler: SmartScheduler = Depends(get_scheduler)
):
    """
    Detect scheduling conflicts for an event
    
    - **Conflict Detection**: Identify overlapping events
    - **Conflict Details**: Get specific conflict information
    - **Alternative Suggestions**: Suggest alternative times
    - **Multi-Calendar**: Check across multiple calendars
    """
    try:
        # Create calendar event object
        event = CalendarEvent(
            summary=request.event.summary,
            description=request.event.description,
            start_datetime=request.event.start_time,
            end_datetime=request.event.end_time,
            location=request.event.location,
            attendees=request.event.attendees,
            timezone=request.event.timezone,
            calendar_id="primary"
        )
        
        # Detect conflicts
        conflicts = scheduler.detect_conflicts(event, request.calendars)
        
        # Get alternative suggestions
        alternatives = scheduler.suggest_alternatives(event) if conflicts else []
        
        # Convert conflicts to response format
        conflict_info = []
        for conflict in conflicts:
            conflict_info.append({
                "conflicting_event_id": conflict["conflicting_event"]["id"],
                "conflicting_event_title": conflict["conflicting_event"]["summary"],
                "conflict_start": conflict["overlap_start"],
                "conflict_end": conflict["overlap_end"],
                "overlap_duration": int((conflict["overlap_end"] - conflict["overlap_start"]).total_seconds() / 60)
            })
        
        return ConflictDetectionResponse(
            has_conflicts=len(conflicts) > 0,
            conflicts=conflict_info,
            suggestions=alternatives
        )
        
    except Exception as e:
        logger.error(f"Error detecting conflicts: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to detect conflicts: {str(e)}")


@router.post("/ai-schedule", response_model=AISchedulingResponse)
async def ai_schedule(
    request: AISchedulingRequest,
    ai_assistant: AICalendarAssistant = Depends(get_ai_assistant)
):
    """
    AI-powered scheduling using natural language
    
    - **Natural Language**: Parse scheduling commands in plain English
    - **Smart Parsing**: Extract event details from text
    - **Conflict Resolution**: Handle conflicts automatically
    - **Alternative Suggestions**: Provide alternative times
    """
    try:
        result = ai_assistant.execute_command(request.command)
        
        return AISchedulingResponse(
            success=result.get("success", False),
            message=result.get("message", "Command execution failed"),
            created_event=result.get("event_details"),
            suggestions=result.get("alternatives", []),
            confidence=result.get("confidence", 0.0),
            requires_confirmation=result.get("requires_confirmation", False)
        )
        
    except Exception as e:
        logger.error(f"Error in AI scheduling: {e}")
        raise HTTPException(status_code=500, detail=f"AI scheduling failed: {str(e)}")


@router.post("/summarize-meeting", response_model=MeetingSummaryResponse)
async def summarize_meeting(
    request: MeetingSummaryRequest,
    ai_assistant: AICalendarAssistant = Depends(get_ai_assistant)
):
    """
    Summarize meeting notes using AI
    
    - **Note Analysis**: Extract key points and action items
    - **Action Items**: Identify tasks and assignees
    - **Decisions**: Capture important decisions made
    - **Follow-ups**: Suggest next steps and follow-up items
    """
    try:
        result = ai_assistant.summarize_meeting_notes(request.meeting_notes)
        
        if not result.get("success", False):
            raise HTTPException(status_code=500, detail=result.get("message", "Summarization failed"))
        
        summary_data = result.get("summary_data", {})
        
        return MeetingSummaryResponse(
            summary=summary_data.get("summary", ""),
            key_points=summary_data.get("key_points", []),
            action_items=summary_data.get("action_items", []),
            decisions=summary_data.get("key_decisions", []),
            next_steps=summary_data.get("follow_ups", []),
            follow_up_date=summary_data.get("next_meeting"),
            confidence=0.85  # Placeholder confidence score
        )
        
    except Exception as e:
        logger.error(f"Error summarizing meeting: {e}")
        raise HTTPException(status_code=500, detail=f"Meeting summarization failed: {str(e)}")


@router.get("/today")
async def get_today_events(
    calendar_id: str = Query("primary", description="Calendar ID"),
    calendar_manager: GoogleCalendarManager = Depends(get_calendar_manager)
):
    """
    Get today's calendar events
    
    - **Today's Schedule**: Quick access to today's events
    - **Time Ordering**: Events sorted by time
    - **Quick Overview**: Essential event information
    """
    try:
        # Ensure authentication
        if not calendar_manager.authenticate():
            raise HTTPException(status_code=401, detail="Google Calendar authentication failed")
        
        # Get today's events
        today = datetime.now().replace(tzinfo=None)  # Remove timezone for processing
        start_date = today.replace(hour=0, minute=0, second=0, microsecond=0)
        end_date = start_date + timedelta(days=1)
        
        events = calendar_manager.get_events(
            start_date=start_date,
            end_date=end_date,
            calendar_id=calendar_id
        )
        
        # Convert to simplified format for today's view
        today_events = []
        for event in events:
            start_dt = datetime.fromisoformat(event["start"].replace('Z', '+00:00'))
            end_dt = datetime.fromisoformat(event["end"].replace('Z', '+00:00'))
            
            today_events.append({
                "id": event["id"],
                "title": event["summary"],
                "start_time": start_dt.strftime("%H:%M"),
                "end_time": end_dt.strftime("%H:%M"),
                "location": event.get("location", ""),
                "attendees_count": len(event.get("attendees", [])),
                "description": event.get("description", "")[:100] + "..." if len(event.get("description", "")) > 100 else event.get("description", "")
            })
        
        return {
            "date": today.strftime("%Y-%m-%d"),
            "total_events": len(today_events),
            "events": today_events
        }
        
    except Exception as e:
        logger.error(f"Error getting today's events: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get today's events: {str(e)}")


@router.get("/upcoming")
async def get_upcoming_events(
    days: int = Query(7, ge=1, le=30, description="Number of days to look ahead"),
    calendar_id: str = Query("primary", description="Calendar ID"),
    calendar_manager: GoogleCalendarManager = Depends(get_calendar_manager)
):
    """
    Get upcoming calendar events
    
    - **Future Events**: Events in the next specified days
    - **Planning View**: Help with future planning
    - **Event Counts**: Summary of upcoming events
    """
    try:
        # Ensure authentication
        if not calendar_manager.authenticate():
            raise HTTPException(status_code=401, detail="Google Calendar authentication failed")
        
        # Get upcoming events
        start_date = datetime.now().replace(tzinfo=None)  # Remove timezone for processing
        end_date = start_date + timedelta(days=days)
        
        events = calendar_manager.get_events(
            start_date=start_date,
            end_date=end_date,
            calendar_id=calendar_id
        )
        
        # Group events by day
        events_by_day = {}
        for event in events:
            start_dt = datetime.fromisoformat(event["start"].replace('Z', '+00:00'))
            day_key = start_dt.strftime("%Y-%m-%d")
            
            if day_key not in events_by_day:
                events_by_day[day_key] = []
            
            events_by_day[day_key].append({
                "id": event["id"],
                "title": event["summary"],
                "start_time": start_dt.strftime("%H:%M"),
                "end_time": datetime.fromisoformat(event["end"].replace('Z', '+00:00')).strftime("%H:%M"),
                "location": event.get("location", ""),
                "attendees_count": len(event.get("attendees", []))
            })
        
        return {
            "period_days": days,
            "total_events": len(events),
            "events_by_day": events_by_day
        }
        
    except Exception as e:
        logger.error(f"Error getting upcoming events: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get upcoming events: {str(e)}")
