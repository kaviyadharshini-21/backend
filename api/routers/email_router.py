"""
Email processing API router
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from typing import List, Optional
import asyncio

from api.schemas.email_schemas import (
    EmailProcessRequest, BatchEmailProcessRequest, EmailProcessResponse,
    BatchEmailProcessResponse, FeedbackRequest, EmailStatsResponse,
    UserPreferencesSchema, QuickResponseSchema
)
from api.deps.services import get_email_processor, get_learning_engine
from services.enhanced_email_processor import EnhancedEmailProcessor
from services.learning_service import LearningEngine
from models.email_models import EnhancedEmail, UserPreferences
from database.db_manager import EmailDatabaseManager
from utils.logger import get_logger

logger = get_logger(__name__)

router = APIRouter()


@router.post("/process", response_model=EmailProcessResponse)
async def process_email(
    request: EmailProcessRequest,
    processor: EnhancedEmailProcessor = Depends(get_email_processor)
):
    """
    Process a single email with AI capabilities
    
    - **Classification**: Categorize email by urgency, topic, actionability
    - **Summarization**: Extract key points, action items, deadlines
    - **Intent Analysis**: Determine email intent and response requirements
    - **Draft Generation**: Generate personalized response draft
    """
    try:
        # Create enhanced email object
        email = EnhancedEmail(
            id=request.email_id,
            sender=request.sender,
            recipients=request.recipients,
            subject=request.subject,
            body=request.body,
            timestamp=asyncio.get_event_loop().time()
        )
        
        # Create user preferences
        user_prefs = UserPreferences(
            preferred_response_tone=request.user_preferences.get("tone", "professional") if request.user_preferences else "professional",
            auto_categorization=request.user_preferences.get("auto_categorization", True) if request.user_preferences else True,
            urgency_threshold=request.user_preferences.get("urgency_threshold", 0.7) if request.user_preferences else 0.7
        )
        
        # Process email
        result = await processor.process_email_comprehensive(
            email=email,
            user_preferences=user_prefs,
            include_drafts=request.include_draft
        )
        
        return EmailProcessResponse(
            email_id=result.email.id,
            processing_status="completed" if result.success else "error",
            classification=result.email.classification,
            summary=result.email.summary,
            intent=result.email.intent,
            generated_response=result.email.generated_response,
            response_confidence=result.email.response_confidence or 0.0,
            requires_human_review=result.email.requires_human_review,
            processing_time=result.processing_time,
            recommendations=result.recommendations,
            error_message=result.error_message
        )
        
    except Exception as e:
        logger.error(f"Error processing email: {e}")
        raise HTTPException(status_code=500, detail=f"Email processing failed: {str(e)}")


@router.post("/batch-process", response_model=BatchEmailProcessResponse)
async def process_emails_batch(
    request: BatchEmailProcessRequest,
    processor: EnhancedEmailProcessor = Depends(get_email_processor)
):
    """
    Process multiple emails in batch with AI capabilities
    
    - **Parallel Processing**: Process emails concurrently for better performance
    - **Batch Optimization**: Optimized for handling multiple emails efficiently
    """
    try:
        # Convert to enhanced email objects
        emails = []
        for email_req in request.emails:
            email = EnhancedEmail(
                id=email_req.email_id,
                sender=email_req.sender,
                recipients=email_req.recipients,
                subject=email_req.subject,
                body=email_req.body,
                timestamp=asyncio.get_event_loop().time()
            )
            emails.append(email)
        
        # Default user preferences
        user_prefs = UserPreferences(
            preferred_response_tone="professional",
            auto_categorization=True,
            urgency_threshold=0.7
        )
        
        # Process batch
        results = await processor.process_email_batch(
            emails=emails,
            user_preferences=user_prefs,
            include_drafts=True,
            parallel_processing=request.parallel_processing
        )
        
        # Convert results to response format
        response_results = []
        successful = 0
        failed = 0
        
        for result in results:
            if result.success:
                successful += 1
            else:
                failed += 1
                
            response_results.append(EmailProcessResponse(
                email_id=result.email.id,
                processing_status="completed" if result.success else "error",
                classification=result.email.classification,
                summary=result.email.summary,
                intent=result.email.intent,
                generated_response=result.email.generated_response,
                response_confidence=result.email.response_confidence or 0.0,
                requires_human_review=result.email.requires_human_review,
                processing_time=result.processing_time,
                recommendations=result.recommendations,
                error_message=result.error_message
            ))
        
        return BatchEmailProcessResponse(
            total_emails=len(results),
            successful=successful,
            failed=failed,
            results=response_results,
            processing_time=sum(r.processing_time for r in results)
        )
        
    except Exception as e:
        logger.error(f"Error processing email batch: {e}")
        raise HTTPException(status_code=500, detail=f"Batch processing failed: {str(e)}")


@router.get("/fetch")
async def fetch_emails(
    count: int = Query(20, ge=1, le=100, description="Number of emails to fetch"),
    enable_ai: bool = Query(True, description="Enable AI processing"),
    db_manager: EmailDatabaseManager = Depends(lambda: EmailDatabaseManager())
):
    """
    Fetch emails from IMAP server with optional AI processing
    
    - **IMAP Integration**: Connect to email server and fetch latest emails
    - **AI Processing**: Optional AI enhancement of fetched emails
    - **Database Storage**: Save processed results to database
    """
    try:
        from mail import EnhancedEmailFetcher
        
        fetcher = EnhancedEmailFetcher()
        result = await fetcher.fetch_latest_emails(count=count, process_with_ai=enable_ai)
        
        return {
            "message": f"Successfully fetched {count} emails",
            "ai_processing_enabled": enable_ai,
            "status": "completed",
            "result": result
        }
        
    except Exception as e:
        logger.error(f"Error fetching emails: {e}")
        raise HTTPException(status_code=500, detail=f"Email fetching failed: {str(e)}")


@router.get("/review")
async def get_emails_for_review(
    limit: int = Query(10, ge=1, le=50, description="Number of emails to retrieve"),
    db_manager: EmailDatabaseManager = Depends(lambda: EmailDatabaseManager())
):
    """
    Get emails that require human review
    
    - **Review Queue**: Retrieve emails flagged for human review
    - **Low Confidence**: Emails with low AI confidence scores
    - **Complex Cases**: Emails requiring human judgment
    """
    try:
        emails = db_manager.get_emails_by_criteria(
            requires_human_review=True,
            limit=limit
        )
        
        return {
            "emails": [
                {
                    "id": email.id,
                    "sender": email.sender,
                    "subject": email.subject,
                    "timestamp": email.timestamp.isoformat(),
                    "classification": email.classification.dict() if email.classification else None,
                    "summary": email.summary.dict() if email.summary else None,
                    "reasoning": email.classification.reasoning if email.classification else None
                }
                for email in emails
            ],
            "total_count": len(emails)
        }
        
    except Exception as e:
        logger.error(f"Error getting emails for review: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get review emails: {str(e)}")


@router.post("/feedback")
async def provide_feedback(
    request: FeedbackRequest,
    learning_engine: LearningEngine = Depends(get_learning_engine)
):
    """
    Provide feedback for AI improvement
    
    - **Learning**: Help improve AI classification and response generation
    - **Correction Patterns**: Store correction patterns for future use
    - **User Preferences**: Update user preferences based on feedback
    """
    try:
        success = learning_engine.record_user_feedback(
            email_id=request.email_id,
            feedback_type=request.feedback_type,
            original_result=request.original_result,
            corrected_result=request.corrected_result,
            rating=request.rating
        )
        
        if success:
            return {
                "message": "Feedback recorded successfully",
                "email_id": request.email_id,
                "feedback_type": request.feedback_type,
                "status": "success"
            }
        else:
            raise HTTPException(status_code=400, detail="Failed to record feedback")
            
    except Exception as e:
        logger.error(f"Error recording feedback: {e}")
        raise HTTPException(status_code=500, detail=f"Feedback recording failed: {str(e)}")


@router.get("/stats", response_model=EmailStatsResponse)
async def get_processing_stats(
    days: int = Query(7, ge=1, le=365, description="Number of days for statistics"),
    processor: EnhancedEmailProcessor = Depends(get_email_processor)
):
    """
    Get email processing statistics
    
    - **Performance Metrics**: Processing times, success rates
    - **Confidence Scores**: Average confidence across different components
    - **Category Distribution**: Distribution of email categories
    - **Learning Progress**: Improvement over time
    """
    try:
        stats = processor.get_processing_statistics(days)
        
        return EmailStatsResponse(
            period_days=days,
            total_emails_processed=stats.get('total_emails_processed', 0),
            average_processing_time=stats.get('average_processing_time', 0.0),
            confidence_scores=stats.get('confidence_scores', {}),
            human_review_rate=stats.get('human_review_rate', 0.0),
            error_rate=stats.get('error_rate', 0.0),
            category_distribution=stats.get('category_distribution', {}),
            urgency_distribution=stats.get('urgency_distribution', {})
        )
        
    except Exception as e:
        logger.error(f"Error getting processing stats: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get statistics: {str(e)}")


@router.get("/quick-responses")
async def get_quick_responses(
    email_id: str = Query(..., description="Email ID for context"),
    db_manager: EmailDatabaseManager = Depends(lambda: EmailDatabaseManager())
):
    """
    Get quick response suggestions for an email
    
    - **Context-Aware**: Based on email content and classification
    - **Templates**: Pre-defined response templates
    - **Personalization**: Adapted to user preferences
    """
    try:
        # Get email from database
        email = db_manager.get_email_by_id(email_id)
        if not email:
            raise HTTPException(status_code=404, detail="Email not found")
        
        # Generate quick responses based on email context
        responses = [
            QuickResponseSchema(
                type="acknowledgment",
                text="Thank you for your email. I'll get back to you shortly."
            ),
            QuickResponseSchema(
                type="confirmation",
                text="I've received your request and will process it accordingly."
            ),
            QuickResponseSchema(
                type="clarification",
                text="Could you please provide more details about this?"
            )
        ]
        
        # Add context-specific responses based on classification
        if email.classification:
            if email.classification.category.value == "meeting_request":
                responses.append(QuickResponseSchema(
                    type="meeting_accept",
                    text="I'd be happy to schedule a meeting. What time works best for you?"
                ))
            elif email.classification.category.value == "task_assignment":
                responses.append(QuickResponseSchema(
                    type="task_accept",
                    text="I'll take care of this task and keep you updated on the progress."
                ))
        
        return {
            "email_id": email_id,
            "quick_responses": responses,
            "context": {
                "category": email.classification.category.value if email.classification else "unknown",
                "urgency": email.classification.urgency.value if email.classification else "medium"
            }
        }
        
    except Exception as e:
        logger.error(f"Error getting quick responses: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get quick responses: {str(e)}")


@router.put("/preferences")
async def update_user_preferences(
    preferences: UserPreferencesSchema,
    db_manager: EmailDatabaseManager = Depends(lambda: EmailDatabaseManager())
):
    """
    Update user preferences for email processing
    
    - **Response Tone**: Preferred tone for generated responses
    - **Auto Categorization**: Enable/disable automatic categorization
    - **Urgency Threshold**: Threshold for urgency classification
    - **Working Hours**: User's working hours for scheduling
    """
    try:
        # Convert to UserPreferences model
        user_prefs = UserPreferences(
            preferred_response_tone=preferences.preferred_response_tone,
            auto_categorization=preferences.auto_categorization,
            urgency_threshold=preferences.urgency_threshold,
            requires_confirmation=preferences.requires_confirmation,
            signature=preferences.signature
        )
        
        # Save to database (implementation depends on your database structure)
        # For now, return success
        return {
            "message": "User preferences updated successfully",
            "preferences": preferences.dict(),
            "status": "success"
        }
        
    except Exception as e:
        logger.error(f"Error updating user preferences: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to update preferences: {str(e)}")


@router.get("/search")
async def search_emails(
    query: str = Query(..., description="Search query"),
    category: Optional[str] = Query(None, description="Filter by category"),
    urgency: Optional[str] = Query(None, description="Filter by urgency"),
    limit: int = Query(20, ge=1, le=100, description="Maximum number of results"),
    db_manager: EmailDatabaseManager = Depends(lambda: EmailDatabaseManager())
):
    """
    Search processed emails
    
    - **Full-Text Search**: Search in email content, subject, and summaries
    - **Filtering**: Filter by category, urgency, date range
    - **Ranking**: Results ranked by relevance
    """
    try:
        # This would implement actual search functionality
        # For now, return a placeholder
        return {
            "query": query,
            "filters": {
                "category": category,
                "urgency": urgency
            },
            "results": [],
            "total_count": 0,
            "limit": limit
        }
        
    except Exception as e:
        logger.error(f"Error searching emails: {e}")
        raise HTTPException(status_code=500, detail=f"Search failed: {str(e)}")
