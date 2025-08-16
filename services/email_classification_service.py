"""
Enhanced Email Classification Service with confidence scoring and explainable reasoning.
"""

import json
import re
from datetime import datetime
from typing import Dict, List, Optional, Tuple
from langchain.prompts import PromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI
import google.generativeai as genai

from config import GEMINI_API_KEY
from models.email_models import (
    EmailClassification, UrgencyLevel, EmailCategory, 
    ActionType, SenderImportance, EnhancedEmail
)
from utils.logger import get_logger
from utils.formatter import clean_text

logger = get_logger(__name__)


class EnhancedEmailClassifier:
    """Advanced email classification with multi-dimensional analysis"""
    
    def __init__(self):
        self.model = ChatGoogleGenerativeAI(
            model="gemini-2.0-flash",
            temperature=0.1,
            google_api_key=GEMINI_API_KEY
        )
        
        # Classification thresholds
        self.confidence_threshold = 0.7
        self.human_review_threshold = 0.5
        
        # VIP patterns (can be configured per user)
        self.vip_domains = ["@company.com", "@board.company.com"]
        self.vip_keywords = ["CEO", "CTO", "Director", "Manager", "VP"]
        
    def classify_email(self, email: EnhancedEmail) -> EmailClassification:
        """
        Perform comprehensive email classification with confidence scoring.
        """
        try:
            # Prepare classification prompt
            classification_prompt = self._create_classification_prompt(email)
            
            # Get AI classification
            ai_result = self._get_ai_classification(classification_prompt)
            
            # Parse AI response
            parsed_result = self._parse_ai_classification(ai_result)
            
            # Enhance with rule-based logic
            enhanced_result = self._enhance_with_rules(email, parsed_result)
            
            # Calculate final confidence and determine human review need
            final_classification = self._finalize_classification(enhanced_result)
            
            # Log classification for learning
            self._log_classification(email, final_classification)
            
            return final_classification
            
        except Exception as e:
            logger.error(f"Classification failed for email {email.id}: {e}")
            return self._create_fallback_classification(email)
    
    def _create_classification_prompt(self, email: EnhancedEmail) -> str:
        """Create comprehensive classification prompt"""
        
        prompt_template = PromptTemplate(
            input_variables=["sender", "subject", "body", "timestamp"],
            template="""
You are an expert email classifier. Analyze the following email and provide a comprehensive classification in JSON format.

Email Details:
Sender: {sender}
Subject: {subject}
Body: {body}
Timestamp: {timestamp}

Provide classification in this exact JSON format:
{{
    "category": "meeting_request|task_assignment|information_sharing|question|announcement|invoice_billing|support_request|spam|newsletter|other",
    "urgency": "critical|high|medium|low",
    "actionability": "respond|schedule_meeting|complete_task|review_document|approve_request|provide_information|no_action",
    "confidence_score": 0.85,
    "reasoning": "Detailed explanation of why this classification was chosen, including specific phrases or indicators that led to this decision",
    "key_indicators": ["phrase1", "phrase2", "phrase3"],
    "requires_response": true,
    "estimated_response_time": "within 24 hours",
    "sentiment": "positive|neutral|negative|urgent",
    "technical_complexity": "low|medium|high"
}}

Analysis Guidelines:
1. URGENCY: Critical (immediate action), High (same day), Medium (few days), Low (when convenient)
2. CATEGORY: Choose the most specific category that fits
3. ACTIONABILITY: What specific action is required
4. CONFIDENCE: Rate your confidence 0.0-1.0 based on clarity of indicators
5. REASONING: Explain your decision with specific evidence from the email
6. Consider sender patterns, subject line keywords, body content, and urgency indicators

Return ONLY the JSON response, no additional text.
"""
        )
        
        return prompt_template.format(
            sender=email.sender,
            subject=email.subject,
            body=email.body[:2000],  # Limit for API efficiency
            timestamp=email.timestamp.isoformat() if email.timestamp else "unknown"
        )
    
    def _get_ai_classification(self, prompt: str) -> str:
        """Get classification from AI model"""
        try:
            response = self.model.invoke(prompt)
            response_text = response.content if hasattr(response, "content") else str(response)
            return clean_text(response_text)
        except Exception as e:
            logger.error(f"AI classification failed: {e}")
            raise
    
    def _parse_ai_classification(self, ai_response: str) -> Dict:
        """Parse AI classification response"""
        try:
            # Clean the response
            cleaned_response = ai_response.strip()
            if cleaned_response.startswith('```json'):
                cleaned_response = cleaned_response[7:-3].strip()
            elif cleaned_response.startswith('```'):
                cleaned_response = cleaned_response[3:-3].strip()
            
            # Parse JSON
            parsed = json.loads(cleaned_response)
            
            # Validate required fields
            required_fields = ["category", "urgency", "actionability", "confidence_score", "reasoning"]
            for field in required_fields:
                if field not in parsed:
                    parsed[field] = self._get_default_value(field)
            
            return parsed
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse AI classification JSON: {e}")
            return self._get_fallback_parsed_result()
    
    def _enhance_with_rules(self, email: EnhancedEmail, parsed_result: Dict) -> Dict:
        """Enhance AI classification with rule-based logic"""
        
        # Sender importance analysis
        sender_importance = self._analyze_sender_importance(email.sender)
        parsed_result["sender_importance"] = sender_importance.value
        
        # Urgency boost for VIP senders
        if sender_importance in [SenderImportance.VIP, SenderImportance.MANAGER]:
            if parsed_result["urgency"] == "medium":
                parsed_result["urgency"] = "high"
                parsed_result["reasoning"] += f" [Auto-elevated due to VIP sender: {email.sender}]"
        
        # Spam detection patterns
        spam_indicators = self._check_spam_patterns(email)
        if spam_indicators:
            parsed_result["category"] = "spam"
            parsed_result["urgency"] = "low"
            parsed_result["actionability"] = "no_action"
            parsed_result["reasoning"] += f" [Spam indicators: {', '.join(spam_indicators)}]"
            parsed_result["confidence_score"] = max(parsed_result["confidence_score"], 0.9)
        
        # Meeting request detection
        meeting_keywords = ["meeting", "call", "zoom", "teams", "conference", "appointment", "schedule"]
        if any(keyword in email.subject.lower() or keyword in email.body.lower() for keyword in meeting_keywords):
            if "meeting" not in parsed_result["category"]:
                parsed_result["category"] = "meeting_request"
                parsed_result["actionability"] = "schedule_meeting"
        
        # Deadline detection
        deadline_patterns = [
            r"by (\w+day|\d+)",
            r"due (\w+day|\d+)",
            r"deadline",
            r"urgent",
            r"asap",
            r"immediately"
        ]
        
        for pattern in deadline_patterns:
            if re.search(pattern, email.body.lower()):
                if parsed_result["urgency"] in ["low", "medium"]:
                    parsed_result["urgency"] = "high"
                    parsed_result["reasoning"] += f" [Deadline keyword detected: {pattern}]"
                break
        
        return parsed_result
    
    def _analyze_sender_importance(self, sender: str) -> SenderImportance:
        """Analyze sender importance based on email address and patterns"""
        
        sender_lower = sender.lower()
        
        # Check VIP domains
        for domain in self.vip_domains:
            if domain in sender_lower:
                return SenderImportance.VIP
        
        # Check VIP keywords in sender name/email
        for keyword in self.vip_keywords:
            if keyword.lower() in sender_lower:
                return SenderImportance.MANAGER
        
        # Check for client patterns
        client_patterns = ["@client", "customer", "support"]
        if any(pattern in sender_lower for pattern in client_patterns):
            return SenderImportance.CLIENT
        
        # Check for vendor patterns
        vendor_patterns = ["@vendor", "billing", "invoice", "payment"]
        if any(pattern in sender_lower for pattern in vendor_patterns):
            return SenderImportance.VENDOR
        
        # Default to colleague for known domains, unknown otherwise
        if "@" in sender and any(domain in sender_lower for domain in [".com", ".org", ".net"]):
            return SenderImportance.COLLEAGUE
        
        return SenderImportance.UNKNOWN
    
    def _check_spam_patterns(self, email: EnhancedEmail) -> List[str]:
        """Check for spam indicators"""
        indicators = []
        
        content = f"{email.subject} {email.body}".lower()
        
        spam_patterns = [
            (r"(win|won).{0,20}(money|prize|lottery)", "lottery/prize spam"),
            (r"(urgent|immediate).{0,20}(transfer|payment)", "urgent payment scam"),
            (r"(click here|act now)", "suspicious call-to-action"),
            (r"\$\d+.*guaranteed", "money guarantee"),
            (r"(free|offer).{0,20}(limited time)", "limited time offer"),
            (r"(viagra|pharmacy|pills)", "pharmaceutical spam"),
            (r"work from home.{0,20}money", "work from home scam")
        ]
        
        for pattern, description in spam_patterns:
            if re.search(pattern, content):
                indicators.append(description)
        
        return indicators
    
    def _finalize_classification(self, enhanced_result: Dict) -> EmailClassification:
        """Create final classification object with confidence assessment"""
        
        try:
            # Map string values to enums
            category = EmailCategory(enhanced_result.get("category", "other"))
            urgency = UrgencyLevel(enhanced_result.get("urgency", "medium"))
            actionability = ActionType(enhanced_result.get("actionability", "no_action"))
            sender_importance = SenderImportance(enhanced_result.get("sender_importance", "unknown"))
            
            confidence_score = float(enhanced_result.get("confidence_score", 0.5))
            reasoning = enhanced_result.get("reasoning", "Automated classification")
            
            # Determine if human review is needed
            requires_human_review = (
                confidence_score < self.human_review_threshold or
                urgency == UrgencyLevel.CRITICAL or
                category == EmailCategory.SPAM and confidence_score < 0.9
            )
            
            return EmailClassification(
                category=category,
                urgency=urgency,
                actionability=actionability,
                sender_importance=sender_importance,
                confidence_score=confidence_score,
                reasoning=reasoning,
                requires_human_review=requires_human_review,
                classification_timestamp=datetime.now()
            )
            
        except ValueError as e:
            logger.error(f"Invalid enum value in classification: {e}")
            return self._create_fallback_classification()
    
    def _create_fallback_classification(self, email: Optional[EnhancedEmail] = None) -> EmailClassification:
        """Create fallback classification when processing fails"""
        return EmailClassification(
            category=EmailCategory.OTHER,
            urgency=UrgencyLevel.MEDIUM,
            actionability=ActionType.NO_ACTION,
            sender_importance=SenderImportance.UNKNOWN,
            confidence_score=0.1,
            reasoning="Fallback classification due to processing error",
            requires_human_review=True
        )
    
    def _get_default_value(self, field: str):
        """Get default values for missing fields"""
        defaults = {
            "category": "other",
            "urgency": "medium",
            "actionability": "no_action",
            "confidence_score": 0.5,
            "reasoning": "Default classification"
        }
        return defaults.get(field, "unknown")
    
    def _get_fallback_parsed_result(self) -> Dict:
        """Get fallback parsed result when JSON parsing fails"""
        return {
            "category": "other",
            "urgency": "medium",
            "actionability": "no_action",
            "confidence_score": 0.1,
            "reasoning": "Failed to parse AI response",
            "sender_importance": "unknown"
        }
    
    def _log_classification(self, email: EnhancedEmail, classification: EmailClassification):
        """Log classification results for learning and improvement"""
        log_data = {
            "email_id": email.id,
            "sender": email.sender,
            "subject": email.subject[:100],
            "classification": {
                "category": classification.category.value,
                "urgency": classification.urgency.value,
                "confidence": classification.confidence_score,
                "reasoning": classification.reasoning
            },
            "timestamp": datetime.now().isoformat()
        }
        
        logger.info(f"Email classified: {json.dumps(log_data)}")
    
    def batch_classify(self, emails: List[EnhancedEmail]) -> List[EmailClassification]:
        """Classify multiple emails efficiently"""
        results = []
        
        for email in emails:
            try:
                classification = self.classify_email(email)
                results.append(classification)
            except Exception as e:
                logger.error(f"Batch classification failed for email {email.id}: {e}")
                results.append(self._create_fallback_classification(email))
        
        return results



