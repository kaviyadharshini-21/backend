"""
Pydantic schemas for email processing API endpoints
"""

from datetime import datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field, EmailStr, validator
from enum import Enum


class UrgencyLevel(str, Enum):
    """Email urgency levels"""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class EmailCategory(str, Enum):
    """Email categories"""
    MEETING_REQUEST = "meeting_request"
    TASK_ASSIGNMENT = "task_assignment"
    INFORMATION_SHARING = "information_sharing"
    QUESTION = "question"
    ANNOUNCEMENT = "announcement"
    INVOICE_BILLING = "invoice_billing"
    SUPPORT_REQUEST = "support_request"
    SPAM = "spam"
    NEWSLETTER = "newsletter"
    OTHER = "other"


class ActionType(str, Enum):
    """Types of actions required"""
    RESPOND = "respond"
    SCHEDULE_MEETING = "schedule_meeting"
    COMPLETE_TASK = "complete_task"
    REVIEW_DOCUMENT = "review_document"
    APPROVE_REQUEST = "approve_request"
    PROVIDE_INFORMATION = "provide_information"
    NO_ACTION = "no_action"


class SenderImportance(str, Enum):
    """Sender importance levels"""
    VIP = "vip"
    MANAGER = "manager"
    COLLEAGUE = "colleague"
    CLIENT = "client"
    VENDOR = "vendor"
    UNKNOWN = "unknown"


