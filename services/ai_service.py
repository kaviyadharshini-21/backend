"""
AI service for natural language processing and calendar assistance.
"""

import json
from datetime import datetime, timedelta
from typing import Dict, Any

import google.generativeai as genai
from google.generativeai.types import HarmCategory, HarmBlockThreshold

from config import GEMINI_API_KEY, DEFAULT_TIMEZONE
from models.calendar_models import CalendarEvent
from services.calendar_service import GoogleCalendarManager
from services.scheduler_service import SmartScheduler
from utils.logger import get_logger

logger = get_logger(__name__)


class AICalendarAssistant:
    """AI-powered calendar assistant using Gemini 2.0"""
    
    def __init__(self, calendar_manager: GoogleCalendarManager, scheduler: SmartScheduler):
        self.calendar_manager = calendar_manager
        self.scheduler = scheduler
        
        # Initialize Gemini
        genai.configure(api_key=GEMINI_API_KEY)
        self.model = genai.GenerativeModel('gemini-2.0-flash-exp')
        
        # Safety settings
        self.safety_settings = {
            HarmCategory.HARM_CATEGORY_HATE_SPEECH: HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE,
            HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT: HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE,
            HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT: HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE,
            HarmCategory.HARM_CATEGORY_HARASSMENT: HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE,
        }
    
    def parse_natural_language_command(self, command: str) -> Dict[str, Any]:
        """Parse natural language commands using Gemini"""
        
        prompt = f"""
        Parse the following calendar command and extract structured information:
        Command: "{command}"
        
        Extract the following information in JSON format:
        {{
            "action": "create|update|delete|find|list",
            "title": "event title",
            "description": "event description", 
            "date": "YYYY-MM-DD",
            "start_time": "HH:MM",
            "end_time": "HH:MM",
            "duration_minutes": number,
            "location": "location if mentioned",
            "attendees": ["email1", "email2"],
            "recurrence": "daily|weekly|monthly|yearly|none",
            "reminders": [minutes_before],
            "timezone": "timezone if mentioned"
        }}
        
        Today's date is: {datetime.now().strftime('%Y-%m-%d')}
        Current time is: {datetime.now().strftime('%H:%M')}
        
        Examples:
        - "Schedule meeting tomorrow at 2 PM with john@example.com" 
        - "Create daily standup at 9 AM starting Monday"
        - "Find free time for 1 hour meeting next week"
        - "Delete the meeting with client on Friday"
        
        Return only valid JSON without any markdown formatting.
        """
        
        try:
            response = self.model.generate_content(
                prompt,
                safety_settings=self.safety_settings,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.1,
                    top_p=0.1,
                    top_k=16,
                    max_output_tokens=1024,
                )
            )
            
            # Clean the response and parse JSON
            response_text = response.text.strip()
            if response_text.startswith('```json'):
                response_text = response_text[7:-3].strip()
            elif response_text.startswith('```'):
                response_text = response_text[3:-3].strip()
            
            parsed_command = json.loads(response_text)
            return parsed_command
            
        except Exception as e:
            print(f"❌ Error parsing command: {e}")
            return {}
    
    def execute_command(self, command: str) -> Dict[str, Any]:
        """Execute natural language calendar command"""
        
        print(f"🤖 Processing: {command}")
        
        # Parse the command
        parsed = self.parse_natural_language_command(command)
        
        if not parsed:
            return {"success": False, "message": "Could not understand the command"}
        
        action = parsed.get('action', '').lower()
        
        try:
            if action == 'create':
                return self._create_event_from_parsed(parsed)
            elif action == 'find':
                return self._find_free_time_from_parsed(parsed)
            elif action == 'list':
                return self._list_events_from_parsed(parsed)
            elif action == 'update':
                return self._update_event_from_parsed(parsed)
            elif action == 'delete':
                return self._delete_event_from_parsed(parsed)
            else:
                return {"success": False, "message": f"Unknown action: {action}"}
                
        except Exception as e:
            return {"success": False, "message": f"Error executing command: {e}"}
    
    def _create_event_from_parsed(self, parsed: Dict) -> Dict[str, Any]:
        """Create event from parsed natural language"""
        
        # Parse date and time
        event_date = parsed.get('date', datetime.now().strftime('%Y-%m-%d'))
        start_time = parsed.get('start_time', '09:00')
        
        # Calculate end time
        if parsed.get('end_time'):
            end_time = parsed.get('end_time')
        elif parsed.get('duration_minutes'):
            duration = timedelta(minutes=parsed.get('duration_minutes'))
            start_dt = datetime.strptime(f"{event_date} {start_time}", '%Y-%m-%d %H:%M')
            end_dt = start_dt + duration
            end_time = end_dt.strftime('%H:%M')
        else:
            # Default 1 hour duration
            start_dt = datetime.strptime(f"{event_date} {start_time}", '%Y-%m-%d %H:%M')
            end_dt = start_dt + timedelta(hours=1)
            end_time = end_dt.strftime('%H:%M')
        
        # Create datetime objects
        start_datetime = self.calendar_manager.default_timezone.localize(
            datetime.strptime(f"{event_date} {start_time}", '%Y-%m-%d %H:%M')
        )
        end_datetime = self.calendar_manager.default_timezone.localize(
            datetime.strptime(f"{event_date} {end_time}", '%Y-%m-%d %H:%M')
        )
        
        # Create event object
        event = CalendarEvent(
            summary=parsed.get('title', 'Untitled Event'),
            description=parsed.get('description', ''),
            start_datetime=start_datetime,
            end_datetime=end_datetime,
            location=parsed.get('location', ''),
            attendees=parsed.get('attendees', []),
            timezone=parsed.get('timezone', DEFAULT_TIMEZONE)
        )
        
        # Add reminders
        if parsed.get('reminders'):
            event.reminders = [{'method': 'email', 'minutes': minutes} 
                             for minutes in parsed.get('reminders')]
        
        # Add recurrence
        recurrence = parsed.get('recurrence', '').lower()
        if recurrence and recurrence != 'none':
            if recurrence == 'daily':
                event.recurrence = ['RRULE:FREQ=DAILY']
            elif recurrence == 'weekly':
                event.recurrence = ['RRULE:FREQ=WEEKLY']
            elif recurrence == 'monthly':
                event.recurrence = ['RRULE:FREQ=MONTHLY']
            elif recurrence == 'yearly':
                event.recurrence = ['RRULE:FREQ=YEARLY']
        
        # Check for conflicts
        conflicts = self.scheduler.detect_conflicts(event)
        
        if conflicts:
            # Suggest alternatives
            alternatives = self.scheduler.suggest_alternatives(event)
            
            return {
                "success": False,
                "message": "Scheduling conflict detected",
                "conflicts": conflicts,
                "alternatives": [
                    {
                        "start": alt.start_datetime.isoformat(),
                        "end": alt.end_datetime.isoformat(),
                        "start_formatted": alt.start_datetime.strftime('%Y-%m-%d %H:%M'),
                        "end_formatted": alt.end_datetime.strftime('%Y-%m-%d %H:%M')
                    } for alt in alternatives
                ]
            }
        
        # Create the event
        event_id = self.calendar_manager.create_event(event)
        
        if event_id:
            return {
                "success": True,
                "message": f"Event '{event.summary}' created successfully",
                "event_id": event_id,
                "event_details": {
                    "title": event.summary,
                    "start": start_datetime.strftime('%Y-%m-%d %H:%M'),
                    "end": end_datetime.strftime('%Y-%m-%d %H:%M'),
                    "location": event.location,
                    "attendees": event.attendees
                }
            }
        else:
            return {"success": False, "message": "Failed to create event"}
    
    def _find_free_time_from_parsed(self, parsed: Dict) -> Dict[str, Any]:
        """Find free time slots based on parsed command"""
        
        duration_minutes = parsed.get('duration_minutes', 60)
        
        # Default to next 7 days
        start_date = datetime.now(self.calendar_manager.default_timezone)
        end_date = start_date + timedelta(days=7)
        
        # Override if specific date mentioned
        if parsed.get('date'):
            try:
                specific_date = datetime.strptime(parsed['date'], '%Y-%m-%d')
                start_date = self.calendar_manager.default_timezone.localize(
                    specific_date.replace(hour=9, minute=0)
                )
                end_date = start_date.replace(hour=17, minute=0)
            except ValueError:
                pass
        
        free_slots = self.scheduler.find_free_slots(start_date, end_date, duration_minutes)
        
        formatted_slots = []
        for start, end in free_slots:
            formatted_slots.append({
                "start": start.isoformat(),
                "end": end.isoformat(),
                "start_formatted": start.strftime('%A, %B %d at %I:%M %p'),
                "end_formatted": end.strftime('%I:%M %p'),
                "duration_minutes": duration_minutes
            })
        
        return {
            "success": True,
            "message": f"Found {len(formatted_slots)} available slots",
            "free_slots": formatted_slots,
            "duration_requested": duration_minutes
        }
    
    def _list_events_from_parsed(self, parsed: Dict) -> Dict[str, Any]:
        """List events based on parsed command"""
        
        # Default to today
        start_date = datetime.now(self.calendar_manager.default_timezone).replace(hour=0, minute=0)
        end_date = start_date + timedelta(days=1)
        
        # Override if specific date mentioned
        if parsed.get('date'):
            try:
                specific_date = datetime.strptime(parsed['date'], '%Y-%m-%d')
                start_date = self.calendar_manager.default_timezone.localize(specific_date)
                end_date = start_date + timedelta(days=1)
            except ValueError:
                pass
        
        events = self.calendar_manager.get_events(start_date, end_date)
        
        formatted_events = []
        for event in events:
            start_dt = datetime.fromisoformat(event['start'].replace('Z', '+00:00'))
            end_dt = datetime.fromisoformat(event['end'].replace('Z', '+00:00'))
            
            formatted_events.append({
                "id": event['id'],
                "title": event['summary'],
                "start": start_dt.strftime('%I:%M %p'),
                "end": end_dt.strftime('%I:%M %p'),
                "location": event.get('location', ''),
                "attendees_count": len(event.get('attendees', [])),
                "description": event.get('description', '')[:100] + '...' if len(event.get('description', '')) > 100 else event.get('description', '')
            })
        
        return {
            "success": True,
            "message": f"Found {len(formatted_events)} events",
            "events": formatted_events,
            "date": start_date.strftime('%Y-%m-%d')
        }
    
    def _update_event_from_parsed(self, parsed: Dict) -> Dict[str, Any]:
        """Update event based on parsed command"""
        # Implementation for updating events
        return {"success": False, "message": "Update functionality not yet implemented"}
    
    def _delete_event_from_parsed(self, parsed: Dict) -> Dict[str, Any]:
        """Delete event based on parsed command"""
        # Implementation for deleting events
        return {"success": False, "message": "Delete functionality not yet implemented"}
    
    def summarize_meeting_notes(self, meeting_notes: str) -> Dict[str, Any]:
        """Summarize meeting notes and extract action items using Gemini"""
        
        prompt = f"""
        Analyze the following meeting notes and provide:
        1. A concise summary
        2. Key action items with assignees (if mentioned)
        3. Important decisions made
        4. Follow-up items
        
        Meeting Notes:
        {meeting_notes}
        
        Provide the response in JSON format:
        {{
            "summary": "Brief meeting summary",
            "action_items": [
                {{
                    "task": "Description of task",
                    "assignee": "Person assigned (if mentioned)",
                    "due_date": "Due date if mentioned",
                    "priority": "high|medium|low"
                }}
            ],
            "key_decisions": ["Decision 1", "Decision 2"],
            "follow_ups": ["Follow-up item 1", "Follow-up item 2"],
            "next_meeting": "Date/time if mentioned"
        }}
        
        Return only valid JSON without markdown formatting.
        """
        
        try:
            response = self.model.generate_content(
                prompt,
                safety_settings=self.safety_settings,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.3,
                    top_p=0.8,
                    top_k=40,
                    max_output_tokens=2048,
                )
            )
            
            # Clean and parse response
            response_text = response.text.strip()
            if response_text.startswith('```json'):
                response_text = response_text[7:-3].strip()
            elif response_text.startswith('```'):
                response_text = response_text[3:-3].strip()
            
            summary_data = json.loads(response_text)
            return {
                "success": True,
                "summary_data": summary_data
            }
            
        except Exception as e:
            print(f"❌ Error summarizing notes: {e}")
            return {"success": False, "message": f"Failed to summarize: {e}"}