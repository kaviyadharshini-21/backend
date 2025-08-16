"""
UI helper functions for displaying calendar information.
"""

from typing import Dict, Any


def show_help():
    """Display help information"""
    print("\n📚 AI Calendar Assistant Commands:")
    print("-" * 40)
    print("🔹 CREATE EVENTS:")
    print("   • 'Schedule meeting tomorrow at 2 PM'")
    print("   • 'Create lunch appointment Friday 12:30'")
    print("   • 'Set up daily standup at 9 AM starting Monday'")
    print("   • 'Book 2-hour workshop next Tuesday at 10 AM'")
    
    print("\n🔹 FIND FREE TIME:")
    print("   • 'Find free time for 1 hour meeting'")
    print("   • 'When am I available for 30 minutes today?'")
    print("   • 'Show me 2-hour slots next week'")
    
    print("\n🔹 LIST EVENTS:")
    print("   • 'List my events today'")
    print("   • 'What's on my calendar tomorrow?'")
    print("   • 'Show meetings this week'")
    
    print("\n🔹 MEETING ANALYSIS:")
    print("   • 'summarize: [paste your meeting notes here]'")
    
    print("\n🔹 SPECIAL COMMANDS:")
    print("   • 'test' - Run demonstration")
    print("   • 'help' - Show this help")
    print("   • 'quit' - Exit program")


def display_command_result(result: Dict[str, Any]) -> Dict[str, Any]:
    """
    Display command execution results.
    
    Args:
        result: Dictionary containing command execution results
        
    Returns:
        Dict containing any user selections or actions taken
    """
    response = {"action_taken": None, "selected_alternative": None}
    
    if result.get('success'):
        print(f"✅ {result.get('message', 'Command executed successfully')}")
        
        # Display event details if available
        if 'event' in result:
            event = result['event']
            print(f"\n📅 Event Details:")
            print(f"   Title: {event['summary']}")
            print(f"   Time: {event['start_formatted']} - {event['end_formatted']}")
            if event.get('attendees'):
                print(f"   Attendees: {', '.join(event['attendees'])}")
            if event.get('location'):
                print(f"   Location: {event['location']}")
            if event['description']:
                print(f"   📝 {event['description']}")
        
        # Display events list if available
        if 'events' in result:
            events = result['events']
            if events:
                print(f"\n📅 Events ({len(events)} found):")
                for event in events[:5]:  # Show first 5 events
                    print(f"   • {event['summary']} - {event['start_formatted']}")
                    if event['description']:
                        print(f"     📝 {event['description']}")
            else:
                print(f"   📅 No events found for {date}")
    
    else:
        print(f"❌ {result.get('message', 'Command failed')}")
        
        # Display conflicts and alternatives
        if 'conflicts' in result:
            print(f"\n⚠️  Scheduling Conflicts Detected:")
            for conflict in result['conflicts'][:3]:  # Show top 3 conflicts
                conf_event = conflict['conflicting_event']
                print(f"   • Conflicts with: {conf_event['summary']}")
                print(f"     Time: {conflict['overlap_start'].strftime('%H:%M')} - {conflict['overlap_end'].strftime('%H:%M')}")
        
        if 'alternatives' in result:
            alternatives = result['alternatives']
            if alternatives:
                print(f"\n💡 Alternative Time Suggestions:")
                for i, alt in enumerate(alternatives, 1):
                    print(f"   {i}. {alt['start_formatted']} - {alt['end_formatted']}")
                
                # Return alternatives for API consumption instead of asking for input
                response["alternatives"] = alternatives
                response["action_taken"] = "alternatives_provided"
    
    return response


def display_meeting_summary(result: Dict[str, Any]):
    """Display meeting summary results"""
    
    if result.get('success'):
        summary = result['summary_data']
        
        print("✅ Meeting Analysis Complete")
        print("=" * 40)
        
        print(f"\n📋 SUMMARY:")
        print(f"   {summary.get('summary', 'No summary available')}")
        
        action_items = summary.get('action_items', [])
        if action_items:
            print(f"\n✅ ACTION ITEMS:")
            for i, item in enumerate(action_items, 1):
                assignee = f" ({item.get('assignee', 'Unassigned')})" if item.get('assignee') else ""
                due_date = f" - Due: {item.get('due_date')}" if item.get('due_date') else ""
                priority = item.get('priority', 'medium').upper()
                print(f"   {i}. [{priority}] {item.get('task', 'No description')}{assignee}{due_date}")
        
        decisions = summary.get('key_decisions', [])
        if decisions:
            print(f"\n🎯 KEY DECISIONS:")
            for i, decision in enumerate(decisions, 1):
                print(f"   {i}. {decision}")
        
        follow_ups = summary.get('follow_ups', [])
        if follow_ups:
            print(f"\n📌 FOLLOW-UP ITEMS:")
            for i, follow_up in enumerate(follow_ups, 1):
                print(f"   {i}. {follow_up}")
        
        if summary.get('next_meeting'):
            print(f"\n📅 NEXT MEETING: {summary['next_meeting']}")
    
    else:
        print(f"❌ {result.get('message', 'Failed to analyze meeting notes')}")


def display_calendars(calendars):
    """Display available calendars"""
    print("\n📅 Available Calendars:")
    for cal in calendars:
        status = "📍 PRIMARY" if cal['primary'] else ""
        print(f"   • {cal['name']} {status}")


def display_welcome_message():
    """Display welcome message and instructions"""
    print("🤖 AI-Powered Google Calendar Manager")
    print("=" * 50)
    
    print("\n🤖 AI Calendar Assistant Ready!")
    print("💡 Try natural language commands like:")
    print("   • 'Schedule meeting tomorrow at 2 PM with john@example.com'")
    print("   • 'Find free time for 1 hour meeting next week'")
    print("   • 'List my events for today'")
    print("   • 'Create daily standup at 9 AM starting Monday'")
    print("   • 'summarize meeting notes: [paste your notes here]'")
    print("\nType 'quit' to exit, 'help' for commands, 'test' for demo")
    print("-" * 50)



