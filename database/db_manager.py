"""
Database manager for email processing system.
"""

import sqlite3
import json
from datetime import datetime
from typing import Dict, List, Optional, Any
from pathlib import Path

from models.email_models import EnhancedEmail, EmailProcessingResult, UserPreferences, LearningFeedback
from utils.logger import get_logger

logger = get_logger(__name__)


class EmailDatabaseManager:
    """Database manager for storing email processing data"""
    
    def __init__(self, db_path: str = "email_processing.db"):
        self.db_path = db_path
        self._initialize_database()
    
    def _initialize_database(self):
        """Initialize database with all required tables"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Enhanced emails table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS emails (
                    id TEXT PRIMARY KEY,
                    sender TEXT NOT NULL,
                    recipients TEXT,  -- JSON array
                    subject TEXT,
                    body TEXT,
                    html_body TEXT,
                    timestamp DATETIME,
                    processing_status TEXT DEFAULT 'pending',
                    processing_timestamp DATETIME,
                    processing_duration REAL,
                    generated_response TEXT,
                    response_confidence REAL DEFAULT 0.0,
                    requires_human_review BOOLEAN DEFAULT FALSE,
                    correction_count INTEGER DEFAULT 0,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Email classifications table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS email_classifications (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    email_id TEXT NOT NULL,
                    category TEXT NOT NULL,
                    urgency TEXT NOT NULL,
                    actionability TEXT NOT NULL,
                    sender_importance TEXT NOT NULL,
                    confidence_score REAL NOT NULL,
                    reasoning TEXT,
                    requires_human_review BOOLEAN DEFAULT FALSE,
                    classification_timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (email_id) REFERENCES emails (id)
                )
            """)
            
            # Email summaries table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS email_summaries (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    email_id TEXT NOT NULL,
                    brief_summary TEXT NOT NULL,
                    key_points TEXT,  -- JSON array
                    action_items TEXT,  -- JSON array
                    deadlines TEXT,  -- JSON array
                    mentioned_people TEXT,  -- JSON array
                    mentioned_dates TEXT,  -- JSON array
                    attachments_summary TEXT,  -- JSON array
                    sentiment TEXT DEFAULT 'neutral',
                    confidence REAL DEFAULT 0.0,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (email_id) REFERENCES emails (id)
                )
            """)
            
            # Email intents table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS email_intents (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    email_id TEXT NOT NULL,
                    primary_intent TEXT NOT NULL,
                    secondary_intents TEXT,  -- JSON array
                    confidence REAL DEFAULT 0.0,
                    requires_response BOOLEAN DEFAULT FALSE,
                    expected_response_time TEXT,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (email_id) REFERENCES emails (id)
                )
            """)
            
            # Thread contexts table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS thread_contexts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    thread_id TEXT NOT NULL,
                    email_count INTEGER DEFAULT 1,
                    participants TEXT,  -- JSON array
                    key_topics TEXT,  -- JSON array
                    conversation_summary TEXT,
                    last_response_date DATETIME,
                    is_ongoing BOOLEAN DEFAULT TRUE,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # User preferences table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS user_preferences (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id TEXT NOT NULL UNIQUE,
                    preferred_response_tone TEXT DEFAULT 'professional',
                    auto_categorization BOOLEAN DEFAULT TRUE,
                    urgency_threshold REAL DEFAULT 0.7,
                    requires_confirmation BOOLEAN DEFAULT FALSE,
                    working_hours TEXT,  -- JSON object
                    signature TEXT,
                    common_responses TEXT,  -- JSON object
                    blocked_senders TEXT,  -- JSON array
                    vip_senders TEXT,  -- JSON array
                    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Processing results table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS processing_results (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    email_id TEXT NOT NULL,
                    success BOOLEAN NOT NULL,
                    error_message TEXT,
                    processing_time REAL,
                    confidence_scores TEXT,  -- JSON object
                    recommendations TEXT,  -- JSON array
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (email_id) REFERENCES emails (id)
                )
            """)
            
            # Create indexes for better performance
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_emails_timestamp ON emails (timestamp)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_emails_processing_status ON emails (processing_status)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_classifications_email_id ON email_classifications (email_id)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_summaries_email_id ON email_summaries (email_id)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_intents_email_id ON email_intents (email_id)")
            
            conn.commit()
            conn.close()
            logger.info("Email database initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize email database: {e}")
            raise
    
    def save_enhanced_email(self, email: EnhancedEmail) -> bool:
        """Save enhanced email with all processing results"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Insert/update main email record
            cursor.execute("""
                INSERT OR REPLACE INTO emails 
                (id, sender, recipients, subject, body, html_body, timestamp,
                 processing_status, processing_timestamp, processing_duration,
                 generated_response, response_confidence, requires_human_review, correction_count)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                email.id,
                email.sender,
                json.dumps(email.recipients),
                email.subject,
                email.body,
                email.html_body,
                email.timestamp.isoformat() if email.timestamp else None,
                email.processing_status,
                email.processing_timestamp.isoformat() if email.processing_timestamp else None,
                email.processing_duration,
                email.generated_response,
                email.response_confidence,
                email.requires_human_review,
                email.correction_count
            ))
            
            # Save classification if exists
            if email.classification:
                cursor.execute("""
                    INSERT OR REPLACE INTO email_classifications
                    (email_id, category, urgency, actionability, sender_importance,
                     confidence_score, reasoning, requires_human_review, classification_timestamp)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    email.id,
                    email.classification.category.value,
                    email.classification.urgency.value,
                    email.classification.actionability.value,
                    email.classification.sender_importance.value,
                    email.classification.confidence_score,
                    email.classification.reasoning,
                    email.classification.requires_human_review,
                    email.classification.classification_timestamp.isoformat()
                ))
            
            # Save summary if exists
            if email.summary:
                action_items_json = json.dumps([{
                    "description": item.description,
                    "assignee": item.assignee,
                    "due_date": item.due_date.isoformat() if item.due_date else None,
                    "priority": item.priority.value,
                    "status": item.status,
                    "confidence": item.confidence
                } for item in email.summary.action_items])
                
                cursor.execute("""
                    INSERT OR REPLACE INTO email_summaries
                    (email_id, brief_summary, key_points, action_items, deadlines,
                     mentioned_people, mentioned_dates, attachments_summary, sentiment, confidence)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    email.id,
                    email.summary.brief_summary,
                    json.dumps(email.summary.key_points),
                    action_items_json,
                    json.dumps(email.summary.deadlines),
                    json.dumps(email.summary.mentioned_people),
                    json.dumps(email.summary.mentioned_dates),
                    json.dumps(email.summary.attachments_summary),
                    email.summary.sentiment,
                    email.summary.confidence
                ))
            
            # Save intent if exists
            if email.intent:
                cursor.execute("""
                    INSERT OR REPLACE INTO email_intents
                    (email_id, primary_intent, secondary_intents, confidence,
                     requires_response, expected_response_time)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    email.id,
                    email.intent.primary_intent,
                    json.dumps(email.intent.secondary_intents),
                    email.intent.confidence,
                    email.intent.requires_response,
                    email.intent.expected_response_time
                ))
            
            # Save thread context if exists
            if email.thread_context:
                cursor.execute("""
                    INSERT OR REPLACE INTO thread_contexts
                    (thread_id, email_count, participants, key_topics,
                     conversation_summary, last_response_date, is_ongoing)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    email.thread_context.thread_id,
                    email.thread_context.email_count,
                    json.dumps(email.thread_context.participants),
                    json.dumps(email.thread_context.key_topics),
                    email.thread_context.conversation_summary,
                    email.thread_context.last_response_date.isoformat() if email.thread_context.last_response_date else None,
                    email.thread_context.is_ongoing
                ))
            
            conn.commit()
            conn.close()
            logger.info(f"Enhanced email {email.id} saved successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to save enhanced email {email.id}: {e}")
            return False
    
    def get_enhanced_email(self, email_id: str) -> Optional[EnhancedEmail]:
        """Retrieve enhanced email with all processing data"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Get main email data
            cursor.execute("SELECT * FROM emails WHERE id = ?", (email_id,))
            email_row = cursor.fetchone()
            
            if not email_row:
                return None
            
            # Parse email data
            email_data = dict(zip([col[0] for col in cursor.description], email_row))
            
            # Get classification
            cursor.execute("SELECT * FROM email_classifications WHERE email_id = ?", (email_id,))
            classification_row = cursor.fetchone()
            
            # Get summary
            cursor.execute("SELECT * FROM email_summaries WHERE email_id = ?", (email_id,))
            summary_row = cursor.fetchone()
            
            # Get intent
            cursor.execute("SELECT * FROM email_intents WHERE email_id = ?", (email_id,))
            intent_row = cursor.fetchone()
            
            # Get thread context
            cursor.execute("SELECT * FROM thread_contexts WHERE thread_id LIKE ?", (f"%{email_id}%",))
            thread_row = cursor.fetchone()
            
            conn.close()
            
            # Construct enhanced email object
            enhanced_email = self._construct_enhanced_email(
                email_data, classification_row, summary_row, intent_row, thread_row
            )
            
            return enhanced_email
            
        except Exception as e:
            logger.error(f"Failed to retrieve enhanced email {email_id}: {e}")
            return None
    
    def save_processing_result(self, result: EmailProcessingResult) -> bool:
        """Save processing result"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT OR REPLACE INTO processing_results
                (email_id, success, error_message, processing_time, confidence_scores, recommendations)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                result.email.id,
                result.success,
                result.error_message,
                result.processing_time,
                json.dumps(result.confidence_scores),
                json.dumps(result.recommendations)
            ))
            
            conn.commit()
            conn.close()
            return True
            
        except Exception as e:
            logger.error(f"Failed to save processing result: {e}")
            return False
    
    def get_emails_by_criteria(
        self,
        processing_status: Optional[str] = None,
        requires_human_review: Optional[bool] = None,
        limit: int = 100
    ) -> List[EnhancedEmail]:
        """Get emails by various criteria"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            query = "SELECT id FROM emails WHERE 1=1"
            params = []
            
            if processing_status:
                query += " AND processing_status = ?"
                params.append(processing_status)
            
            if requires_human_review is not None:
                query += " AND requires_human_review = ?"
                params.append(requires_human_review)
            
            query += " ORDER BY timestamp DESC LIMIT ?"
            params.append(limit)
            
            cursor.execute(query, params)
            email_ids = [row[0] for row in cursor.fetchall()]
            
            conn.close()
            
            # Get full email objects
            emails = []
            for email_id in email_ids:
                email = self.get_enhanced_email(email_id)
                if email:
                    emails.append(email)
            
            return emails
            
        except Exception as e:
            logger.error(f"Failed to get emails by criteria: {e}")
            return []
    
    def save_user_preferences(self, user_id: str, preferences: UserPreferences) -> bool:
        """Save user preferences"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT OR REPLACE INTO user_preferences
                (user_id, preferred_response_tone, auto_categorization, urgency_threshold,
                 requires_confirmation, working_hours, signature, common_responses,
                 blocked_senders, vip_senders, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                user_id,
                preferences.preferred_response_tone,
                preferences.auto_categorization,
                preferences.urgency_threshold,
                preferences.requires_confirmation,
                json.dumps(preferences.working_hours),
                preferences.signature,
                json.dumps(preferences.common_responses),
                json.dumps(preferences.blocked_senders),
                json.dumps(preferences.vip_senders),
                datetime.now().isoformat()
            ))
            
            conn.commit()
            conn.close()
            return True
            
        except Exception as e:
            logger.error(f"Failed to save user preferences: {e}")
            return False
    
    def get_user_preferences(self, user_id: str) -> Optional[UserPreferences]:
        """Get user preferences"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("SELECT * FROM user_preferences WHERE user_id = ?", (user_id,))
            row = cursor.fetchone()
            
            conn.close()
            
            if not row:
                return None
            
            data = dict(zip([col[0] for col in cursor.description], row))
            
            return UserPreferences(
                preferred_response_tone=data["preferred_response_tone"],
                auto_categorization=data["auto_categorization"],
                urgency_threshold=data["urgency_threshold"],
                requires_confirmation=data["requires_confirmation"],
                working_hours=json.loads(data["working_hours"]) if data["working_hours"] else {},
                signature=data["signature"] or "",
                common_responses=json.loads(data["common_responses"]) if data["common_responses"] else {},
                blocked_senders=json.loads(data["blocked_senders"]) if data["blocked_senders"] else [],
                vip_senders=json.loads(data["vip_senders"]) if data["vip_senders"] else []
            )
            
        except Exception as e:
            logger.error(f"Failed to get user preferences: {e}")
            return None
    
    def _construct_enhanced_email(self, email_data: Dict, classification_row, summary_row, intent_row, thread_row) -> EnhancedEmail:
        """Construct enhanced email object from database rows"""
        # This would implement the full construction logic
        # For brevity, returning a simplified version
        from models.email_models import EnhancedEmail
        
        email = EnhancedEmail(
            id=email_data["id"],
            sender=email_data["sender"],
            recipients=json.loads(email_data["recipients"]) if email_data["recipients"] else [],
            subject=email_data["subject"] or "",
            body=email_data["body"] or "",
            html_body=email_data["html_body"],
            timestamp=datetime.fromisoformat(email_data["timestamp"]) if email_data["timestamp"] else None,
            processing_status=email_data["processing_status"],
            processing_timestamp=datetime.fromisoformat(email_data["processing_timestamp"]) if email_data["processing_timestamp"] else None,
            processing_duration=email_data["processing_duration"],
            generated_response=email_data["generated_response"],
            response_confidence=email_data["response_confidence"],
            requires_human_review=email_data["requires_human_review"],
            correction_count=email_data["correction_count"]
        )
        
        # Add classification, summary, intent, thread_context objects here
        # (Implementation details omitted for brevity)
        
        return email



