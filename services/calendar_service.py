"""
Google Calendar service for managing calendar operations.
"""

import os
import pickle
from datetime import datetime, timedelta
from typing import List, Dict, Optional

import pytz
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from config import (
    GOOGLE_CALENDAR_CREDENTIALS_FILE,
    GOOGLE_CALENDAR_TOKEN_FILE,
    DEFAULT_TIMEZONE
)
from models.calendar_models import CalendarEvent
from utils.logger import get_logger

logger = get_logger(__name__)

# Google Calendar API scopes
SCOPES = [
    'https://www.googleapis.com/auth/calendar',
    'https://www.googleapis.com/auth/calendar.events'
]


class GoogleCalendarManager:
    """Main Google Calendar management class"""
    
    def __init__(self, credentials_file: str = None, token_file: str = None):
        self.credentials_file = credentials_file or GOOGLE_CALENDAR_CREDENTIALS_FILE
        self.token_file = token_file or GOOGLE_CALENDAR_TOKEN_FILE
        self.service = None
        self.credentials = None
        self.default_timezone = pytz.timezone(DEFAULT_TIMEZONE)
        
    def authenticate(self) -> bool:
        """Authenticate with Google Calendar API"""
        try:
            creds = None
            
            # Load existing token
            if os.path.exists(self.token_file):
                with open(self.token_file, 'rb') as token:
                    creds = pickle.load(token)
            
            # If no valid credentials, get new ones
            if not creds or not creds.valid:
                if creds and creds.expired and creds.refresh_token:
                    try:
                        creds.refresh(Request())
                        print("🔄 Refreshed existing credentials")
                    except Exception as e:
                        print(f"❌ Failed to refresh credentials: {e}")
                        creds = None
                
                if not creds:
                    if not os.path.exists(self.credentials_file):
                        print(f"❌ Credentials file not found: {self.credentials_file}")
                        print("📝 Please download credentials.json from Google Cloud Console")
                        return False
                    
                    flow = InstalledAppFlow.from_client_secrets_file(
                        self.credentials_file, SCOPES)
                    creds = flow.run_local_server(port=0)
                    print("✅ New credentials obtained")
                
                # Save credentials for next run
                with open(self.token_file, 'wb') as token:
                    pickle.dump(creds, token)
            
            self.credentials = creds
            self.service = build('calendar', 'v3', credentials=creds)
            print("✅ Google Calendar API authenticated successfully")
            return True
            
        except Exception as e:
            print(f"❌ Authentication failed: {e}")
            return False
    
    def get_calendars(self) -> List[Dict]:
        """Get list of all calendars"""
        try:
            calendar_list = self.service.calendarList().list().execute()
            calendars = []
            
            for calendar in calendar_list.get('items', []):
                calendars.append({
                    'id': calendar['id'],
                    'name': calendar['summary'],
                    'description': calendar.get('description', ''),
                    'primary': calendar.get('primary', False),
                    'access_role': calendar.get('accessRole', ''),
                    'color': calendar.get('backgroundColor', '#ffffff')
                })
            
            return calendars
            
        except HttpError as error:
            print(f"❌ Error getting calendars: {error}")
            return []
    
    def create_event(self, event: CalendarEvent) -> Optional[str]:
        """Create a new calendar event"""
        try:
            # Prepare event data
            event_body = {
                'summary': event.summary,
                'description': event.description,
                'location': event.location,
                'start': {
                    'dateTime': event.start_datetime.isoformat(),
                    'timeZone': event.timezone,
                },
                'end': {
                    'dateTime': event.end_datetime.isoformat(),
                    'timeZone': event.timezone,
                },
            }
            
            # Add attendees
            if event.attendees:
                event_body['attendees'] = [{'email': email} for email in event.attendees]
            
            # Add recurrence
            if event.recurrence:
                event_body['recurrence'] = event.recurrence
            
            # Add reminders
            if event.reminders:
                event_body['reminders'] = {
                    'useDefault': False,
                    'overrides': event.reminders
                }
            
            # Create the event
            created_event = self.service.events().insert(
                calendarId=event.calendar_id, 
                body=event_body
            ).execute()
            
            print(f"✅ Event created: {created_event['id']}")
            return created_event['id']
            
        except HttpError as error:
            print(f"❌ Error creating event: {error}")
            return None
    
    def update_event(self, event_id: str, event: CalendarEvent) -> bool:
        """Update an existing event"""
        try:
            # Get existing event
            existing_event = self.service.events().get(
                calendarId=event.calendar_id,
                eventId=event_id
            ).execute()
            
            # Update fields
            existing_event.update({
                'summary': event.summary or existing_event.get('summary'),
                'description': event.description or existing_event.get('description'),
                'location': event.location or existing_event.get('location'),
            })
            
            if event.start_datetime:
                existing_event['start'] = {
                    'dateTime': event.start_datetime.isoformat(),
                    'timeZone': event.timezone,
                }
            
            if event.end_datetime:
                existing_event['end'] = {
                    'dateTime': event.end_datetime.isoformat(),
                    'timeZone': event.timezone,
                }
            
            # Update the event
            updated_event = self.service.events().update(
                calendarId=event.calendar_id,
                eventId=event_id,
                body=existing_event
            ).execute()
            
            print(f"✅ Event updated: {event_id}")
            return True
            
        except HttpError as error:
            print(f"❌ Error updating event: {error}")
            return False
    
    def delete_event(self, event_id: str, calendar_id: str = "primary") -> bool:
        """Delete an event"""
        try:
            self.service.events().delete(
                calendarId=calendar_id,
                eventId=event_id
            ).execute()
            
            print(f"✅ Event deleted: {event_id}")
            return True
            
        except HttpError as error:
            print(f"❌ Error deleting event: {error}")
            return False
    
    def get_events(self, 
                   start_date: datetime = None, 
                   end_date: datetime = None,
                   calendar_id: str = "primary",
                   max_results: int = 100) -> List[Dict]:
        """Get events from calendar"""
        try:
            if not start_date:
                start_date = datetime.now(self.default_timezone)
            if not end_date:
                end_date = start_date + timedelta(days=30)
            
            # Ensure dates are timezone-aware and format properly for Google Calendar API
            if start_date.tzinfo is None:
                start_date = self.default_timezone.localize(start_date)
            if end_date.tzinfo is None:
                end_date = self.default_timezone.localize(end_date)
            
            # Format dates in RFC3339 format for Google Calendar API
            time_min = start_date.strftime('%Y-%m-%dT%H:%M:%S%z')
            time_max = end_date.strftime('%Y-%m-%dT%H:%M:%S%z')
            
            events_result = self.service.events().list(
                calendarId=calendar_id,
                timeMin=time_min,
                timeMax=time_max,
                maxResults=max_results,
                singleEvents=True,
                orderBy='startTime'
            ).execute()
            
            events = events_result.get('items', [])
            
            parsed_events = []
            for event in events:
                start = event['start'].get('dateTime', event['start'].get('date'))
                end = event['end'].get('dateTime', event['end'].get('date'))
                
                parsed_events.append({
                    'id': event['id'],
                    'summary': event.get('summary', 'No Title'),
                    'description': event.get('description', ''),
                    'start': start,
                    'end': end,
                    'location': event.get('location', ''),
                    'attendees': [att.get('email') for att in event.get('attendees', [])],
                    'status': event.get('status', ''),
                    'html_link': event.get('htmlLink', '')
                })
            
            return parsed_events
            
        except HttpError as error:
            print(f"❌ Error getting events: {error}")
            return []