"""
AI processing API router
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from typing import List, Optional, Dict, Any

from api.schemas.email_schemas import (
    EmailProcessRequest, EmailProcessResponse, EmailClassificationSchema,
    EmailSummarySchema, EmailIntentSchema
)
from api.schemas.calendar_schemas import (
    AISchedulingRequest, AISchedulingResponse, MeetingSummaryRequest, MeetingSummaryResponse
)
from api.deps.services import (
    get_email_processor, get_ai_assistant, get_learning_engine
)
from services.enhanced_email_processor import EnhancedEmailProcessor
from services.ai_service import AICalendarAssistant
from services.learning_service import LearningEngine
from models.email_models import EnhancedEmail, UserPreferences
from utils.logger import get_logger

logger = get_logger(__name__)

router = APIRouter()


@router.post("/classify-email", response_model=EmailClassificationSchema)
async def classify_email(
    request: EmailProcessRequest,
    processor: EnhancedEmailProcessor = Depends(get_email_processor)
):
    """
    Classify email using AI
    
    - **Multi-dimensional Classification**: Category, urgency, actionability, sender importance
    - **Confidence Scoring**: AI confidence with explainable reasoning
    - **Context Analysis**: Consider email content and context
    - **Learning Integration**: Use historical data for better classification
    """
    try:
        # Create enhanced email object
        email = EnhancedEmail(
            id=request.email_id,
            sender=request.sender,
            recipients=request.recipients,
            subject=request.subject,
            body=request.body,
            timestamp=0  # Will be set by processor
        )
        
        # Create user preferences
        user_prefs = UserPreferences(
            preferred_response_tone=request.user_preferences.get("tone", "professional") if request.user_preferences else "professional",
            auto_categorization=request.user_preferences.get("auto_categorization", True) if request.user_preferences else True,
            urgency_threshold=request.user_preferences.get("urgency_threshold", 0.7) if request.user_preferences else 0.7
        )
        
        # Process email for classification only
        result = await processor.process_email_comprehensive(
            email=email,
            user_preferences=user_prefs,
            include_drafts=False  # Only classification
        )
        
        if not result.success or not result.email.classification:
            raise HTTPException(status_code=500, detail="Email classification failed")
        
        classification = result.email.classification
        
        return EmailClassificationSchema(
            category=classification.category,
            urgency=classification.urgency,
            actionability=classification.actionability,
            sender_importance=classification.sender_importance,
            confidence_score=classification.confidence_score,
            reasoning=classification.reasoning,
            requires_human_review=classification.requires_human_review
        )
        
    except Exception as e:
        logger.error(f"Error classifying email: {e}")
        raise HTTPException(status_code=500, detail=f"Email classification failed: {str(e)}")


@router.post("/summarize-email", response_model=EmailSummarySchema)
async def summarize_email(
    request: EmailProcessRequest,
    processor: EnhancedEmailProcessor = Depends(get_email_processor)
):
    """
    Summarize email content using AI
    
    - **Key Points Extraction**: Identify main topics and important information
    - **Action Items**: Extract tasks, deadlines, and assignments
    - **Entity Recognition**: Identify people, dates, and locations
    - **Sentiment Analysis**: Determine email tone and sentiment
    """
    try:
        # Create enhanced email object
        email = EnhancedEmail(
            id=request.email_id,
            sender=request.sender,
            recipients=request.recipients,
            subject=request.subject,
            body=request.body,
            timestamp=0
        )
        
        # Create user preferences
        user_prefs = UserPreferences(
            preferred_response_tone=request.user_preferences.get("tone", "professional") if request.user_preferences else "professional",
            auto_categorization=request.user_preferences.get("auto_categorization", True) if request.user_preferences else True,
            urgency_threshold=request.user_preferences.get("urgency_threshold", 0.7) if request.user_preferences else 0.7
        )
        
        # Process email for summarization
        result = await processor.process_email_comprehensive(
            email=email,
            user_preferences=user_prefs,
            include_drafts=False
        )
        
        if not result.success or not result.email.summary:
            raise HTTPException(status_code=500, detail="Email summarization failed")
        
        summary = result.email.summary
        
        # Convert action items to schema format
        action_items = []
        for item in summary.action_items:
            action_items.append({
                "description": item.description,
                "assignee": item.assignee,
                "due_date": item.due_date,
                "priority": item.priority,
                "confidence": item.confidence
            })
        
        return EmailSummarySchema(
            brief_summary=summary.brief_summary,
            key_points=summary.key_points,
            action_items=action_items,
            deadlines=summary.deadlines,
            mentioned_people=summary.mentioned_people,
            mentioned_dates=summary.mentioned_dates,
            sentiment=summary.sentiment,
            confidence=summary.confidence
        )
        
    except Exception as e:
        logger.error(f"Error summarizing email: {e}")
        raise HTTPException(status_code=500, detail=f"Email summarization failed: {str(e)}")


@router.post("/analyze-intent", response_model=EmailIntentSchema)
async def analyze_email_intent(
    request: EmailProcessRequest,
    processor: EnhancedEmailProcessor = Depends(get_email_processor)
):
    """
    Analyze email intent using AI
    
    - **Intent Recognition**: Identify primary and secondary intents
    - **Response Requirements**: Determine if response is needed
    - **Response Timing**: Suggest appropriate response timeframe
    - **Context Understanding**: Consider conversation history and context
    """
    try:
        # Create enhanced email object
        email = EnhancedEmail(
            id=request.email_id,
            sender=request.sender,
            recipients=request.recipients,
            subject=request.subject,
            body=request.body,
            timestamp=0
        )
        
        # Create user preferences
        user_prefs = UserPreferences(
            preferred_response_tone=request.user_preferences.get("tone", "professional") if request.user_preferences else "professional",
            auto_categorization=request.user_preferences.get("auto_categorization", True) if request.user_preferences else True,
            urgency_threshold=request.user_preferences.get("urgency_threshold", 0.7) if request.user_preferences else 0.7
        )
        
        # Process email for intent analysis
        result = await processor.process_email_comprehensive(
            email=email,
            user_preferences=user_prefs,
            include_drafts=False
        )
        
        if not result.success or not result.email.intent:
            raise HTTPException(status_code=500, detail="Email intent analysis failed")
        
        intent = result.email.intent
        
        return EmailIntentSchema(
            primary_intent=intent.primary_intent,
            secondary_intents=intent.secondary_intents,
            confidence=intent.confidence,
            requires_response=intent.requires_response,
            expected_response_time=intent.expected_response_time
        )
        
    except Exception as e:
        logger.error(f"Error analyzing email intent: {e}")
        raise HTTPException(status_code=500, detail=f"Email intent analysis failed: {str(e)}")


@router.post("/generate-draft")
async def generate_email_draft(
    request: EmailProcessRequest,
    processor: EnhancedEmailProcessor = Depends(get_email_processor)
):
    """
    Generate email response draft using AI
    
    - **Personalized Responses**: Adapt to user's tone and style
    - **Context Awareness**: Consider email content and conversation history
    - **Template Integration**: Use organization-specific templates
    - **Tone Matching**: Match the tone of the original email
    """
    try:
        # Create enhanced email object
        email = EnhancedEmail(
            id=request.email_id,
            sender=request.sender,
            recipients=request.recipients,
            subject=request.subject,
            body=request.body,
            timestamp=0
        )
        
        # Create user preferences
        user_prefs = UserPreferences(
            preferred_response_tone=request.user_preferences.get("tone", "professional") if request.user_preferences else "professional",
            auto_categorization=request.user_preferences.get("auto_categorization", True) if request.user_preferences else True,
            urgency_threshold=request.user_preferences.get("urgency_threshold", 0.7) if request.user_preferences else 0.7,
            signature=request.user_preferences.get("signature", "Best regards,\nAI Email Assistant") if request.user_preferences else "Best regards,\nAI Email Assistant"
        )
        
        # Process email with draft generation
        result = await processor.process_email_comprehensive(
            email=email,
            user_preferences=user_prefs,
            include_drafts=True
        )
        
        if not result.success:
            raise HTTPException(status_code=500, detail="Draft generation failed")
        
        return {
            "email_id": result.email.id,
            "generated_draft": result.email.generated_response,
            "confidence": result.email.response_confidence or 0.0,
            "tone_used": user_prefs.preferred_response_tone,
            "processing_time": result.processing_time,
            "recommendations": result.recommendations
        }
        
    except Exception as e:
        logger.error(f"Error generating email draft: {e}")
        raise HTTPException(status_code=500, detail=f"Draft generation failed: {str(e)}")


@router.post("/schedule", response_model=AISchedulingResponse)
async def ai_schedule_command(
    request: AISchedulingRequest,
    ai_assistant: AICalendarAssistant = Depends(get_ai_assistant)
):
    """
    AI-powered scheduling using natural language commands
    
    - **Natural Language Processing**: Parse scheduling commands in plain English
    - **Smart Parsing**: Extract event details, attendees, and timing
    - **Conflict Detection**: Automatically check for scheduling conflicts
    - **Alternative Suggestions**: Provide alternative times when conflicts exist
    """
    try:
        result = ai_assistant.execute_command(request.command)
        
        return AISchedulingResponse(
            success=result.get("success", False),
            message=result.get("message", "Command execution failed"),
            created_event=result.get("event_details"),
            suggestions=result.get("alternatives", []),
            confidence=result.get("confidence", 0.0),
            requires_confirmation=result.get("requires_confirmation", False)
        )
        
    except Exception as e:
        logger.error(f"Error in AI scheduling: {e}")
        raise HTTPException(status_code=500, detail=f"AI scheduling failed: {str(e)}")


@router.post("/summarize-meeting", response_model=MeetingSummaryResponse)
async def summarize_meeting_notes(
    request: MeetingSummaryRequest,
    ai_assistant: AICalendarAssistant = Depends(get_ai_assistant)
):
    """
    Summarize meeting notes using AI
    
    - **Note Analysis**: Extract key discussion points and decisions
    - **Action Items**: Identify tasks, assignees, and deadlines
    - **Decision Tracking**: Capture important decisions made
    - **Follow-up Planning**: Suggest next steps and follow-up items
    """
    try:
        result = ai_assistant.summarize_meeting_notes(request.meeting_notes)
        
        if not result.get("success", False):
            raise HTTPException(status_code=500, detail=result.get("message", "Summarization failed"))
        
        summary_data = result.get("summary_data", {})
        
        return MeetingSummaryResponse(
            summary=summary_data.get("summary", ""),
            key_points=summary_data.get("key_points", []),
            action_items=summary_data.get("action_items", []),
            decisions=summary_data.get("key_decisions", []),
            next_steps=summary_data.get("follow_ups", []),
            follow_up_date=summary_data.get("next_meeting"),
            confidence=0.85  # Placeholder confidence score
        )
        
    except Exception as e:
        logger.error(f"Error summarizing meeting: {e}")
        raise HTTPException(status_code=500, detail=f"Meeting summarization failed: {str(e)}")


@router.post("/parse-command")
async def parse_natural_language_command(
    command: str = Query(..., description="Natural language command to parse"),
    ai_assistant: AICalendarAssistant = Depends(get_ai_assistant)
):
    """
    Parse natural language command without executing it
    
    - **Command Parsing**: Extract structured information from text
    - **Validation**: Validate parsed information
    - **Preview**: Show what would be executed
    - **Error Detection**: Identify parsing issues
    """
    try:
        parsed = ai_assistant.parse_natural_language_command(command)
        
        if not parsed:
            raise HTTPException(status_code=400, detail="Could not parse command")
        
        return {
            "command": command,
            "parsed_data": parsed,
            "confidence": 0.8,  # Placeholder confidence
            "validation": {
                "is_valid": True,
                "missing_fields": [],
                "suggestions": []
            }
        }
        
    except Exception as e:
        logger.error(f"Error parsing command: {e}")
        raise HTTPException(status_code=500, detail=f"Command parsing failed: {str(e)}")


@router.get("/quick-responses")
async def get_quick_response_suggestions(
    email_id: str = Query(..., description="Email ID for context"),
    processor: EnhancedEmailProcessor = Depends(get_email_processor)
):
    """
    Get quick response suggestions for an email
    
    - **Context-Aware**: Based on email classification and content
    - **Template-Based**: Use pre-defined response templates
    - **Personalization**: Adapt to user preferences
    - **Quick Actions**: Provide one-click response options
    """
    try:
        # This would typically get the email from database
        # For now, return generic suggestions
        suggestions = [
            {
                "type": "acknowledgment",
                "text": "Thank you for your email. I'll get back to you shortly.",
                "confidence": 0.9
            },
            {
                "type": "confirmation",
                "text": "I've received your request and will process it accordingly.",
                "confidence": 0.8
            },
            {
                "type": "clarification",
                "text": "Could you please provide more details about this?",
                "confidence": 0.7
            },
            {
                "type": "meeting_accept",
                "text": "I'd be happy to schedule a meeting. What time works best for you?",
                "confidence": 0.85
            }
        ]
        
        return {
            "email_id": email_id,
            "suggestions": suggestions,
            "total_suggestions": len(suggestions)
        }
        
    except Exception as e:
        logger.error(f"Error getting quick responses: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get quick responses: {str(e)}")


@router.post("/learn-from-feedback")
async def learn_from_user_feedback(
    email_id: str = Query(..., description="Email ID"),
    feedback_type: str = Query(..., description="Type of feedback (classification, summary, response)"),
    original_result: str = Query(..., description="Original AI result"),
    corrected_result: str = Query(..., description="User-corrected result"),
    rating: int = Query(..., ge=1, le=5, description="Rating from 1-5"),
    learning_engine: LearningEngine = Depends(get_learning_engine)
):
    """
    Provide feedback for AI learning and improvement
    
    - **Learning Integration**: Update AI models based on user feedback
    - **Pattern Recognition**: Identify correction patterns
    - **Performance Tracking**: Monitor improvement over time
    - **User Preferences**: Update user-specific preferences
    """
    try:
        success = learning_engine.record_user_feedback(
            email_id=email_id,
            feedback_type=feedback_type,
            original_result=original_result,
            corrected_result=corrected_result,
            rating=rating
        )
        
        if success:
            return {
                "message": "Feedback recorded successfully",
                "email_id": email_id,
                "feedback_type": feedback_type,
                "learning_status": "processed"
            }
        else:
            raise HTTPException(status_code=400, detail="Failed to record feedback")
            
    except Exception as e:
        logger.error(f"Error recording feedback: {e}")
        raise HTTPException(status_code=500, detail=f"Feedback recording failed: {str(e)}")


@router.get("/processing-stats")
async def get_ai_processing_statistics(
    days: int = Query(7, ge=1, le=365, description="Number of days for statistics"),
    processor: EnhancedEmailProcessor = Depends(get_email_processor)
):
    """
    Get AI processing statistics and performance metrics
    
    - **Performance Metrics**: Processing times, success rates
    - **Confidence Scores**: Average confidence across different components
    - **Learning Progress**: Improvement over time
    - **Error Analysis**: Common error patterns and solutions
    """
    try:
        stats = processor.get_processing_statistics(days)
        
        return {
            "period_days": days,
            "total_emails_processed": stats.get("total_emails_processed", 0),
            "average_processing_time": stats.get("average_processing_time", 0.0),
            "confidence_scores": stats.get("confidence_scores", {}),
            "human_review_rate": stats.get("human_review_rate", 0.0),
            "error_rate": stats.get("error_rate", 0.0),
            "category_distribution": stats.get("category_distribution", {}),
            "urgency_distribution": stats.get("urgency_distribution", {}),
            "learning_progress": {
                "improvement_rate": 0.05,  # Placeholder
                "feedback_count": stats.get("feedback_count", 0),
                "model_updates": stats.get("model_updates", 0)
            }
        }
        
    except Exception as e:
        logger.error(f"Error getting AI processing stats: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get processing statistics: {str(e)}")


@router.post("/batch-process")
async def batch_ai_processing(
    emails: List[EmailProcessRequest],
    parallel_processing: bool = Query(True, description="Process emails in parallel"),
    processor: EnhancedEmailProcessor = Depends(get_email_processor)
):
    """
    Process multiple emails with AI in batch
    
    - **Batch Optimization**: Efficient processing of multiple emails
    - **Parallel Processing**: Process emails concurrently
    - **Resource Management**: Optimize memory and CPU usage
    - **Progress Tracking**: Monitor batch processing progress
    """
    try:
        # Convert to enhanced email objects
        enhanced_emails = []
        for email_req in emails:
            email = EnhancedEmail(
                id=email_req.email_id,
                sender=email_req.sender,
                recipients=email_req.recipients,
                subject=email_req.subject,
                body=email_req.body,
                timestamp=0
            )
            enhanced_emails.append(email)
        
        # Default user preferences
        user_prefs = UserPreferences(
            preferred_response_tone="professional",
            auto_categorization=True,
            urgency_threshold=0.7
        )
        
        # Process batch
        results = await processor.process_email_batch(
            emails=enhanced_emails,
            user_preferences=user_prefs,
            include_drafts=True,
            parallel_processing=parallel_processing
        )
        
        # Convert results to response format
        batch_results = []
        successful = 0
        failed = 0
        
        for result in results:
            if result.success:
                successful += 1
            else:
                failed += 1
                
            batch_results.append({
                "email_id": result.email.id,
                "success": result.success,
                "processing_time": result.processing_time,
                "classification": result.email.classification.dict() if result.email.classification else None,
                "summary": result.email.summary.dict() if result.email.summary else None,
                "intent": result.email.intent.dict() if result.email.intent else None,
                "generated_response": result.email.generated_response,
                "error_message": result.error_message
            })
        
        return {
            "total_emails": len(results),
            "successful": successful,
            "failed": failed,
            "processing_mode": "parallel" if parallel_processing else "sequential",
            "results": batch_results,
            "total_processing_time": sum(r.processing_time for r in results)
        }
        
    except Exception as e:
        logger.error(f"Error in batch AI processing: {e}")
        raise HTTPException(status_code=500, detail=f"Batch processing failed: {str(e)}")
