"""
Time zone handling service for international meetings.
"""

from datetime import datetime
from typing import List, Dict, Tuple

import pytz
from utils.logger import get_logger

logger = get_logger(__name__)


class TimeZoneService:
    """Handle multiple time zones for international meetings"""
    
    @staticmethod
    def convert_to_timezone(dt: datetime, target_timezone: str) -> datetime:
        """Convert datetime to target timezone"""
        try:
            if dt.tzinfo is None:
                dt = pytz.UTC.localize(dt)
            
            target_tz = pytz.timezone(target_timezone)
            return dt.astimezone(target_tz)
        except Exception as e:
            logger.error(f"Error converting timezone: {e}")
            return dt
    
    @staticmethod
    def find_optimal_meeting_time(
        participant_timezones: List[str], 
        working_hours: Tuple[int, int] = (9, 17)
    ) -> List[Dict]:
        """Find optimal meeting times across multiple time zones"""
        optimal_times = []
        
        try:
            # Check each hour of the day
            for hour in range(24):
                suitable_for_all = True
                time_info = []
                
                for tz_name in participant_timezones:
                    try:
                        tz = pytz.timezone(tz_name)
                        local_time = datetime.now(tz).replace(hour=hour, minute=0, second=0, microsecond=0)
                        
                        # Check if within working hours
                        is_suitable = working_hours[0] <= local_time.hour < working_hours[1]
                        if not is_suitable:
                            suitable_for_all = False
                        
                        time_info.append({
                            'timezone': tz_name,
                            'local_time': local_time.strftime('%H:%M'),
                            'suitable': is_suitable
                        })
                    except Exception as e:
                        logger.error(f"Error processing timezone {tz_name}: {e}")
                        suitable_for_all = False
                
                if suitable_for_all:
                    optimal_times.append({
                        'utc_hour': hour,
                        'timezone_info': time_info,
                        'suitability_score': sum(1 for info in time_info if info['suitable'])
                    })
            
            # Sort by suitability score
            optimal_times.sort(key=lambda x: x['suitability_score'], reverse=True)
            
            return optimal_times[:5]  # Return top 5 optimal times
            
        except Exception as e:
            logger.error(f"Error finding optimal meeting times: {e}")
            return []
    
    @staticmethod
    def get_timezone_offset(timezone_name: str) -> str:
        """Get timezone offset string"""
        try:
            tz = pytz.timezone(timezone_name)
            now = datetime.now(tz)
            offset = now.strftime('%z')
            return f"UTC{offset[:3]}:{offset[3:]}"
        except Exception as e:
            logger.error(f"Error getting timezone offset for {timezone_name}: {e}")
            return "UTC+00:00"




