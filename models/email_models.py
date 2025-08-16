"""
Enhanced email data models for Core AI Processing Layer.
"""

from datetime import datetime
from typing import List, Dict, Optional, Any
from dataclasses import dataclass, field
from enum import Enum


class UrgencyLevel(Enum):
    """Email urgency levels"""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class EmailCategory(Enum):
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


class ActionType(Enum):
    """Types of actions required"""
    RESPOND = "respond"
    SCHEDULE_MEETING = "schedule_meeting"
    COMPLETE_TASK = "complete_task"
    REVIEW_DOCUMENT = "review_document"
    APPROVE_REQUEST = "approve_request"
    PROVIDE_INFORMATION = "provide_information"
    NO_ACTION = "no_action"


class SenderImportance(Enum):
    """Sender importance levels"""
    VIP = "vip"
    MANAGER = "manager"
    COLLEAGUE = "colleague"
    CLIENT = "client"
    VENDOR = "vendor"
    UNKNOWN = "unknown"


@dataclass
class EmailClassification:
    """Enhanced email classification with confidence and reasoning"""
    category: EmailCategory
    urgency: UrgencyLevel
    actionability: ActionType
    sender_importance: SenderImportance
    confidence_score: float  # 0.0 to 1.0
    reasoning: str
    requires_human_review: bool = False
    classification_timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class ActionItem:
    """Extracted action item from email"""
    description: str
    assignee: Optional[str] = None
    due_date: Optional[datetime] = None
    priority: UrgencyLevel = UrgencyLevel.MEDIUM
    status: str = "pending"
    confidence: float = 0.0


@dataclass
class EmailIntent:
    """Email intent analysis"""
    primary_intent: str
    secondary_intents: List[str] = field(default_factory=list)
    confidence: float = 0.0
    requires_response: bool = False
    expected_response_time: Optional[str] = None


@dataclass
class ThreadContext:
    """Email thread context and analysis"""
    thread_id: str
    email_count: int
    participants: List[str] = field(default_factory=list)
    key_topics: List[str] = field(default_factory=list)
    conversation_summary: str = ""
    last_response_date: Optional[datetime] = None
    is_ongoing: bool = True


@dataclass
class EmailSummary:
    """Enhanced email summary with structured information"""
    brief_summary: str
    key_points: List[str] = field(default_factory=list)
    action_items: List[ActionItem] = field(default_factory=list)
    deadlines: List[Dict[str, Any]] = field(default_factory=list)
    mentioned_people: List[str] = field(default_factory=list)
    mentioned_dates: List[str] = field(default_factory=list)
    attachments_summary: List[str] = field(default_factory=list)
    sentiment: str = "neutral"
    confidence: float = 0.0


@dataclass
class UserPreferences:
    """User preferences for email processing"""
    preferred_response_tone: str = "professional"
    auto_categorization: bool = True
    urgency_threshold: float = 0.7
    requires_confirmation: bool = False
    working_hours: Dict[str, str] = field(default_factory=dict)
    signature: str = ""
    common_responses: Dict[str, str] = field(default_factory=dict)
    blocked_senders: List[str] = field(default_factory=list)
    vip_senders: List[str] = field(default_factory=list)


@dataclass
class LearningFeedback:
    """User feedback for learning and improvement"""
    email_id: str
    feedback_type: str  # "classification", "summary", "response"
    original_result: str
    corrected_result: str
    user_rating: int  # 1-5 scale
    feedback_text: Optional[str] = None
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class EnhancedEmail:
    """Complete email data structure with all AI enhancements"""
    # Basic email fields
    id: str
    sender: str
    recipients: List[str] = field(default_factory=list)
    subject: str = ""
    body: str = ""
    html_body: Optional[str] = None
    timestamp: datetime = field(default_factory=datetime.now)
    
    # Enhanced AI analysis
    classification: Optional[EmailClassification] = None
    summary: Optional[EmailSummary] = None
    intent: Optional[EmailIntent] = None
    thread_context: Optional[ThreadContext] = None
    
    # Processing metadata
    processing_status: str = "pending"  # pending, processing, completed, error
    processing_timestamp: Optional[datetime] = None
    processing_duration: Optional[float] = None
    
    # Response data
    generated_response: Optional[str] = None
    response_confidence: float = 0.0
    requires_human_review: bool = False
    
    # Learning data
    user_feedback: Optional[LearningFeedback] = None
    correction_count: int = 0
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization"""
        return {
            "id": self.id,
            "sender": self.sender,
            "recipients": self.recipients,
            "subject": self.subject,
            "body": self.body,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
            "classification": {
                "category": self.classification.category.value if self.classification else None,
                "urgency": self.classification.urgency.value if self.classification else None,
                "actionability": self.classification.actionability.value if self.classification else None,
                "sender_importance": self.classification.sender_importance.value if self.classification else None,
                "confidence_score": self.classification.confidence_score if self.classification else 0.0,
                "reasoning": self.classification.reasoning if self.classification else "",
                "requires_human_review": self.classification.requires_human_review if self.classification else False
            } if self.classification else None,
            "summary": {
                "brief_summary": self.summary.brief_summary if self.summary else "",
                "key_points": self.summary.key_points if self.summary else [],
                "action_items": [
                    {
                        "description": item.description,
                        "assignee": item.assignee,
                        "due_date": item.due_date.isoformat() if item.due_date else None,
                        "priority": item.priority.value,
                        "confidence": item.confidence
                    } for item in self.summary.action_items
                ] if self.summary and self.summary.action_items else [],
                "sentiment": self.summary.sentiment if self.summary else "neutral",
                "confidence": self.summary.confidence if self.summary else 0.0
            } if self.summary else None,
            "processing_status": self.processing_status,
            "generated_response": self.generated_response,
            "response_confidence": self.response_confidence,
            "requires_human_review": self.requires_human_review
        }


@dataclass
class EmailProcessingResult:
    """Result of email processing with all AI enhancements"""
    email: EnhancedEmail
    success: bool
    error_message: Optional[str] = None
    processing_time: float = 0.0
    confidence_scores: Dict[str, float] = field(default_factory=dict)
    recommendations: List[str] = field(default_factory=list)



