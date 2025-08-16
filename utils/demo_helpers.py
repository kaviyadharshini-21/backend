"""
Demo and testing helper functions.
"""

from typing import List, Dict, Any
from services.ai_service import AICalendarAssistant
from services.calendar_service import GoogleCalendarManager
from services.scheduler_service import SmartScheduler
from utils.ui_helpers import display_command_result, display_meeting_summary


def run_demo(ai_assistant: AICalendarAssistant, 
             calendar_manager: GoogleCalendarManager, 
             scheduler: SmartScheduler) -> Dict[str, Any]:
    """
    Run demonstration of AI calendar features.
    
    Args:
        ai_assistant: AI calendar assistant instance
        calendar_manager: Google Calendar manager instance
        scheduler: Smart scheduler instance
        
    Returns:
        Dict containing demo results and statistics
    """
    print("\n🎭 DEMO MODE - AI Calendar Assistant")
    print("=" * 50)
    
    demo_commands = [
        "List my events today",
        "Find free time for 1 hour meeting tomorrow",
        "Schedule team meeting Friday at 2 PM with alice@example.com",
        "Create daily standup at 9 AM starting next Monday"
    ]
    
    demo_results = []
    
    for i, command in enumerate(demo_commands, 1):
        print(f"\n📝 Demo Command {i}: {command}")
        print("-" * 30)
        
        result = ai_assistant.execute_command(command)
        display_result = display_command_result(result)
        
        demo_results.append({
            "command": command,
            "result": result,
            "display_result": display_result
        })
        
        # Auto-continue instead of waiting for input
        if i < len(demo_commands):
            print("\n⏭️  Auto-continuing to next demo...")
    
    # Demo meeting summary
    print(f"\n📝 Demo: Meeting Summary Analysis")
    print("-" * 40)
    
    sample_notes = """
    Team standup meeting - January 15, 2025
    
    Attendees: John (Project Manager), Sarah (Developer), Mike (Designer)
    
    Progress Updates:
    - Sarah completed the user authentication module
    - Mike finished the dashboard mockups
    - John reviewed the project timeline
    
    Issues Discussed:
    - Database performance issues need optimization
    - Need to finalize API endpoints by Friday
    - Client feedback on design expected next week
    
    Action Items:
    - Sarah: Optimize database queries by Thursday
    - Mike: Prepare design presentation for client by Monday  
    - John: Schedule client review meeting for next Tuesday
    
    Decisions Made:
    - Move release date to end of February
    - Use PostgreSQL instead of MySQL
    - Implement caching layer for better performance
    
    Next meeting: Daily standup tomorrow at 9 AM
    """
    
    print("Analyzing sample meeting notes...")
    summary_result = ai_assistant.summarize_meeting_notes(sample_notes)
    display_meeting_summary(summary_result)
    
    print(f"\n🎉 Demo completed! Try your own commands now.")
    
    return {
        "success": True,
        "demo_results": demo_results,
        "summary_result": summary_result,
        "total_commands": len(demo_commands),
        "completed_commands": len(demo_results)
    }



