"""
Calendar synchronization service.
"""

from datetime import datetime
from typing import List, Dict, Any

from models.calendar_models import CalendarEvent
from services.calendar_service import GoogleCalendarManager
from utils.logger import get_logger

logger = get_logger(__name__)


class CalendarSyncService:
    """Multi-calendar synchronization utility"""
    
    def __init__(self, calendar_service: GoogleCalendarManager):
        self.calendar_service = calendar_service
    
    def sync_calendars(self, source_calendar_id: str, target_calendar_ids: List[str]) -> Dict[str, Any]:
        """Sync events from source calendar to target calendars"""
        try:
            # Get events from source calendar
            source_events = self.calendar_service.get_events(calendar_id=source_calendar_id)
            
            sync_results = {
                'success': True,
                'source_calendar': source_calendar_id,
                'target_calendars': target_calendar_ids,
                'synced_events': 0,
                'errors': []
            }
            
            for event in source_events:
                # Create event object with synced prefix
                synced_event = CalendarEvent(
                    summary=f"[SYNCED] {event.summary}",
                    description=event.description,
                    start_datetime=event.start_datetime,
                    end_datetime=event.end_datetime,
                    location=event.location,
                    attendees=event.attendees
                )
                
                # Sync to each target calendar
                for target_id in target_calendar_ids:
                    synced_event.calendar_id = target_id
                    result = self.calendar_service.create_event(synced_event)
                    
                    if result.success:
                        sync_results['synced_events'] += 1
                        logger.info(f"Synced event '{event.summary}' to {target_id}")
                    else:
                        error_msg = f"Failed to sync event '{event.summary}' to {target_id}: {result.message}"
                        sync_results['errors'].append(error_msg)
                        logger.error(error_msg)
            
            return sync_results
            
        except Exception as e:
            logger.error(f"Sync failed: {e}")
            return {
                'success': False,
                'message': f"Sync failed: {e}",
                'errors': [str(e)]
            }
