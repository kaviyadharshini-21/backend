import imaplib
import email
import asyncio
from datetime import datetime
from email.header import decode_header
from typing import List, Optional, Dict, Any

from config import IMAP_USERNAME, IMAP_PASSWORD, IMAP_SERVER
from core.email_imap import extract_email_body
from models.email_models import EnhancedEmail, UserPreferences
from services.enhanced_email_processor import EnhancedEmailProcessor
from database.db_manager import EmailDatabaseManager
from utils.logger import get_logger

logger = get_logger(__name__)


class EnhancedEmailFetcher:
    """
    Enhanced email fetcher with AI processing capabilities.
    
    This class provides methods to fetch emails from IMAP servers and process them
    with AI capabilities including classification, summarization, and intent analysis.
    All methods return JSON-serializable results without CLI interactions.
    """
    
    def __init__(self):
        """Initialize the email fetcher with AI processor and database manager."""
        self.processor = EnhancedEmailProcessor(enable_learning=True)
        self.db_manager = EmailDatabaseManager()
        
        # Default user preferences (can be loaded from database)
        self.user_preferences = UserPreferences(
            preferred_response_tone="professional",
            auto_categorization=True,
            urgency_threshold=0.7,
            requires_confirmation=False,
            signature="Best regards,\nAI Email Assistant"
        )
    
    async def fetch_latest_emails(self, count: int = 20, process_with_ai: bool = True) -> Dict[str, Any]:
        """
        Fetch and process emails with enhanced AI capabilities.
        
        Args:
            count: Number of emails to fetch (default: 20)
            process_with_ai: Whether to process emails with AI (default: True)
            
        Returns:
            Dict containing:
                - success: Boolean indicating if operation was successful
                - emails: List of enhanced email objects
                - processed_results: List of processing results (if AI processing enabled)
                - error_message: Error message if operation failed
                - stats: Processing statistics
        """
        try:
            # Connect to IMAP server
            mail = imaplib.IMAP4_SSL(IMAP_SERVER)
            mail.login(IMAP_USERNAME, IMAP_PASSWORD)

            # Select inbox
            mail.select("inbox")

            # Search all emails
            status, messages = mail.search(None, "ALL")
            email_ids = messages[0].split()

            # Get the last 'count' emails (most recent)
            latest_ids = email_ids[-count:]
            
            enhanced_emails = []

            for num in reversed(latest_ids):
                try:
                    status, data = mail.fetch(num, "(RFC822)")
                    raw_email = data[0][1]
                    msg = email.message_from_bytes(raw_email)

                    # Create enhanced email object
                    enhanced_email = self._create_enhanced_email_from_message(msg, num)
                    enhanced_emails.append(enhanced_email)
                    
                except Exception as e:
                    logger.error(f"Failed to process email {num}: {e}")
                    continue

            mail.logout()
            
            result = {
                "success": True,
                "emails": enhanced_emails,
                "processed_results": [],
                "error_message": None,
                "stats": {
                    "total_fetched": len(enhanced_emails),
                    "ai_processing_enabled": process_with_ai
                }
            }
            
            # Process emails with AI if enabled
            if process_with_ai and enhanced_emails:
                logger.info(f"Processing {len(enhanced_emails)} emails with AI...")
                try:
                    # Get the current event loop
                    loop = asyncio.get_event_loop()
                    if loop.is_running():
                        # If we're in an async context, use create_task
                        task = loop.create_task(
                            self.processor.process_email_batch(
                                enhanced_emails, 
                                self.user_preferences,
                                include_drafts=True
                            )
                        )
                        processed_results = await task
                    else:
                        # If no loop is running, we can use run_until_complete
                        processed_results = loop.run_until_complete(
                            self.processor.process_email_batch(
                                enhanced_emails, 
                                self.user_preferences,
                                include_drafts=True
                            )
                        )
                except RuntimeError:
                    # Fallback: create a new event loop
                    new_loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(new_loop)
                    try:
                        processed_results = new_loop.run_until_complete(
                            self.processor.process_email_batch(
                                enhanced_emails, 
                                self.user_preferences,
                                include_drafts=True
                            )
                        )
                    finally:
                        new_loop.close()
                
                result["processed_results"] = processed_results
                result["stats"]["ai_processed"] = len(processed_results)
                
                # Save to database
                self._save_processing_results(processed_results)
            
            return result
                
        except Exception as e:
            logger.error(f"Failed to fetch emails: {e}")
            return {
                "success": False,
                "emails": [],
                "processed_results": [],
                "error_message": str(e),
                "stats": {}
            }
    
    def _create_enhanced_email_from_message(self, msg, email_id) -> EnhancedEmail:
        """
        Create enhanced email object from email message.
        
        Args:
            msg: Email message object
            email_id: Email ID
            
        Returns:
            EnhancedEmail object
        """
        # Decode subject
        subject, encoding = decode_header(msg["Subject"])[0]
        if isinstance(subject, bytes):
            subject = subject.decode(encoding if encoding else "utf-8")

        # Decode sender
        from_, encoding = decode_header(msg.get("From"))[0]
        if isinstance(from_, bytes):
            from_ = from_.decode(encoding if encoding else "utf-8")
        
        # Extract recipients
        recipients = []
        if msg.get("To"):
            to_header, encoding = decode_header(msg.get("To"))[0]
            if isinstance(to_header, bytes):
                to_header = to_header.decode(encoding if encoding else "utf-8")
            recipients = [addr.strip() for addr in to_header.split(",")]

        # Extract body
        body = extract_email_body(msg)

        # Get email date
        email_date = None
        if msg.get("Date"):
            try:
                email_date = email.utils.parsedate_to_datetime(msg.get("Date"))
            except:
                email_date = datetime.now()
        else:
            email_date = datetime.now()

        return EnhancedEmail(
            id=email_id.decode() if isinstance(email_id, bytes) else str(email_id),
            sender=from_,
            recipients=recipients,
            subject=subject or "(No Subject)",
            body=body or "",
            timestamp=email_date
        )
    
    def _save_processing_results(self, results: List) -> Dict[str, Any]:
        """
        Save processing results to database.
        
        Args:
            results: List of processing results
            
        Returns:
            Dict containing save statistics
        """
        saved_count = 0
        for result in results:
            try:
                # Save enhanced email
                if self.db_manager.save_enhanced_email(result.email):
                    saved_count += 1
                
                # Save processing result
                self.db_manager.save_processing_result(result)
                
            except Exception as e:
                logger.error(f"Failed to save email {result.email.id}: {e}")
        
        return {
            "saved_count": saved_count,
            "total_count": len(results),
            "success_rate": saved_count / len(results) if results else 0
        }
    
    def get_emails_requiring_review(self, limit: int = 10) -> Dict[str, Any]:
        """
        Get emails that require human review.
        
        Args:
            limit: Maximum number of emails to return
            
        Returns:
            Dict containing emails requiring review
        """
        try:
            emails = self.db_manager.get_emails_by_criteria(
                requires_human_review=True,
                limit=limit
            )
            
            return {
                "success": True,
                "emails": emails,
                "count": len(emails),
                "error_message": None
            }
        except Exception as e:
            logger.error(f"Failed to get emails requiring review: {e}")
            return {
                "success": False,
                "emails": [],
                "count": 0,
                "error_message": str(e)
            }
    
    def provide_feedback(self, email_id: str, feedback_type: str, 
                        original_result: str, corrected_result: str, rating: int) -> Dict[str, Any]:
        """
        Provide feedback for learning improvement.
        
        Args:
            email_id: ID of the email
            feedback_type: Type of feedback (classification, summary, etc.)
            original_result: Original AI result
            corrected_result: Corrected result
            rating: User rating (1-5)
            
        Returns:
            Dict containing feedback submission result
        """
        try:
            success = self.processor.record_user_feedback(
                email_id, feedback_type, original_result, corrected_result, rating
            )
            
            return {
                "success": success,
                "email_id": email_id,
                "feedback_type": feedback_type,
                "error_message": None if success else "Failed to record feedback"
            }
        except Exception as e:
            logger.error(f"Failed to provide feedback for email {email_id}: {e}")
            return {
                "success": False,
                "email_id": email_id,
                "feedback_type": feedback_type,
                "error_message": str(e)
            }
    
    def get_processing_stats(self, days: int = 7) -> Dict[str, Any]:
        """
        Get processing statistics.
        
        Args:
            days: Number of days to look back
            
        Returns:
            Dict containing processing statistics
        """
        try:
            stats = self.processor.get_processing_statistics(days)
            
            return {
                "success": True,
                "stats": stats,
                "period_days": days,
                "error_message": None
            }
        except Exception as e:
            logger.error(f"Failed to get processing stats: {e}")
            return {
                "success": False,
                "stats": {},
                "period_days": days,
                "error_message": str(e)
            }


