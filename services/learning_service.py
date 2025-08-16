"""
Learning and Adaptation Engine for email processing improvement.
"""

import json
import sqlite3
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple, Any
from pathlib import Path
from collections import defaultdict

from models.email_models import (
    LearningFeedback, UserPreferences, EnhancedEmail, 
    EmailClassification, EmailSummary
)
from utils.logger import get_logger

logger = get_logger(__name__)


class LearningEngine:
    """Learning and adaptation engine for continuous improvement"""
    
    def __init__(self, db_path: str = "learning_data.db"):
        self.db_path = db_path
        self.min_feedback_count = 5  # Minimum feedback needed for pattern recognition
        self.confidence_threshold = 0.1  # Minimum confidence improvement threshold
        self._initialize_database()
    
    def _initialize_database(self):
        """Initialize SQLite database for learning data"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Feedback table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS feedback (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    email_id TEXT NOT NULL,
                    feedback_type TEXT NOT NULL,
                    original_result TEXT,
                    corrected_result TEXT,
                    user_rating INTEGER,
                    feedback_text TEXT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    processed BOOLEAN DEFAULT FALSE
                )
            """)
            
            # Classification patterns table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS classification_patterns (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    pattern_type TEXT NOT NULL,
                    pattern_value TEXT NOT NULL,
                    expected_classification TEXT NOT NULL,
                    confidence REAL DEFAULT 0.0,
                    usage_count INTEGER DEFAULT 1,
                    last_updated DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # User preferences evolution table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS preference_evolution (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id TEXT NOT NULL,
                    preference_type TEXT NOT NULL,
                    old_value TEXT,
                    new_value TEXT,
                    change_reason TEXT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Performance metrics table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS performance_metrics (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    metric_type TEXT NOT NULL,
                    metric_value REAL NOT NULL,
                    email_count INTEGER,
                    date DATE NOT NULL,
                    UNIQUE(metric_type, date)
                )
            """)
            
            conn.commit()
            conn.close()
            logger.info("Learning database initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize learning database: {e}")
    
    def record_feedback(self, feedback: LearningFeedback) -> bool:
        """Record user feedback for learning"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT INTO feedback 
                (email_id, feedback_type, original_result, corrected_result, 
                 user_rating, feedback_text, timestamp)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                feedback.email_id,
                feedback.feedback_type,
                feedback.original_result,
                feedback.corrected_result,
                feedback.user_rating,
                feedback.feedback_text,
                feedback.timestamp.isoformat()
            ))
            
            conn.commit()
            conn.close()
            
            # Trigger learning process for new feedback
            self._process_new_feedback(feedback)
            
            logger.info(f"Feedback recorded for email {feedback.email_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to record feedback: {e}")
            return False
    
    def _process_new_feedback(self, feedback: LearningFeedback):
        """Process new feedback to update learning patterns"""
        
        if feedback.feedback_type == "classification":
            self._learn_classification_patterns(feedback)
        elif feedback.feedback_type == "summary":
            self._learn_summarization_patterns(feedback)
        elif feedback.feedback_type == "response":
            self._learn_response_patterns(feedback)
    
    def _learn_classification_patterns(self, feedback: LearningFeedback):
        """Learn from classification feedback"""
        try:
            # Extract patterns from the feedback
            patterns = self._extract_classification_patterns(
                feedback.email_id, 
                feedback.corrected_result
            )
            
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            for pattern_type, pattern_value in patterns:
                # Check if pattern exists
                cursor.execute("""
                    SELECT id, confidence, usage_count 
                    FROM classification_patterns 
                    WHERE pattern_type = ? AND pattern_value = ? AND expected_classification = ?
                """, (pattern_type, pattern_value, feedback.corrected_result))
                
                existing = cursor.fetchone()
                
                if existing:
                    # Update existing pattern
                    pattern_id, current_confidence, usage_count = existing
                    new_confidence = min(1.0, current_confidence + 0.1)
                    new_usage_count = usage_count + 1
                    
                    cursor.execute("""
                        UPDATE classification_patterns 
                        SET confidence = ?, usage_count = ?, last_updated = ?
                        WHERE id = ?
                    """, (new_confidence, new_usage_count, datetime.now().isoformat(), pattern_id))
                    
                else:
                    # Create new pattern
                    cursor.execute("""
                        INSERT INTO classification_patterns 
                        (pattern_type, pattern_value, expected_classification, confidence)
                        VALUES (?, ?, ?, ?)
                    """, (pattern_type, pattern_value, feedback.corrected_result, 0.6))
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            logger.error(f"Failed to learn classification patterns: {e}")
    
    def _extract_classification_patterns(self, email_id: str, correct_classification: str) -> List[Tuple[str, str]]:
        """Extract patterns from email that led to correct classification"""
        patterns = []
        
        # This is a simplified version - in practice, you'd extract actual email content
        # and identify key patterns that should lead to the correct classification
        
        # Example patterns (these would be extracted from actual email content):
        patterns.extend([
            ("subject_keyword", "meeting"),
            ("sender_domain", "@company.com"),
            ("urgency_keyword", "urgent"),
            ("body_length", "short"),  # < 100 words
            ("question_count", "multiple"),  # > 2 questions
        ])
        
        return patterns
    
    def _learn_summarization_patterns(self, feedback: LearningFeedback):
        """Learn from summarization feedback"""
        # Analyze what makes a good summary based on user corrections
        try:
            summary_quality_factors = self._analyze_summary_quality(
                feedback.original_result,
                feedback.corrected_result,
                feedback.user_rating
            )
            
            # Store learning insights
            self._store_summarization_insights(summary_quality_factors)
            
        except Exception as e:
            logger.error(f"Failed to learn summarization patterns: {e}")
    
    def _learn_response_patterns(self, feedback: LearningFeedback):
        """Learn from response generation feedback"""
        try:
            response_patterns = self._analyze_response_quality(
                feedback.original_result,
                feedback.corrected_result,
                feedback.user_rating
            )
            
            # Store response learning insights
            self._store_response_insights(response_patterns)
            
        except Exception as e:
            logger.error(f"Failed to learn response patterns: {e}")
    
    def get_classification_suggestions(self, email_content: Dict) -> Dict[str, float]:
        """Get classification suggestions based on learned patterns"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            suggestions = defaultdict(float)
            
            # Extract patterns from current email
            current_patterns = self._extract_email_patterns(email_content)
            
            for pattern_type, pattern_value in current_patterns:
                cursor.execute("""
                    SELECT expected_classification, confidence, usage_count
                    FROM classification_patterns
                    WHERE pattern_type = ? AND pattern_value = ?
                    AND confidence > 0.5
                """, (pattern_type, pattern_value))
                
                matches = cursor.fetchall()
                for classification, confidence, usage_count in matches:
                    # Weight by confidence and usage count
                    weighted_score = confidence * min(1.0, usage_count / 10.0)
                    suggestions[classification] += weighted_score
            
            conn.close()
            
            # Normalize scores
            if suggestions:
                max_score = max(suggestions.values())
                suggestions = {k: v/max_score for k, v in suggestions.items()}
            
            return dict(suggestions)
            
        except Exception as e:
            logger.error(f"Failed to get classification suggestions: {e}")
            return {}
    
    def _extract_email_patterns(self, email_content: Dict) -> List[Tuple[str, str]]:
        """Extract patterns from email content for matching"""
        patterns = []
        
        subject = email_content.get("subject", "").lower()
        body = email_content.get("body", "").lower()
        sender = email_content.get("sender", "").lower()
        
        # Subject patterns
        subject_keywords = ["meeting", "urgent", "fwd", "re:", "action", "request"]
        for keyword in subject_keywords:
            if keyword in subject:
                patterns.append(("subject_keyword", keyword))
        
        # Sender patterns
        if "@" in sender:
            domain = sender.split("@")[1] if "@" in sender else ""
            patterns.append(("sender_domain", domain))
        
        # Body patterns
        if len(body) < 100:
            patterns.append(("body_length", "short"))
        elif len(body) > 500:
            patterns.append(("body_length", "long"))
        else:
            patterns.append(("body_length", "medium"))
        
        # Question patterns
        question_count = body.count("?")
        if question_count > 2:
            patterns.append(("question_count", "multiple"))
        elif question_count == 1:
            patterns.append(("question_count", "single"))
        
        # Urgency patterns
        urgency_keywords = ["urgent", "asap", "immediately", "deadline"]
        for keyword in urgency_keywords:
            if keyword in body or keyword in subject:
                patterns.append(("urgency_keyword", keyword))
        
        return patterns
    
    def adapt_user_preferences(self, user_id: str, current_preferences: UserPreferences, feedback_data: List[LearningFeedback]) -> UserPreferences:
        """Adapt user preferences based on feedback patterns"""
        
        try:
            updated_preferences = UserPreferences(
                preferred_response_tone=current_preferences.preferred_response_tone,
                auto_categorization=current_preferences.auto_categorization,
                urgency_threshold=current_preferences.urgency_threshold,
                requires_confirmation=current_preferences.requires_confirmation,
                working_hours=current_preferences.working_hours.copy(),
                signature=current_preferences.signature,
                common_responses=current_preferences.common_responses.copy(),
                blocked_senders=current_preferences.blocked_senders.copy(),
                vip_senders=current_preferences.vip_senders.copy()
            )
            
            # Analyze feedback to adapt preferences
            tone_feedback = [f for f in feedback_data if f.feedback_type == "response"]
            classification_feedback = [f for f in feedback_data if f.feedback_type == "classification"]
            
            # Adapt response tone based on feedback
            if tone_feedback:
                tone_preferences = self._analyze_tone_preferences(tone_feedback)
                if tone_preferences:
                    updated_preferences.preferred_response_tone = tone_preferences
            
            # Adapt urgency threshold based on classification feedback
            if classification_feedback:
                new_threshold = self._calculate_optimal_urgency_threshold(classification_feedback)
                if new_threshold and abs(new_threshold - current_preferences.urgency_threshold) > 0.1:
                    updated_preferences.urgency_threshold = new_threshold
            
            # Record preference changes
            self._record_preference_changes(user_id, current_preferences, updated_preferences)
            
            return updated_preferences
            
        except Exception as e:
            logger.error(f"Failed to adapt user preferences: {e}")
            return current_preferences
    
    def _analyze_tone_preferences(self, tone_feedback: List[LearningFeedback]) -> Optional[str]:
        """Analyze preferred tone from feedback"""
        
        tone_scores = defaultdict(list)
        
        for feedback in tone_feedback:
            if feedback.user_rating >= 4:  # Good rating
                # Analyze the corrected response for tone indicators
                if "formal" in feedback.corrected_result.lower() or "dear" in feedback.corrected_result.lower():
                    tone_scores["formal"].append(feedback.user_rating)
                elif "hi " in feedback.corrected_result.lower() or "thanks" in feedback.corrected_result.lower():
                    tone_scores["professional"].append(feedback.user_rating)
                elif "hey" in feedback.corrected_result.lower():
                    tone_scores["casual"].append(feedback.user_rating)
        
        # Calculate average scores
        tone_averages = {tone: sum(scores)/len(scores) for tone, scores in tone_scores.items() if scores}
        
        if tone_averages:
            return max(tone_averages, key=tone_averages.get)
        
        return None
    
    def _calculate_optimal_urgency_threshold(self, classification_feedback: List[LearningFeedback]) -> Optional[float]:
        """Calculate optimal urgency threshold based on feedback"""
        
        # Analyze over-classifications and under-classifications
        over_classifications = [f for f in classification_feedback 
                              if "urgent" in f.original_result and "urgent" not in f.corrected_result]
        under_classifications = [f for f in classification_feedback 
                               if "urgent" not in f.original_result and "urgent" in f.corrected_result]
        
        if len(over_classifications) > len(under_classifications):
            # Too many false positives - increase threshold
            return min(0.9, 0.7 + 0.1)
        elif len(under_classifications) > len(over_classifications):
            # Too many false negatives - decrease threshold
            return max(0.3, 0.7 - 0.1)
        
        return None
    
    def _record_preference_changes(self, user_id: str, old_prefs: UserPreferences, new_prefs: UserPreferences):
        """Record preference changes for tracking"""
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            changes = []
            
            if old_prefs.preferred_response_tone != new_prefs.preferred_response_tone:
                changes.append(("tone", old_prefs.preferred_response_tone, new_prefs.preferred_response_tone))
            
            if old_prefs.urgency_threshold != new_prefs.urgency_threshold:
                changes.append(("urgency_threshold", str(old_prefs.urgency_threshold), str(new_prefs.urgency_threshold)))
            
            for change_type, old_value, new_value in changes:
                cursor.execute("""
                    INSERT INTO preference_evolution 
                    (user_id, preference_type, old_value, new_value, change_reason)
                    VALUES (?, ?, ?, ?, ?)
                """, (user_id, change_type, old_value, new_value, "learning_adaptation"))
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            logger.error(f"Failed to record preference changes: {e}")
    
    def generate_performance_report(self, days: int = 30) -> Dict[str, Any]:
        """Generate performance report for the last N days"""
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            end_date = datetime.now()
            start_date = end_date - timedelta(days=days)
            
            # Get feedback statistics
            cursor.execute("""
                SELECT feedback_type, AVG(user_rating), COUNT(*)
                FROM feedback
                WHERE timestamp >= ?
                GROUP BY feedback_type
            """, (start_date.isoformat(),))
            
            feedback_stats = {row[0]: {"avg_rating": row[1], "count": row[2]} 
                            for row in cursor.fetchall()}
            
            # Get performance metrics
            cursor.execute("""
                SELECT metric_type, AVG(metric_value), COUNT(*)
                FROM performance_metrics
                WHERE date >= ?
                GROUP BY metric_type
            """, (start_date.date(),))
            
            performance_stats = {row[0]: {"avg_value": row[1], "count": row[2]} 
                               for row in cursor.fetchall()}
            
            # Get learning progress
            cursor.execute("""
                SELECT COUNT(*) FROM classification_patterns
                WHERE last_updated >= ?
            """, (start_date.isoformat(),))
            
            new_patterns = cursor.fetchone()[0]
            
            conn.close()
            
            report = {
                "period": f"{days} days",
                "feedback_statistics": feedback_stats,
                "performance_metrics": performance_stats,
                "learning_progress": {
                    "new_patterns_learned": new_patterns,
                    "total_feedback_processed": sum(stats["count"] for stats in feedback_stats.values())
                },
                "recommendations": self._generate_recommendations(feedback_stats, performance_stats)
            }
            
            return report
            
        except Exception as e:
            logger.error(f"Failed to generate performance report: {e}")
            return {"error": str(e)}
    
    def _generate_recommendations(self, feedback_stats: Dict, performance_stats: Dict) -> List[str]:
        """Generate recommendations based on performance analysis"""
        
        recommendations = []
        
        # Check classification performance
        if "classification" in feedback_stats:
            avg_rating = feedback_stats["classification"]["avg_rating"]
            if avg_rating < 3.0:
                recommendations.append("Consider adjusting classification patterns - low user satisfaction")
        
        # Check response quality
        if "response" in feedback_stats:
            avg_rating = feedback_stats["response"]["avg_rating"]
            if avg_rating < 3.5:
                recommendations.append("Response generation needs improvement - consider updating templates")
        
        # Check confidence levels
        if "confidence" in performance_stats:
            avg_confidence = performance_stats["confidence"]["avg_value"]
            if avg_confidence < 0.6:
                recommendations.append("Overall confidence is low - more training data needed")
        
        if not recommendations:
            recommendations.append("System is performing well - continue monitoring")
        
        return recommendations
    
    def _analyze_summary_quality(self, original: str, corrected: str, rating: int) -> Dict:
        """Analyze what makes a good summary"""
        return {
            "length_preference": len(corrected.split()) - len(original.split()),
            "detail_level": "high" if rating >= 4 else "low",
            "key_improvements": self._extract_improvements(original, corrected)
        }
    
    def _analyze_response_quality(self, original: str, corrected: str, rating: int) -> Dict:
        """Analyze what makes a good response"""
        return {
            "tone_preference": self._detect_tone_changes(original, corrected),
            "length_preference": len(corrected.split()) - len(original.split()),
            "quality_rating": rating,
            "improvements": self._extract_improvements(original, corrected)
        }
    
    def _extract_improvements(self, original: str, corrected: str) -> List[str]:
        """Extract key improvements made in corrections"""
        improvements = []
        
        if len(corrected) > len(original) * 1.2:
            improvements.append("added_detail")
        elif len(corrected) < len(original) * 0.8:
            improvements.append("removed_verbosity")
        
        if "please" in corrected.lower() and "please" not in original.lower():
            improvements.append("added_politeness")
        
        if "?" in corrected and "?" not in original:
            improvements.append("added_questions")
        
        return improvements
    
    def _detect_tone_changes(self, original: str, corrected: str) -> str:
        """Detect tone changes in corrections"""
        
        if "dear" in corrected.lower() and "dear" not in original.lower():
            return "more_formal"
        elif "hi" in corrected.lower() and "dear" in original.lower():
            return "less_formal"
        elif "thanks" in corrected.lower() and "thanks" not in original.lower():
            return "more_appreciative"
        
        return "no_change"
    
    def _store_summarization_insights(self, insights: Dict):
        """Store summarization learning insights"""
        # Implementation for storing summarization insights
        pass
    
    def _store_response_insights(self, insights: Dict):
        """Store response generation insights"""
        # Implementation for storing response insights
        pass



