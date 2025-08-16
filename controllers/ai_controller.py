"""
AI controller for handling natural language processing requests.
"""

from typing import Dict, Any

from models.ai_models import CommandRequest, MeetingSummaryRequest
from services.ai_service import AICalendarAssistant
from utils.logger import get_logger

logger = get_logger(__name__)


class AIController:
    """Controller for AI-powered features"""
    
    def __init__(self, ai_service: AICalendarAssistant):
        self.ai_service = ai_service
    
    def process_natural_language_command(self, request_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process natural language calendar commands"""
        try:
            # Validate request
            if 'command' not in request_data:
                return {
                    'status': 'error',
                    'message': 'Missing required field: command'
                }
            
            # Create request object
            request = CommandRequest(
                command=request_data['command'],
                user_id=request_data.get('user_id'),
                timezone=request_data.get('timezone')
            )
            
            # Process command
            result = self.ai_service.execute_command(request)
            
            response = {
                'status': 'success' if result.success else 'error',
                'message': result.message
            }
            
            if result.data:
                response['data'] = result.data
            
            if result.conflicts:
                response['conflicts'] = result.conflicts
            
            if result.alternatives:
                response['alternatives'] = result.alternatives
            
            return response
            
        except Exception as e:
            logger.error(f"Error in process_natural_language_command: {e}")
            return {
                'status': 'error',
                'message': f"Internal server error: {e}"
            }
    
    def summarize_meeting_notes(self, request_data: Dict[str, Any]) -> Dict[str, Any]:
        """Summarize meeting notes and extract action items"""
        try:
            # Validate request
            if 'meeting_notes' not in request_data:
                return {
                    'status': 'error',
                    'message': 'Missing required field: meeting_notes'
                }
            
            # Create request object
            request = MeetingSummaryRequest(
                meeting_notes=request_data['meeting_notes'],
                user_id=request_data.get('user_id')
            )
            
            # Process summary
            result = self.ai_service.summarize_meeting_notes(request)
            
            if result.success and result.summary_data:
                return {
                    'status': 'success',
                    'message': result.message,
                    'data': {
                        'summary': result.summary_data.summary,
                        'action_items': [
                            {
                                'task': item.task,
                                'assignee': item.assignee,
                                'due_date': item.due_date,
                                'priority': item.priority
                            } for item in result.summary_data.action_items
                        ],
                        'key_decisions': result.summary_data.key_decisions,
                        'follow_ups': result.summary_data.follow_ups,
                        'next_meeting': result.summary_data.next_meeting
                    }
                }
            else:
                return {
                    'status': 'error',
                    'message': result.message
                }
                
        except Exception as e:
            logger.error(f"Error in summarize_meeting_notes: {e}")
            return {
                'status': 'error',
                'message': f"Internal server error: {e}"
            }
    
    def parse_command(self, request_data: Dict[str, Any]) -> Dict[str, Any]:
        """Parse natural language command without executing it"""
        try:
            # Validate request
            if 'command' not in request_data:
                return {
                    'status': 'error',
                    'message': 'Missing required field: command'
                }
            
            # Parse command
            parsed = self.ai_service.parse_natural_language_command(request_data['command'])
            
            if parsed.action:
                return {
                    'status': 'success',
                    'message': 'Command parsed successfully',
                    'data': {
                        'action': parsed.action,
                        'title': parsed.title,
                        'description': parsed.description,
                        'date': parsed.date,
                        'start_time': parsed.start_time,
                        'end_time': parsed.end_time,
                        'duration_minutes': parsed.duration_minutes,
                        'location': parsed.location,
                        'attendees': parsed.attendees,
                        'recurrence': parsed.recurrence,
                        'reminders': parsed.reminders,
                        'timezone': parsed.timezone
                    }
                }
            else:
                return {
                    'status': 'error',
                    'message': 'Could not parse the command'
                }
                
        except Exception as e:
            logger.error(f"Error in parse_command: {e}")
            return {
                'status': 'error',
                'message': f"Internal server error: {e}"
            }