# Enhanced email fetcher instance
email_fetcher = EnhancedEmailFetcher()


def fetch_latest_emails(count: int = 20, enable_ai: bool = True) -> Dict[str, Any]:
    """
    Fetch latest emails with optional AI processing.
    
    Args:
        count: Number of emails to fetch
        enable_ai: Whether to enable AI processing
        
    Returns:
        Dict containing fetch results
    """
    return email_fetcher.fetch_latest_emails(count, process_with_ai=enable_ai)


def fetch_emails_for_review(limit: int = 10) -> Dict[str, Any]:
    """
    Get emails that require human review.
    
    Args:
        limit: Maximum number of emails to return
        
    Returns:
        Dict containing emails requiring review
    """
    return email_fetcher.get_emails_requiring_review(limit)


def provide_email_feedback(email_id: str, feedback_type: str, 
                          original: str, corrected: str, rating: int) -> Dict[str, Any]:
    """
    Provide feedback for AI improvement.
    
    Args:
        email_id: ID of the email
        feedback_type: Type of feedback
        original: Original AI result
        corrected: Corrected result
        rating: User rating
        
    Returns:
        Dict containing feedback submission result
    """
    return email_fetcher.provide_feedback(email_id, feedback_type, original, corrected, rating)


def show_processing_stats(days: int = 7) -> Dict[str, Any]:
    """
    Get processing statistics.
    
    Args:
        days: Number of days to look back
        
    Returns:
        Dict containing processing statistics
    """
    return email_fetcher.get_processing_stats(days)
