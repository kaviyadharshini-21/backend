"""
Enhanced Email Processing Orchestrator integrating all AI processing components.
"""

import asyncio
from datetime import datetime
from typing import Dict, List, Optional, Tuple, Any
from concurrent.futures import ThreadPoolExecutor

from models.email_models import (
    EnhancedEmail, EmailProcessingResult, EmailClassification,
    EmailSummary, EmailIntent, UserPreferences, LearningFeedback,
    ThreadContext
)
from services.email_classification_service import EnhancedEmailClassifier
from services.thread_analysis_service import EnhancedThreadAnalyzer
from services.intelligent_draft_service import IntelligentDraftGenerator
from services.learning_service import LearningEngine
from utils.logger import get_logger

logger = get_logger(__name__)


class EnhancedEmailProcessor:
    """
    Main orchestrator for enhanced email processing with AI capabilities.
    Integrates classification, analysis, draft generation, and learning.
    """
    
    def __init__(self, enable_learning: bool = True):
        # Initialize all AI services
        self.classifier = EnhancedEmailClassifier()
        self.analyzer = EnhancedThreadAnalyzer()
        self.draft_generator = IntelligentDraftGenerator()
        
        # Initialize learning engine
        self.learning_enabled = enable_learning
        if enable_learning:
            self.learning_engine = LearningEngine()
        
        # Processing configuration
        self.parallel_processing = True
        self.max_workers = 4
        
        # Default user preferences (can be overridden)
        self.default_preferences = UserPreferences(
            preferred_response_tone="professional",
            auto_categorization=True,
            urgency_threshold=0.7,
            requires_confirmation=False
        )
    
    async def process_email_comprehensive(
        self, 
        email: EnhancedEmail, 
        user_preferences: Optional[UserPreferences] = None,
        include_draft: bool = True,
        thread_emails: Optional[List[EnhancedEmail]] = None
    ) -> EmailProcessingResult:
        """
        Process email with full AI enhancement pipeline.
        
        Args:
            email: Email to process
            user_preferences: User-specific preferences
            include_draft: Whether to generate response draft
            thread_emails: Related emails in the thread for context
            
        Returns:
            Complete processing result with all AI enhancements
        """
        
        start_time = datetime.now()
        processing_result = EmailProcessingResult(
            email=email,
            success=False,
            processing_time=0.0,
            confidence_scores={},
            recommendations=[]
        )
        
        try:
            # Use provided preferences or defaults
            preferences = user_preferences or self.default_preferences
            
            # Step 1: Classification with confidence scoring
            logger.info(f"Starting classification for email {email.id}")
            classification = await self._classify_email_async(email)
            email.classification = classification
            processing_result.confidence_scores["classification"] = classification.confidence_score
            
            # Step 2: Thread context analysis (if thread emails provided)
            thread_context = None
            if thread_emails:
                logger.info(f"Analyzing thread context for email {email.id}")
                thread_context = self.analyzer.analyze_thread_context(thread_emails + [email])
                email.thread_context = thread_context
            
            # Step 3: Comprehensive email analysis
            logger.info(f"Starting comprehensive analysis for email {email.id}")
            summary, intent = await self._analyze_email_async(email, thread_context)
            email.summary = summary
            email.intent = intent
            processing_result.confidence_scores["summary"] = summary.confidence
            processing_result.confidence_scores["intent"] = intent.confidence
            
            # Step 4: Generate intelligent response draft (if requested)
            if include_draft and intent.requires_response:
                logger.info(f"Generating response draft for email {email.id}")
                response_draft, response_confidence = await self._generate_draft_async(
                    email, summary, intent, preferences, thread_context
                )
                email.generated_response = response_draft
                email.response_confidence = response_confidence
                processing_result.confidence_scores["response"] = response_confidence
            
            # Step 5: Apply learning insights
            if self.learning_enabled:
                await self._apply_learning_insights(email, preferences)
            
            # Step 6: Generate recommendations
            recommendations = self._generate_processing_recommendations(email, processing_result)
            processing_result.recommendations = recommendations
            
            # Step 7: Determine if human review is needed
            email.requires_human_review = self._requires_human_review(email, processing_result)
            
            # Update processing metadata
            processing_time = (datetime.now() - start_time).total_seconds()
            email.processing_status = "completed"
            email.processing_timestamp = datetime.now()
            email.processing_duration = processing_time
            
            processing_result.email = email
            processing_result.success = True
            processing_result.processing_time = processing_time
            
            logger.info(f"Email {email.id} processed successfully in {processing_time:.2f}s")
            
            return processing_result
            
        except Exception as e:
            error_msg = f"Email processing failed for {email.id}: {str(e)}"
            logger.error(error_msg)
            
            email.processing_status = "error"
            processing_result.error_message = error_msg
            processing_result.processing_time = (datetime.now() - start_time).total_seconds()
            
            return processing_result
    
    async def _classify_email_async(self, email: EnhancedEmail) -> EmailClassification:
        """Asynchronous email classification"""
        loop = asyncio.get_event_loop()
        with ThreadPoolExecutor(max_workers=1) as executor:
            return await loop.run_in_executor(
                executor, 
                self.classifier.classify_email, 
                email
            )
    
    async def _analyze_email_async(
        self, 
        email: EnhancedEmail, 
        thread_context: Optional[ThreadContext]
    ) -> Tuple[EmailSummary, EmailIntent]:
        """Asynchronous email analysis"""
        loop = asyncio.get_event_loop()
        with ThreadPoolExecutor(max_workers=1) as executor:
            return await loop.run_in_executor(
                executor,
                self.analyzer.analyze_email_comprehensive,
                email,
                thread_context
            )
    
    async def _generate_draft_async(
        self,
        email: EnhancedEmail,
        summary: EmailSummary,
        intent: EmailIntent,
        preferences: UserPreferences,
        thread_context: Optional[ThreadContext]
    ) -> Tuple[str, float]:
        """Asynchronous draft generation"""
        loop = asyncio.get_event_loop()
        with ThreadPoolExecutor(max_workers=1) as executor:
            return await loop.run_in_executor(
                executor,
                self.draft_generator.generate_intelligent_response,
                email,
                summary,
                intent,
                preferences,
                thread_context
            )
    
    async def _apply_learning_insights(self, email: EnhancedEmail, preferences: UserPreferences):
        """Apply learning insights to improve processing"""
        if not self.learning_enabled:
            return
        
        try:
            # Get classification suggestions from learning
            email_content = {
                "subject": email.subject,
                "body": email.body,
                "sender": email.sender
            }
            
            suggestions = self.learning_engine.get_classification_suggestions(email_content)
            
            # Adjust classification confidence if learning suggests different result
            if suggestions and email.classification:
                best_suggestion = max(suggestions.items(), key=lambda x: x[1])
                if best_suggestion[1] > 0.8:  # High confidence from learning
                    current_category = email.classification.category.value
                    if best_suggestion[0] != current_category:
                        # Log potential improvement opportunity
                        logger.info(f"Learning suggests {best_suggestion[0]} instead of {current_category} for email {email.id}")
        
        except Exception as e:
            logger.error(f"Failed to apply learning insights: {e}")
    
    def _generate_processing_recommendations(
        self, 
        email: EnhancedEmail, 
        result: EmailProcessingResult
    ) -> List[str]:
        """Generate processing recommendations based on results"""
        
        recommendations = []
        
        # Check confidence scores
        avg_confidence = sum(result.confidence_scores.values()) / len(result.confidence_scores) if result.confidence_scores else 0.0
        
        if avg_confidence < 0.6:
            recommendations.append("Low confidence scores - consider human review")
        
        # Check classification-specific recommendations
        if email.classification:
            if email.classification.urgency.value == "critical":
                recommendations.append("Critical urgency - immediate attention required")
            
            if email.classification.category.value == "meeting_request":
                recommendations.append("Meeting request detected - check calendar availability")
            
            if email.classification.sender_importance.value == "vip":
                recommendations.append("VIP sender - prioritize response")
        
        # Check intent-specific recommendations
        if email.intent:
            if email.intent.requires_response and email.intent.expected_response_time == "immediate":
                recommendations.append("Immediate response expected")
            
            if len(email.intent.secondary_intents) > 2:
                recommendations.append("Multiple intents detected - address all points in response")
        
        # Check summary-specific recommendations
        if email.summary:
            if len(email.summary.action_items) > 3:
                recommendations.append("Multiple action items - consider task management")
            
            if email.summary.deadlines:
                recommendations.append("Deadlines mentioned - add to calendar")
        
        return recommendations
    
    def _requires_human_review(self, email: EnhancedEmail, result: EmailProcessingResult) -> bool:
        """Determine if email requires human review"""
        
        # Classification requires review
        if email.classification and email.classification.requires_human_review:
            return True
        
        # Low confidence scores
        avg_confidence = sum(result.confidence_scores.values()) / len(result.confidence_scores) if result.confidence_scores else 0.0
        if avg_confidence < 0.5:
            return True
        
        # Critical or VIP emails
        if email.classification:
            if email.classification.urgency.value == "critical":
                return True
            if email.classification.sender_importance.value == "vip":
                return True
        
        # Complex emails with multiple action items
        if email.summary and len(email.summary.action_items) > 3:
            return True
        
        # Conflicting AI results
        if email.classification and email.intent:
            if (email.classification.category.value == "informational" and 
                email.intent.requires_response):
                return True
        
        return False
    
    async def process_email_batch(
        self,
        emails: List[EnhancedEmail],
        user_preferences: Optional[UserPreferences] = None,
        include_drafts: bool = True
    ) -> List[EmailProcessingResult]:
        """Process multiple emails efficiently"""
        
        logger.info(f"Starting batch processing of {len(emails)} emails")
        
        if self.parallel_processing:
            # Process emails in parallel
            tasks = [
                self.process_email_comprehensive(
                    email, 
                    user_preferences, 
                    include_drafts
                ) for email in emails
            ]
            
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Handle exceptions
            processed_results = []
            for i, result in enumerate(results):
                if isinstance(result, Exception):
                    logger.error(f"Batch processing failed for email {emails[i].id}: {result}")
                    processed_results.append(EmailProcessingResult(
                        email=emails[i],
                        success=False,
                        error_message=str(result)
                    ))
                else:
                    processed_results.append(result)
            
            return processed_results
        
        else:
            # Process emails sequentially
            results = []
            for email in emails:
                result = await self.process_email_comprehensive(
                    email, 
                    user_preferences, 
                    include_drafts
                )
                results.append(result)
            
            return results
    
    def record_user_feedback(
        self,
        email_id: str,
        feedback_type: str,
        original_result: str,
        corrected_result: str,
        user_rating: int,
        feedback_text: Optional[str] = None
    ) -> bool:
        """Record user feedback for learning improvement"""
        
        if not self.learning_enabled:
            logger.warning("Learning is disabled - feedback not recorded")
            return False
        
        feedback = LearningFeedback(
            email_id=email_id,
            feedback_type=feedback_type,
            original_result=original_result,
            corrected_result=corrected_result,
            user_rating=user_rating,
            feedback_text=feedback_text
        )
        
        return self.learning_engine.record_feedback(feedback)
    
    def get_processing_statistics(self, days: int = 7) -> Dict[str, Any]:
        """Get processing statistics for the last N days"""
        
        stats = {
            "period_days": days,
            "total_emails_processed": 0,
            "average_processing_time": 0.0,
            "confidence_scores": {
                "classification": 0.0,
                "summary": 0.0,
                "intent": 0.0,
                "response": 0.0
            },
            "human_review_rate": 0.0,
            "error_rate": 0.0
        }
        
        if self.learning_enabled:
            performance_report = self.learning_engine.generate_performance_report(days)
            stats.update(performance_report)
        
        return stats
    
    def update_user_preferences(
        self,
        user_id: str,
        current_preferences: UserPreferences,
        recent_feedback: List[LearningFeedback]
    ) -> UserPreferences:
        """Update user preferences based on learning"""
        
        if not self.learning_enabled:
            return current_preferences
        
        return self.learning_engine.adapt_user_preferences(
            user_id,
            current_preferences,
            recent_feedback
        )
    
    def get_quick_response_suggestions(self, email: EnhancedEmail) -> List[Dict[str, str]]:
        """Get quick response suggestions for email"""
        
        if not email.intent:
            return []
        
        return self.draft_generator.generate_quick_responses(email, email.intent)
    
    def validate_email_processing(self, email: EnhancedEmail) -> Dict[str, bool]:
        """Validate that email processing completed successfully"""
        
        validation_results = {
            "has_classification": email.classification is not None,
            "has_summary": email.summary is not None,
            "has_intent": email.intent is not None,
            "classification_confidence_ok": (
                email.classification and email.classification.confidence_score > 0.3
            ) if email.classification else False,
            "summary_confidence_ok": (
                email.summary and email.summary.confidence > 0.3
            ) if email.summary else False,
            "processing_completed": email.processing_status == "completed",
            "response_generated": email.generated_response is not None
        }
        
        validation_results["overall_valid"] = all([
            validation_results["has_classification"],
            validation_results["has_summary"], 
            validation_results["has_intent"],
            validation_results["processing_completed"]
        ])
        
        return validation_results
