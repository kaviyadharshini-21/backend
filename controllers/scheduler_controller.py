"""
Scheduler controller for handling scheduling-related requests.
"""

from datetime import datetime
from typing import Dict, Any, List

from models.calendar_models import CalendarEvent
from models.conflict_models import SchedulingRequest
from services.scheduler_service import SmartScheduler
from utils.logger import get_logger

logger = get_logger(__name__)


class SchedulerController:
    """Controller for scheduling operations"""
    
    def __init__(self, scheduler_service: SmartScheduler):
        self.scheduler_service = scheduler_service
    
    def find_free_time(self, request_data: Dict[str, Any]) -> Dict[str, Any]:
        """Find available time slots"""
        try:
            # Parse request parameters
            duration_minutes = request_data.get('duration_minutes', 60)
            start_date_str = request_data.get('start_date')
            end_date_str = request_data.get('end_date')
            calendars = request_data.get('calendars', ["primary"])
            
            # Parse dates
            if start_date_str:
                start_date = datetime.fromisoformat(start_date_str)
            else:
                start_date = datetime.now()
            
            if end_date_str:
                end_date = datetime.fromisoformat(end_date_str)
            else:
                end_date = start_date.replace(hour=17, minute=0)
            
            # Find free slots
            free_slots = self.scheduler_service.find_free_slots(
                start_date=start_date,
                end_date=end_date,
                duration_minutes=duration_minutes,
                calendars=calendars
            )
            
            # Format response
            formatted_slots = []
            for slot in free_slots:
                formatted_slots.append({
                    'start': slot.start.isoformat(),
                    'end': slot.end.isoformat(),
                    'start_formatted': slot.start_formatted,
                    'end_formatted': slot.end_formatted,
                    'duration_minutes': slot.duration_minutes
                })
            
            return {
                'status': 'success',
                'data': {
                    'free_slots': formatted_slots,
                    'count': len(formatted_slots),
                    'duration_requested': duration_minutes
                },
                'message': f"Found {len(formatted_slots)} available time slots"
            }
            
        except ValueError as e:
            return {
                'status': 'error',
                'message': f"Invalid date format: {e}"
            }
        except Exception as e:
            logger.error(f"Error in find_free_time: {e}")
            return {
                'status': 'error',
                'message': f"Internal server error: {e}"
            }
    
    def detect_conflicts(self, request_data: Dict[str, Any]) -> Dict[str, Any]:
        """Detect scheduling conflicts for an event"""
        try:
            # Parse event data
            event_data = request_data.get('event')
            if not event_data:
                return {
                    'status': 'error',
                    'message': 'Missing required field: event'
                }
            
            # Create CalendarEvent object
            event = CalendarEvent(
                summary=event_data.get('summary', ''),
                description=event_data.get('description', ''),
                start_datetime=datetime.fromisoformat(event_data['start_datetime']),
                end_datetime=datetime.fromisoformat(event_data['end_datetime']),
                location=event_data.get('location', ''),
                attendees=event_data.get('attendees', []),
                calendar_id=event_data.get('calendar_id', 'primary')
            )
            
            calendars = request_data.get('calendars', ["primary"])
            
            # Detect conflicts
            conflict_response = self.scheduler_service.detect_conflicts(event, calendars)
            
            # Format response
            formatted_conflicts = []
            for conflict in conflict_response.conflicts:
                formatted_conflicts.append({
                    'calendar_id': conflict.calendar_id,
                    'conflicting_event': conflict.conflicting_event,
                    'overlap_start': conflict.overlap_start.isoformat(),
                    'overlap_end': conflict.overlap_end.isoformat()
                })
            
            formatted_alternatives = []
            for alt in conflict_response.alternatives:
                formatted_alternatives.append({
                    'start': alt.start.isoformat(),
                    'end': alt.end.isoformat(),
                    'start_formatted': alt.start_formatted,
                    'end_formatted': alt.end_formatted
                })
            
            return {
                'status': 'success',
                'data': {
                    'has_conflicts': conflict_response.has_conflicts,
                    'conflicts': formatted_conflicts,
                    'alternatives': formatted_alternatives,
                    'conflict_count': len(formatted_conflicts)
                },
                'message': conflict_response.message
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
            logger.error(f"Error in detect_conflicts: {e}")
            return {
                'status': 'error',
                'message': f"Internal server error: {e}"
            }
    
    def suggest_alternatives(self, request_data: Dict[str, Any]) -> Dict[str, Any]:
        """Suggest alternative times for an event"""
        try:
            # Parse event data
            event_data = request_data.get('event')
            if not event_data:
                return {
                    'status': 'error',
                    'message': 'Missing required field: event'
                }
            
            # Create CalendarEvent object
            event = CalendarEvent(
                summary=event_data.get('summary', ''),
                description=event_data.get('description', ''),
                start_datetime=datetime.fromisoformat(event_data['start_datetime']),
                end_datetime=datetime.fromisoformat(event_data['end_datetime']),
                location=event_data.get('location', ''),
                attendees=event_data.get('attendees', []),
                calendar_id=event_data.get('calendar_id', 'primary')
            )
            
            num_suggestions = request_data.get('num_suggestions', 3)
            
            # Get alternatives
            alternatives = self.scheduler_service.suggest_alternatives(event, num_suggestions)
            
            # Format response
            formatted_alternatives = []
            for alt in alternatives:
                formatted_alternatives.append({
                    'start': alt.start.isoformat(),
                    'end': alt.end.isoformat(),
                    'start_formatted': alt.start_formatted,
                    'end_formatted': alt.end_formatted,
                    'event': {
                        'summary': alt.calendar_event.summary if alt.calendar_event else '',
                        'location': alt.calendar_event.location if alt.calendar_event else '',
                        'attendees': alt.calendar_event.attendees if alt.calendar_event else []
                    }
                })
            
            return {
                'status': 'success',
                'data': {
                    'alternatives': formatted_alternatives,
                    'count': len(formatted_alternatives)
                },
                'message': f"Found {len(formatted_alternatives)} alternative time slots"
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
            logger.error(f"Error in suggest_alternatives: {e}")
            return {
                'status': 'error',
                'message': f"Internal server error: {e}"
            }




