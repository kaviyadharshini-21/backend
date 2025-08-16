"""
Enhanced Thread Analysis Service with context extraction and intent analysis.
"""

import json
import re
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from langchain.prompts import PromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI

from config import GEMINI_API_KEY
from models.email_models import (
    EmailSummary, ActionItem, EmailIntent, ThreadContext, 
    EnhancedEmail, UrgencyLevel
)
from utils.logger import get_logger
from utils.formatter import clean_text

logger = get_logger(__name__)


class EnhancedThreadAnalyzer:
    """Advanced email thread analysis with context extraction and intent recognition"""
    
    def __init__(self):
        self.model = ChatGoogleGenerativeAI(
            model="gemini-2.0-flash",
            temperature=0.2,
            google_api_key=GEMINI_API_KEY
        )
        
        # Date patterns for deadline extraction
        self.date_patterns = [
            r'(\d{1,2}[-/]\d{1,2}[-/]\d{2,4})',
            r'(\w+day,?\s+\w+\s+\d{1,2})',
            r'(by|due|before|until)\s+(\w+day|\d+)',
            r'(next|this)\s+(week|month|monday|tuesday|wednesday|thursday|friday)',
            r'(tomorrow|today|yesterday)',
            r'(\d{1,2}:\d{2}\s*(?:am|pm)?)'
        ]
    
    def analyze_email_comprehensive(self, email: EnhancedEmail, thread_context: Optional[ThreadContext] = None) -> Tuple[EmailSummary, EmailIntent]:
        """
        Perform comprehensive email analysis including summarization and intent extraction.
        """
        try:
            # Create analysis prompt
            analysis_prompt = self._create_comprehensive_analysis_prompt(email, thread_context)
            
            # Get AI analysis
            ai_result = self._get_ai_analysis(analysis_prompt)
            
            # Parse AI response
            parsed_result = self._parse_ai_analysis(ai_result)
            
            # Extract action items with rule-based enhancement
            action_items = self._extract_action_items(email, parsed_result)
            
            # Extract deadlines and dates
            deadlines = self._extract_deadlines(email)
            
            # Extract mentioned people
            people = self._extract_mentioned_people(email)
            
            # Analyze intent
            intent = self._analyze_intent(email, parsed_result)
            
            # Create comprehensive summary
            summary = EmailSummary(
                brief_summary=parsed_result.get("brief_summary", ""),
                key_points=parsed_result.get("key_points", []),
                action_items=action_items,
                deadlines=deadlines,
                mentioned_people=people,
                mentioned_dates=self._extract_mentioned_dates(email),
                attachments_summary=self._analyze_attachments(email),
                sentiment=parsed_result.get("sentiment", "neutral"),
                confidence=float(parsed_result.get("confidence", 0.7))
            )
            
            # Log analysis for learning
            self._log_analysis(email, summary, intent)
            
            return summary, intent
            
        except Exception as e:
            logger.error(f"Thread analysis failed for email {email.id}: {e}")
            return self._create_fallback_summary(email), self._create_fallback_intent()
    
    def _create_comprehensive_analysis_prompt(self, email: EnhancedEmail, thread_context: Optional[ThreadContext]) -> str:
        """Create comprehensive analysis prompt"""
        
        context_info = ""
        if thread_context:
            context_info = f"""
Thread Context:
- Participants: {', '.join(thread_context.participants)}
- Email count: {thread_context.email_count}
- Key topics: {', '.join(thread_context.key_topics)}
- Conversation summary: {thread_context.conversation_summary}
"""
        
        prompt_template = PromptTemplate(
            input_variables=["sender", "subject", "body", "context"],
            template="""
You are an expert email analyst. Analyze the following email comprehensively and provide structured analysis in JSON format.

Email Details:
Sender: {sender}
Subject: {subject}
Body: {body}

{context}

Provide analysis in this exact JSON format:
{{
    "brief_summary": "2-3 sentence summary of the email",
    "key_points": ["point1", "point2", "point3"],
    "action_items": [
        {{
            "description": "specific action needed",
            "assignee": "person responsible (if mentioned)",
            "due_date": "extracted deadline (if any)",
            "priority": "critical|high|medium|low",
            "confidence": 0.85
        }}
    ],
    "primary_intent": "inform|request_action|ask_question|schedule_meeting|share_document|make_announcement|request_approval|provide_update",
    "secondary_intents": ["intent1", "intent2"],
    "requires_response": true,
    "expected_response_time": "immediate|same_day|few_days|no_urgency",
    "sentiment": "positive|neutral|negative|urgent|frustrated",
    "confidence": 0.85,
    "key_entities": {{
        "people": ["person1", "person2"],
        "dates": ["date1", "date2"],
        "projects": ["project1", "project2"],
        "documents": ["doc1", "doc2"]
    }},
    "urgency_indicators": ["indicator1", "indicator2"],
    "context_clues": ["clue1", "clue2"]
}}

Analysis Guidelines:
1. Extract ALL action items explicitly or implicitly mentioned
2. Identify PRIMARY and SECONDARY intents clearly
3. Note urgency indicators (deadlines, urgent language, etc.)
4. Extract entities (people, dates, projects, documents mentioned)
5. Assess sentiment and emotional tone
6. Consider thread context if provided
7. Rate confidence based on clarity of indicators

Return ONLY the JSON response, no additional text.
"""
        )
        
        return prompt_template.format(
            sender=email.sender,
            subject=email.subject,
            body=email.body[:3000],  # Increased limit for better analysis
            context=context_info
        )
    
    def _get_ai_analysis(self, prompt: str) -> str:
        """Get analysis from AI model"""
        try:
            response = self.model.invoke(prompt)
            response_text = response.content if hasattr(response, "content") else str(response)
            return clean_text(response_text)
        except Exception as e:
            logger.error(f"AI analysis failed: {e}")
            raise
    
    def _parse_ai_analysis(self, ai_response: str) -> Dict:
        """Parse AI analysis response"""
        try:
            # Clean the response
            cleaned_response = ai_response.strip()
            if cleaned_response.startswith('```json'):
                cleaned_response = cleaned_response[7:-3].strip()
            elif cleaned_response.startswith('```'):
                cleaned_response = cleaned_response[3:-3].strip()
            
            # Parse JSON
            parsed = json.loads(cleaned_response)
            
            # Validate and set defaults
            defaults = {
                "brief_summary": "No summary available",
                "key_points": [],
                "action_items": [],
                "primary_intent": "inform",
                "secondary_intents": [],
                "requires_response": False,
                "sentiment": "neutral",
                "confidence": 0.5,
                "key_entities": {"people": [], "dates": [], "projects": [], "documents": []},
                "urgency_indicators": [],
                "context_clues": []
            }
            
            for key, default_value in defaults.items():
                if key not in parsed:
                    parsed[key] = default_value
            
            return parsed
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse AI analysis JSON: {e}")
            return self._get_fallback_analysis()
    
    def _extract_action_items(self, email: EnhancedEmail, parsed_result: Dict) -> List[ActionItem]:
        """Extract and enhance action items"""
        action_items = []
        
        # Process AI-extracted action items
        ai_items = parsed_result.get("action_items", [])
        for item in ai_items:
            # Parse due date
            due_date = None
            if item.get("due_date"):
                due_date = self._parse_date_string(item["due_date"])
            
            # Map priority
            priority_map = {
                "critical": UrgencyLevel.CRITICAL,
                "high": UrgencyLevel.HIGH,
                "medium": UrgencyLevel.MEDIUM,
                "low": UrgencyLevel.LOW
            }
            priority = priority_map.get(item.get("priority", "medium"), UrgencyLevel.MEDIUM)
            
            action_item = ActionItem(
                description=item.get("description", ""),
                assignee=item.get("assignee"),
                due_date=due_date,
                priority=priority,
                confidence=float(item.get("confidence", 0.7))
            )
            action_items.append(action_item)
        
        # Rule-based action item extraction
        rule_based_items = self._extract_action_items_with_rules(email)
        action_items.extend(rule_based_items)
        
        return action_items
    
    def _extract_action_items_with_rules(self, email: EnhancedEmail) -> List[ActionItem]:
        """Extract action items using rule-based patterns"""
        items = []
        content = f"{email.subject} {email.body}".lower()
        
        # Action patterns
        action_patterns = [
            (r"please (.*?)(?:by|before|until)", "request"),
            (r"need to (.*?)(?:by|before|until|\.|$)", "requirement"),
            (r"action required:?\s*(.*?)(?:\.|$)", "action_required"),
            (r"todo:?\s*(.*?)(?:\.|$)", "todo"),
            (r"assignment:?\s*(.*?)(?:\.|$)", "assignment")
        ]
        
        for pattern, item_type in action_patterns:
            matches = re.finditer(pattern, content, re.IGNORECASE)
            for match in matches:
                description = match.group(1).strip()
                if description and len(description) > 5:  # Filter out very short items
                    items.append(ActionItem(
                        description=f"{item_type.title()}: {description}",
                        priority=UrgencyLevel.MEDIUM,
                        confidence=0.6
                    ))
        
        return items[:5]  # Limit to top 5 rule-based items
    
    def _extract_deadlines(self, email: EnhancedEmail) -> List[Dict]:
        """Extract deadlines and important dates"""
        deadlines = []
        content = f"{email.subject} {email.body}"
        
        # Deadline keywords
        deadline_keywords = ["deadline", "due", "by", "before", "until", "expires"]
        
        for pattern in self.date_patterns:
            matches = re.finditer(pattern, content, re.IGNORECASE)
            for match in matches:
                date_text = match.group(1) if match.group(1) else match.group(0)
                
                # Check if it's near deadline keywords
                context_start = max(0, match.start() - 50)
                context_end = min(len(content), match.end() + 50)
                context = content[context_start:context_end].lower()
                
                is_deadline = any(keyword in context for keyword in deadline_keywords)
                
                deadline_info = {
                    "date_text": date_text,
                    "is_deadline": is_deadline,
                    "context": context.strip(),
                    "confidence": 0.8 if is_deadline else 0.4
                }
                deadlines.append(deadline_info)
        
        return deadlines[:5]  # Limit to top 5
    
    def _extract_mentioned_people(self, email: EnhancedEmail) -> List[str]:
        """Extract mentioned people from email"""
        people = set()
        content = f"{email.subject} {email.body}"
        
        # Name patterns
        name_patterns = [
            r"\b([A-Z][a-z]+\s+[A-Z][a-z]+)\b",  # First Last
            r"@([a-zA-Z0-9._-]+)",  # @mentions
            r"\b([A-Z][a-z]+)\s+will\b",  # Name will...
            r"\b([A-Z][a-z]+)\s+can\b",   # Name can...
            r"\bcc:?\s*([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)",  # CC: Name
        ]
        
        for pattern in name_patterns:
            matches = re.finditer(pattern, content)
            for match in matches:
                name = match.group(1).strip()
                if len(name) > 2 and name not in ["Re", "Fwd", "From", "To"]:
                    people.add(name)
        
        return list(people)[:10]  # Limit to top 10
    
    def _extract_mentioned_dates(self, email: EnhancedEmail) -> List[str]:
        """Extract mentioned dates"""
        dates = []
        content = f"{email.subject} {email.body}"
        
        for pattern in self.date_patterns:
            matches = re.finditer(pattern, content, re.IGNORECASE)
            for match in matches:
                date_text = match.group(1) if match.group(1) else match.group(0)
                if date_text not in dates:
                    dates.append(date_text)
        
        return dates[:5]
    
    def _analyze_attachments(self, email: EnhancedEmail) -> List[str]:
        """Analyze email attachments (placeholder for future implementation)"""
        # This would analyze actual attachments when available
        attachment_summary = []
        
        # Look for attachment mentions in text
        attachment_keywords = ["attached", "attachment", "document", "file", "pdf", "doc", "xlsx"]
        content = email.body.lower()
        
        for keyword in attachment_keywords:
            if keyword in content:
                attachment_summary.append(f"Mentioned: {keyword}")
        
        return attachment_summary[:3]
    
    def _analyze_intent(self, email: EnhancedEmail, parsed_result: Dict) -> EmailIntent:
        """Analyze email intent"""
        
        primary_intent = parsed_result.get("primary_intent", "inform")
        secondary_intents = parsed_result.get("secondary_intents", [])
        requires_response = parsed_result.get("requires_response", False)
        
        # Determine expected response time
        expected_response_time = parsed_result.get("expected_response_time", "no_urgency")
        if "urgent" in email.body.lower() or "asap" in email.body.lower():
            expected_response_time = "immediate"
        elif "today" in email.body.lower():
            expected_response_time = "same_day"
        
        return EmailIntent(
            primary_intent=primary_intent,
            secondary_intents=secondary_intents,
            confidence=float(parsed_result.get("confidence", 0.7)),
            requires_response=requires_response,
            expected_response_time=expected_response_time
        )
    
    def _parse_date_string(self, date_string: str) -> Optional[datetime]:
        """Parse date string to datetime object"""
        if not date_string:
            return None
        
        # Common date formats
        date_formats = [
            "%Y-%m-%d",
            "%m/%d/%Y",
            "%d/%m/%Y",
            "%B %d, %Y",
            "%b %d, %Y",
            "%Y-%m-%d %H:%M",
        ]
        
        for fmt in date_formats:
            try:
                return datetime.strptime(date_string, fmt)
            except ValueError:
                continue
        
        # Handle relative dates
        today = datetime.now()
        if "tomorrow" in date_string.lower():
            return today + timedelta(days=1)
        elif "today" in date_string.lower():
            return today
        elif "next week" in date_string.lower():
            return today + timedelta(weeks=1)
        
        return None
    
    def _create_fallback_summary(self, email: EnhancedEmail) -> EmailSummary:
        """Create fallback summary when analysis fails"""
        return EmailSummary(
            brief_summary=f"Email from {email.sender} regarding: {email.subject}",
            key_points=[],
            action_items=[],
            deadlines=[],
            mentioned_people=[],
            mentioned_dates=[],
            attachments_summary=[],
            sentiment="neutral",
            confidence=0.1
        )
    
    def _create_fallback_intent(self) -> EmailIntent:
        """Create fallback intent when analysis fails"""
        return EmailIntent(
            primary_intent="inform",
            secondary_intents=[],
            confidence=0.1,
            requires_response=False,
            expected_response_time="no_urgency"
        )
    
    def _get_fallback_analysis(self) -> Dict:
        """Get fallback analysis when parsing fails"""
        return {
            "brief_summary": "Failed to analyze email",
            "key_points": [],
            "action_items": [],
            "primary_intent": "inform",
            "secondary_intents": [],
            "requires_response": False,
            "sentiment": "neutral",
            "confidence": 0.1
        }
    
    def _log_analysis(self, email: EnhancedEmail, summary: EmailSummary, intent: EmailIntent):
        """Log analysis results for learning"""
        log_data = {
            "email_id": email.id,
            "analysis": {
                "summary_confidence": summary.confidence,
                "intent_confidence": intent.confidence,
                "action_items_count": len(summary.action_items),
                "key_points_count": len(summary.key_points),
                "primary_intent": intent.primary_intent
            },
            "timestamp": datetime.now().isoformat()
        }
        
        logger.info(f"Email analyzed: {json.dumps(log_data)}")
    
    def analyze_thread_context(self, emails: List[EnhancedEmail]) -> ThreadContext:
        """Analyze thread context from multiple emails"""
        if not emails:
            return ThreadContext(thread_id="", email_count=0)
        
        # Extract participants
        participants = set()
        for email in emails:
            participants.add(email.sender)
            participants.update(email.recipients)
        
        # Extract topics from subjects
        subjects = [email.subject for email in emails]
        key_topics = self._extract_key_topics(subjects)
        
        # Create thread summary
        thread_summary = self._create_thread_summary(emails)
        
        # Determine if thread is ongoing
        latest_email = max(emails, key=lambda e: e.timestamp) if emails else None
        is_ongoing = (
            latest_email and 
            latest_email.timestamp > datetime.now() - timedelta(days=7)
        )
        
        return ThreadContext(
            thread_id=f"thread_{emails[0].id}",
            email_count=len(emails),
            participants=list(participants),
            key_topics=key_topics,
            conversation_summary=thread_summary,
            last_response_date=latest_email.timestamp if latest_email else None,
            is_ongoing=is_ongoing
        )
    
    def _extract_key_topics(self, subjects: List[str]) -> List[str]:
        """Extract key topics from email subjects"""
        # Simple keyword extraction (can be enhanced with NLP)
        all_words = " ".join(subjects).lower()
        
        # Remove common words
        stop_words = {"re:", "fwd:", "the", "and", "or", "but", "in", "on", "at", "to", "for", "of", "with", "by"}
        words = [word.strip(".,!?:;") for word in all_words.split() if word not in stop_words and len(word) > 2]
        
        # Count word frequency
        word_freq = {}
        for word in words:
            word_freq[word] = word_freq.get(word, 0) + 1
        
        # Return top topics
        sorted_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
        return [word for word, freq in sorted_words[:5] if freq > 1]
    
    def _create_thread_summary(self, emails: List[EnhancedEmail]) -> str:
        """Create summary of email thread"""
        if not emails:
            return "Empty thread"
        
        if len(emails) == 1:
            return f"Single email from {emails[0].sender} about {emails[0].subject}"
        
        participants = set(email.sender for email in emails)
        latest_subject = emails[-1].subject
        
        return f"Thread with {len(participants)} participants discussing '{latest_subject}' ({len(emails)} emails)"



