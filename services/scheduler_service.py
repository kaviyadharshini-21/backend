"""
Smart scheduler service for conflict detection and free time finding.
"""

from datetime import datetime, timedelta
from typing import List, Tuple, Dict

import pytz
from models.calendar_models import CalendarEvent
from services.calendar_service import GoogleCalendarManager
from utils.logger import get_logger

logger = get_logger(__name__)


class SmartScheduler:
    """Intelligent scheduling with conflict resolution"""
    
    def __init__(self, calendar_manager: GoogleCalendarManager):
        self.calendar_manager = calendar_manager
        self.working_hours = (9, 17)  # 9 AM to 5 PM
        self.break_duration = 15  # minutes between meetings
        
    def find_free_slots(self, 
                       start_date: datetime,
                       end_date: datetime,
                       duration_minutes: int,
                       calendars: List[str] = None) -> List[Tuple[datetime, datetime]]:
        """Find available time slots across multiple calendars"""
        
        if not calendars:
            calendars = ["primary"]
        
        # Get all events from specified calendars
        all_events = []
        for calendar_id in calendars:
            events = self.calendar_manager.get_events(start_date, end_date, calendar_id)
            all_events.extend(events)
        
        # Sort events by start time
        all_events.sort(key=lambda x: x['start'])
        
        free_slots = []
        current_time = start_date
        
        for event in all_events:
            event_start = datetime.fromisoformat(event['start'].replace('Z', '+00:00'))
            event_end = datetime.fromisoformat(event['end'].replace('Z', '+00:00'))
            
            # Convert to local timezone if needed
            if event_start.tzinfo is None:
                event_start = self.calendar_manager.default_timezone.localize(event_start)
            if event_end.tzinfo is None:
                event_end = self.calendar_manager.default_timezone.localize(event_end)
            
            # Check if there's a free slot before this event
            if current_time < event_start:
                slot_duration = (event_start - current_time).total_seconds() / 60
                if slot_duration >= duration_minutes + self.break_duration:
                    # Check if within working hours
                    if self._is_working_hours(current_time, duration_minutes):
                        slot_end = current_time + timedelta(minutes=duration_minutes)
                        free_slots.append((current_time, slot_end))
            
            current_time = max(current_time, event_end + timedelta(minutes=self.break_duration))
        
        # Check for slots after the last event
        if current_time < end_date:
            slot_duration = (end_date - current_time).total_seconds() / 60
            if slot_duration >= duration_minutes and self._is_working_hours(current_time, duration_minutes):
                slot_end = current_time + timedelta(minutes=duration_minutes)
                free_slots.append((current_time, slot_end))
        
        return free_slots[:10]  # Return top 10 slots
    
    def _is_working_hours(self, start_time: datetime, duration_minutes: int) -> bool:
        """Check if time slot is within working hours"""
        start_hour = start_time.hour
        end_time = start_time + timedelta(minutes=duration_minutes)
        end_hour = end_time.hour
        
        return (start_hour >= self.working_hours[0] and 
                end_hour <= self.working_hours[1] and
                start_time.weekday() < 5)  # Monday-Friday
    
    def detect_conflicts(self, event: CalendarEvent, calendars: List[str] = None) -> List[Dict]:
        """Detect scheduling conflicts"""
        if not calendars:
            calendars = ["primary"]
        
        conflicts = []
        
        # Check each calendar for conflicts
        for calendar_id in calendars:
            events = self.calendar_manager.get_events(
                event.start_datetime - timedelta(hours=1),
                event.end_datetime + timedelta(hours=1),
                calendar_id
            )
            
            for existing_event in events:
                existing_start = datetime.fromisoformat(existing_event['start'].replace('Z', '+00:00'))
                existing_end = datetime.fromisoformat(existing_event['end'].replace('Z', '+00:00'))
                
                # Check for overlap
                if (event.start_datetime < existing_end and event.end_datetime > existing_start):
                    conflicts.append({
                        'calendar_id': calendar_id,
                        'conflicting_event': existing_event,
                        'overlap_start': max(event.start_datetime, existing_start),
                        'overlap_end': min(event.end_datetime, existing_end)
                    })
        
        return conflicts
    
    def suggest_alternatives(self, event: CalendarEvent, num_suggestions: int = 3) -> List[CalendarEvent]:
        """Suggest alternative times for conflicting events"""
        duration_minutes = int((event.end_datetime - event.start_datetime).total_seconds() / 60)
        
        # Look for alternatives in the next 7 days
        search_start = event.start_datetime.replace(hour=self.working_hours[0], minute=0)
        search_end = search_start + timedelta(days=7)
        
        free_slots = self.find_free_slots(search_start, search_end, duration_minutes)
        
        alternatives = []
        for i, (start, end) in enumerate(free_slots[:num_suggestions]):
            alt_event = CalendarEvent(
                summary=event.summary,
                description=event.description,
                start_datetime=start,
                end_datetime=end,
                location=event.location,
                attendees=event.attendees.copy(),
                calendar_id=event.calendar_id,
                timezone=event.timezone
            )
            alternatives.append(alt_event)
        
        return alternatives