class ProcessingStatus(str, Enum):
    """Email processing status"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    ERROR = "error"
    HUMAN_REVIEW = "human_review"


# Request Schemas
class EmailProcessRequest(BaseModel):
    """Request to process a single email"""
    email_id: str = Field(..., description="Unique email identifier")
    sender: EmailStr = Field(..., description="Email sender address")
    recipients: List[EmailStr] = Field(default=[], description="Email recipients")
    subject: str = Field(..., max_length=500, description="Email subject")
    body: str = Field(..., description="Email body content")
    html_body: Optional[str] = Field(None, description="HTML body content")
    include_draft: bool = Field(True, description="Generate response draft")
    user_preferences: Optional[Dict[str, Any]] = Field(None, description="User preferences")

    class Config:
        json_schema_extra = {
            "example": {
                "email_id": "12345",
                "sender": "client@company.com",
                "recipients": ["me@company.com"],
                "subject": "Project update required",
                "body": "Hi, can you please provide an update on the project status?",
                "include_draft": True
            }
        }


class BatchEmailProcessRequest(BaseModel):
    """Request to process multiple emails"""
    emails: List[EmailProcessRequest] = Field(..., description="List of emails to process")
    parallel_processing: bool = Field(True, description="Process emails in parallel")
    
    @validator('emails')
    def emails_not_empty(cls, v):
        if not v:
            raise ValueError('emails list cannot be empty')
        return v


class FeedbackRequest(BaseModel):
    """User feedback for AI improvement"""
    email_id: str = Field(..., description="Email ID for feedback")
    feedback_type: str = Field(..., description="Type of feedback (classification, summary, response)")
    original_result: str = Field(..., description="Original AI result")
    corrected_result: str = Field(..., description="User-corrected result")
    rating: int = Field(..., ge=1, le=5, description="Rating from 1-5")
    feedback_text: Optional[str] = Field(None, description="Additional feedback text")

    class Config:
        json_schema_extra = {
            "example": {
                "email_id": "12345",
                "feedback_type": "classification",
                "original_result": "informational",
                "corrected_result": "urgent",
                "rating": 4,
                "feedback_text": "This was actually urgent due to deadline mentioned"
            }
        }


# Response Schemas
class ActionItemSchema(BaseModel):
    """Action item extracted from email"""
    description: str = Field(..., description="Action item description")
    assignee: Optional[str] = Field(None, description="Person assigned to action")
    due_date: Optional[datetime] = Field(None, description="Due date if mentioned")
    priority: UrgencyLevel = Field(UrgencyLevel.MEDIUM, description="Action priority")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Extraction confidence")


class EmailClassificationSchema(BaseModel):
    """Email classification result"""
    category: EmailCategory = Field(..., description="Email category")
    urgency: UrgencyLevel = Field(..., description="Urgency level")
    actionability: ActionType = Field(..., description="Required action type")
    sender_importance: SenderImportance = Field(..., description="Sender importance")
    confidence_score: float = Field(..., ge=0.0, le=1.0, description="Classification confidence")
    reasoning: str = Field(..., description="Explanation for classification")
    requires_human_review: bool = Field(..., description="Needs human review")


class EmailSummarySchema(BaseModel):
    """Email summary with extracted information"""
    brief_summary: str = Field(..., description="Brief email summary")
    key_points: List[str] = Field(default=[], description="Key points from email")
    action_items: List[ActionItemSchema] = Field(default=[], description="Extracted action items")
    deadlines: List[Dict[str, Any]] = Field(default=[], description="Mentioned deadlines")
    mentioned_people: List[str] = Field(default=[], description="People mentioned in email")
    mentioned_dates: List[str] = Field(default=[], description="Dates mentioned in email")
    sentiment: str = Field("neutral", description="Email sentiment")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Summary confidence")


class EmailIntentSchema(BaseModel):
    """Email intent analysis"""
    primary_intent: str = Field(..., description="Primary intent of email")
    secondary_intents: List[str] = Field(default=[], description="Secondary intents")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Intent analysis confidence")
    requires_response: bool = Field(..., description="Email requires response")
    expected_response_time: Optional[str] = Field(None, description="Expected response timeframe")


class EmailProcessResponse(BaseModel):
    """Response from email processing"""
    email_id: str = Field(..., description="Processed email ID")
    processing_status: ProcessingStatus = Field(..., description="Processing status")
    classification: Optional[EmailClassificationSchema] = Field(None, description="Email classification")
    summary: Optional[EmailSummarySchema] = Field(None, description="Email summary")
    intent: Optional[EmailIntentSchema] = Field(None, description="Intent analysis")
    generated_response: Optional[str] = Field(None, description="Generated response draft")
    response_confidence: float = Field(0.0, ge=0.0, le=1.0, description="Response confidence")
    requires_human_review: bool = Field(False, description="Needs human review")
    processing_time: float = Field(..., description="Processing time in seconds")
    recommendations: List[str] = Field(default=[], description="Processing recommendations")
    error_message: Optional[str] = Field(None, description="Error message if failed")

    class Config:
        json_schema_extra = {
            "example": {
                "email_id": "12345",
                "processing_status": "completed",
                "classification": {
                    "category": "task_assignment",
                    "urgency": "high",
                    "actionability": "complete_task",
                    "sender_importance": "client",
                    "confidence_score": 0.87,
                    "reasoning": "Client requesting project update with urgency indicators",
                    "requires_human_review": False
                },
                "processing_time": 2.34,
                "requires_human_review": False
            }
        }


class BatchEmailProcessResponse(BaseModel):
    """Response from batch email processing"""
    total_emails: int = Field(..., description="Total emails processed")
    successful: int = Field(..., description="Successfully processed emails")
    failed: int = Field(..., description="Failed email processing")
    results: List[EmailProcessResponse] = Field(..., description="Individual processing results")
    processing_time: float = Field(..., description="Total processing time")


class QuickResponseSchema(BaseModel):
    """Quick response suggestion"""
    type: str = Field(..., description="Response type")
    text: str = Field(..., description="Response text")


class EmailStatsResponse(BaseModel):
    """Email processing statistics"""
    period_days: int = Field(..., description="Statistics period in days")
    total_emails_processed: int = Field(..., description="Total emails processed")
    average_processing_time: float = Field(..., description="Average processing time")
    confidence_scores: Dict[str, float] = Field(..., description="Average confidence scores")
    human_review_rate: float = Field(..., description="Human review rate percentage")
    error_rate: float = Field(..., description="Error rate percentage")
    category_distribution: Dict[str, int] = Field(..., description="Email category distribution")
    urgency_distribution: Dict[str, int] = Field(..., description="Urgency level distribution")


# Error Response Schema
class ErrorResponse(BaseModel):
    """Standard error response"""
    error: str = Field(..., description="Error message")
    detail: Optional[str] = Field(None, description="Detailed error information")
    type: str = Field(..., description="Error type")
    status_code: Optional[int] = Field(None, description="HTTP status code")

    class Config:
        json_schema_extra = {
            "example": {
                "error": "Email processing failed",
                "detail": "Invalid email format",
                "type": "validation_error",
                "status_code": 400
            }
        }


# User Preferences Schema
class UserPreferencesSchema(BaseModel):
    """User preferences for email processing"""
    preferred_response_tone: str = Field("professional", description="Preferred response tone")
    auto_categorization: bool = Field(True, description="Enable auto categorization")
    urgency_threshold: float = Field(0.7, ge=0.0, le=1.0, description="Urgency threshold")
    requires_confirmation: bool = Field(False, description="Require confirmation for actions")
    working_hours: Dict[str, str] = Field(default={}, description="Working hours configuration")
    signature: str = Field("", description="Email signature")
    common_responses: Dict[str, str] = Field(default={}, description="Common response templates")
    blocked_senders: List[str] = Field(default=[], description="Blocked sender addresses")
    vip_senders: List[str] = Field(default=[], description="VIP sender addresses")

    class Config:
        json_schema_extra = {
            "example": {
                "preferred_response_tone": "professional",
                "auto_categorization": True,
                "urgency_threshold": 0.7,
                "working_hours": {
                    "start": "09:00",
                    "end": "17:00",
                    "timezone": "UTC"
                },
                "signature": "Best regards,\nJohn Doe"
            }
        }



