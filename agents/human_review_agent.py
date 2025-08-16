# agents/human_review_agent.py

from typing import Dict, Any, Optional


def review_email(email: dict, response: str, 
                user_feedback: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """
    Simulates human review of the generated email response.
    
    This function processes email responses and can accept user feedback
    for modifications. It returns structured results instead of using CLI interactions.
    
    Args:
        email (dict): The email being processed (can be used for context).
        response (str): The auto-generated response.
        user_feedback (Optional[Dict]): User feedback containing modifications.
            Expected format: {
                "needs_modification": bool,
                "modified_response": Optional[str],
                "feedback_notes": Optional[str]
            }
    
    Returns:
        Dict containing:
            - final_response: The final response after review
            - was_modified: Boolean indicating if response was modified
            - review_status: Status of the review process
            - feedback_notes: Any feedback notes provided
    """
    result = {
        "final_response": response,
        "was_modified": False,
        "review_status": "auto_approved",
        "feedback_notes": None
    }
    
    # If user feedback is provided, process it
    if user_feedback:
        if user_feedback.get("needs_modification"):
            modified_response = user_feedback.get("modified_response")
            if modified_response:
                result["final_response"] = modified_response
                result["was_modified"] = True
                result["review_status"] = "modified_by_user"
                result["feedback_notes"] = user_feedback.get("feedback_notes")
            else:
                result["review_status"] = "modification_requested_but_no_response"
        else:
            result["review_status"] = "approved_by_user"
            result["feedback_notes"] = user_feedback.get("feedback_notes")
    
    return result


def get_review_suggestions(email: dict, response: str) -> Dict[str, Any]:
    """
    Generate suggestions for improving the email response.
    
    Args:
        email (dict): The email being processed.
        response (str): The auto-generated response.
        
    Returns:
        Dict containing:
            - suggestions: List of improvement suggestions
            - confidence_score: Confidence in the suggestions
            - reasoning: Explanation for the suggestions
    """
    # This could be enhanced with AI analysis
    suggestions = []
    
    # Basic suggestions based on response length and content
    if len(response) < 50:
        suggestions.append("Consider adding more detail to the response")
    
    if "thank you" in response.lower() and "regards" not in response.lower():
        suggestions.append("Consider adding a proper closing")
    
    if not any(word in response.lower() for word in ["will", "can", "shall", "would"]):
        suggestions.append("Consider adding action-oriented language")
    
    return {
        "suggestions": suggestions,
        "confidence_score": 0.7 if suggestions else 0.9,
        "reasoning": f"Generated {len(suggestions)} suggestions based on response analysis"
    }
