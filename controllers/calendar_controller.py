"""
Calendar API controller for handling calendar-related HTTP requests.
"""

from datetime import datetime
from typing import Dict, Any, List, Optional

from models.calendar_models import CalendarEvent, CalendarEventResponse, CalendarListResponse
from services.calendar_service import GoogleCalendarService
from utils.logger import get_logger

logger = get_logger(__name__)


class CalendarController:
    """Controller for calendar operations"""
    
    def __init__(self, calendar_service: GoogleCalendarService):
        self.calendar_service = calendar_service
    
    def get_calendars(self) -> Dict[str, Any]:
        """Get list of all calendars"""
        try:
            result = self.calendar_service.get_calendars()
            
            if result.success:
                return {
                    'status': 'success',
                    'data': {
                        'calendars': [
                            {
                                'id': cal.id,
                                'name': cal.name,
                                'description': cal.description,
                                'primary': cal.primary,
                                'access_role': cal.access_role,
                                'color': cal.color
                            } for cal in result.calendars
                        ]
                    },
                    'message': result.message
                }
            else:
                return {
                    'status': 'error',
                    'message': result.message
                }
                
        except Exception as e:
            logger.error(f"Error in get_calendars: {e}")
            return {
                'status': 'error',
                'message': f"Internal server error: {e}"
            }
    
    def create_event(self, event_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new calendar event"""
        try:
            # Parse datetime fields
            start_datetime = datetime.fromisoformat(event_data['start_datetime'])
            end_datetime = datetime.fromisoformat(event_data['end_datetime'])
            
            # Create CalendarEvent object
            event = CalendarEvent(
                summary=event_data.get('summary', ''),
                description=event_data.get('description', ''),
                start_datetime=start_datetime,
                end_datetime=end_datetime,
                location=event_data.get('location', ''),
                attendees=event_data.get('attendees', []),
                calendar_id=event_data.get('calendar_id', 'primary'),
                timezone=event_data.get('timezone', 'UTC')
            )
            
            # Add reminders if provided
            if 'reminders' in event_data:
                event.reminders = event_data['reminders']
            
            # Add recurrence if provided
            if 'recurrence' in event_data:
                event.recurrence = event_data['recurrence']
            
            # Create the event
            result = self.calendar_service.create_event(event)
            
            if result.success:
                return {
                    'status': 'success',
                    'data': {
                        'event_id': result.event_id,
                        'event_details': result.event_details
                    },
                    'message': result.message
                }
            else:
                return {
                    'status': 'error',
                    'message': result.message
                }
                
        except KeyError as e:
            return {
                'status': 'error',
                'message': f"Missing required field: {e}"
            }
        except ValueError as e:
            return {
                'status': 'error',
                'message': f"Invalid date format: {e}"
            }
        except Exception as e:
            logger.error(f"Error in create_event: {e}")
            return {
                'status': 'error',
                'message': f"Internal server error: {e}"
            }
    
    def get_events(self, 
                   start_date: Optional[str] = None,
                   end_date: Optional[str] = None,
                   calendar_id: str = "primary",
                   max_results: int = 100) -> Dict[str, Any]:
        """Get events from calendar"""
        try:
            # Parse date parameters
            start_dt = None
            end_dt = None
            
            if start_date:
                start_dt = datetime.fromisoformat(start_date)
            if end_date:
                end_dt = datetime.fromisoformat(end_date)
            
            # Get events
            events = self.calendar_service.get_events(
                start_date=start_dt,
                end_date=end_dt,
                calendar_id=calendar_id,
                max_results=max_results
            )
            
            # Format response
            formatted_events = []
            for event in events:
                formatted_events.append({
                    'id': event.id,
                    'summary': event.summary,
                    'description': event.description,
                    'start_datetime': event.start_datetime.isoformat() if event.start_datetime else None,
                    'end_datetime': event.end_datetime.isoformat() if event.end_datetime else None,
                    'location': event.location,
                    'attendees': event.attendees,
                    'timezone': event.timezone
                })
            
            return {
                'status': 'success',
                'data': {
                    'events': formatted_events,
                    'count': len(formatted_events)
                },
                'message': f"Retrieved {len(formatted_events)} events"
            }
            
        except ValueError as e:
            return {
                'status': 'error',
                'message': f"Invalid date format: {e}"
            }
        except Exception as e:
            logger.error(f"Error in get_events: {e}")
            return {
                'status': 'error',
                'message': f"Internal server error: {e}"
            }
    
    def update_event(self, event_id: str, event_data: Dict[str, Any]) -> Dict[str, Any]:
        """Update an existing event"""
        try:
            # Create CalendarEvent object for update
            event = CalendarEvent()
            
            if 'summary' in event_data:
                event.summary = event_data['summary']
            if 'description' in event_data:
                event.description = event_data['description']
            if 'location' in event_data:
                event.location = event_data['location']
            if 'start_datetime' in event_data:
                event.start_datetime = datetime.fromisoformat(event_data['start_datetime'])
            if 'end_datetime' in event_data:
                event.end_datetime = datetime.fromisoformat(event_data['end_datetime'])
            if 'attendees' in event_data:
                event.attendees = event_data['attendees']
            if 'calendar_id' in event_data:
                event.calendar_id = event_data['calendar_id']
            if 'timezone' in event_data:
                event.timezone = event_data['timezone']
            
            # Update the event
            result = self.calendar_service.update_event(event_id, event)
            
            if result.success:
                return {
                    'status': 'success',
                    'data': {
                        'event_id': result.event_id
                    },
                    'message': result.message
                }
            else:
                return {
                    'status': 'error',
                    'message': result.message
                }
                
        except ValueError as e:
            return {
                'status': 'error',
                'message': f"Invalid date format: {e}"
            }
        except Exception as e:
            logger.error(f"Error in update_event: {e}")
            return {
                'status': 'error',
                'message': f"Internal server error: {e}"
            }
    
    def delete_event(self, event_id: str, calendar_id: str = "primary") -> Dict[str, Any]:
        """Delete an event"""
        try:
            result = self.calendar_service.delete_event(event_id, calendar_id)
            
            if result.success:
                return {
                    'status': 'success',
                    'data': {
                        'event_id': result.event_id
                    },
                    'message': result.message
                }
            else:
                return {
                    'status': 'error',
                    'message': result.message
                }
                
        except Exception as e:
            logger.error(f"Error in delete_event: {e}")
            return {
                'status': 'error',
                'message': f"Internal server error: {e}"
            }




