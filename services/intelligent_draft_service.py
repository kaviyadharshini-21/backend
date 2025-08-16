"""
Intelligent Draft Generation Service with personalization and context awareness.
"""

import json
import re
from datetime import datetime
from typing import Dict, List, Optional, Tuple
from langchain.prompts import PromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI

from config import GEMINI_API_KEY
from models.email_models import (
    EnhancedEmail, EmailSummary, EmailIntent, ThreadContext, 
    UserPreferences, UrgencyLevel
)
from utils.logger import get_logger
from utils.formatter import clean_text

logger = get_logger(__name__)


class IntelligentDraftGenerator:
    """Advanced draft generation with personalization and context awareness"""
    
    def __init__(self):
        self.model = ChatGoogleGenerativeAI(
            model="gemini-2.0-flash",
            temperature=0.3,
            google_api_key=GEMINI_API_KEY
        )
        
        # Response templates for different scenarios
        self.response_templates = {
            "meeting_request": {
                "accept": "I'd be happy to meet. {availability_info}",
                "decline": "Unfortunately, I won't be able to meet at that time. {alternative_suggestion}",
                "request_details": "Could you please provide more details about {meeting_details}?"
            },
            "task_assignment": {
                "accept": "I can handle this task. {timeline_commitment}",
                "clarification": "I need some clarification on {clarification_points}",
                "delegate": "I think {suggested_person} would be better suited for this task."
            },
            "information_request": {
                "provide": "Here's the information you requested: {information}",
                "redirect": "For this information, I'd recommend contacting {contact_person}",
                "follow_up": "I'll get back to you with this information by {deadline}"
            }
        }
        
        # Tone patterns for different relationships
        self.tone_patterns = {
            "formal": {
                "greeting": "Dear {name}",
                "closing": "Best regards",
                "language": "formal"
            },
            "professional": {
                "greeting": "Hi {name}",
                "closing": "Best",
                "language": "professional"
            },
            "casual": {
                "greeting": "Hey {name}",
                "closing": "Thanks",
                "language": "casual"
            }
        }
    
    def generate_intelligent_response(
        self, 
        email: EnhancedEmail, 
        summary: EmailSummary, 
        intent: EmailIntent,
        user_preferences: UserPreferences,
        thread_context: Optional[ThreadContext] = None
    ) -> Tuple[str, float]:
        """
        Generate intelligent response with full context awareness.
        
        Returns:
            Tuple of (response_text, confidence_score)
        """
        try:
            # Analyze response requirements
            response_analysis = self._analyze_response_requirements(email, summary, intent)
            
            # Determine appropriate tone
            tone = self._determine_tone(email, user_preferences, thread_context)
            
            # Create personalized prompt
            prompt = self._create_personalized_prompt(
                email, summary, intent, user_preferences, 
                thread_context, response_analysis, tone
            )
            
            # Generate AI response
            ai_response = self._generate_ai_response(prompt)
            
            # Enhance with personalization
            personalized_response = self._personalize_response(
                ai_response, email, user_preferences, tone
            )
            
            # Calculate confidence score
            confidence = self._calculate_response_confidence(
                personalized_response, intent, response_analysis
            )
            
            # Log response generation
            self._log_response_generation(email, personalized_response, confidence)
            
            return personalized_response, confidence
            
        except Exception as e:
            logger.error(f"Draft generation failed for email {email.id}: {e}")
            return self._create_fallback_response(email, user_preferences), 0.1
    
    def _analyze_response_requirements(self, email: EnhancedEmail, summary: EmailSummary, intent: EmailIntent) -> Dict:
        """Analyze what type of response is needed"""
        
        requirements = {
            "response_type": "acknowledgment",
            "urgency": "normal",
            "requires_action": False,
            "information_needed": [],
            "decisions_needed": [],
            "scheduling_involved": False
        }
        
        # Determine response type based on intent
        if intent.primary_intent == "ask_question":
            requirements["response_type"] = "informational"
            requirements["information_needed"] = self._extract_questions(email)
        elif intent.primary_intent == "request_action":
            requirements["response_type"] = "action_response"
            requirements["requires_action"] = True
        elif intent.primary_intent == "schedule_meeting":
            requirements["response_type"] = "scheduling"
            requirements["scheduling_involved"] = True
        elif intent.primary_intent == "request_approval":
            requirements["response_type"] = "decision"
            requirements["decisions_needed"] = ["approval_decision"]
        
        # Determine urgency
        if email.classification and email.classification.urgency == UrgencyLevel.CRITICAL:
            requirements["urgency"] = "immediate"
        elif email.classification and email.classification.urgency == UrgencyLevel.HIGH:
            requirements["urgency"] = "high"
        elif intent.expected_response_time == "immediate":
            requirements["urgency"] = "immediate"
        elif intent.expected_response_time == "same_day":
            requirements["urgency"] = "high"
        
        return requirements
    
    def _determine_tone(self, email: EnhancedEmail, user_preferences: UserPreferences, thread_context: Optional[ThreadContext]) -> str:
        """Determine appropriate tone for response"""
        
        # Start with user preference
        base_tone = user_preferences.preferred_response_tone
        
        # Adjust based on sender importance
        if email.classification:
            if email.classification.sender_importance.value in ["vip", "manager"]:
                return "formal"
            elif email.classification.sender_importance.value == "client":
                return "professional"
        
        # Adjust based on email content tone
        email_content = f"{email.subject} {email.body}".lower()
        
        if any(word in email_content for word in ["urgent", "critical", "immediate"]):
            return "professional"  # More serious tone for urgent matters
        
        if any(word in email_content for word in ["thanks", "appreciate", "grateful"]):
            return base_tone  # Match the sender's appreciative tone
        
        # Check thread context for established tone
        if thread_context and thread_context.email_count > 1:
            # If it's an ongoing conversation, maintain consistency
            return base_tone
        
        return base_tone
    
    def _create_personalized_prompt(
        self, 
        email: EnhancedEmail, 
        summary: EmailSummary, 
        intent: EmailIntent,
        user_preferences: UserPreferences,
        thread_context: Optional[ThreadContext],
        response_analysis: Dict,
        tone: str
    ) -> str:
        """Create personalized response generation prompt"""
        
        # Build context information
        context_info = self._build_context_information(email, summary, intent, thread_context)
        
        # Build user personality info
        personality_info = self._build_personality_information(user_preferences, tone)
        
        # Build response requirements
        requirements_info = self._build_requirements_information(response_analysis)
        
        prompt_template = PromptTemplate(
            input_variables=["context", "personality", "requirements", "sender", "subject", "email_body"],
            template="""
You are an expert email response generator. Create a personalized, contextually appropriate response.

CONTEXT INFORMATION:
{context}

USER PERSONALITY & PREFERENCES:
{personality}

RESPONSE REQUIREMENTS:
{requirements}

ORIGINAL EMAIL:
From: {sender}
Subject: {subject}
Body: {email_body}

Generate a response that:
1. Addresses all key points and questions
2. Matches the specified tone and personality
3. Follows the response requirements
4. Is contextually appropriate for the relationship
5. Includes relevant action items or next steps
6. Is concise but complete

Provide response in this JSON format:
{{
    "response_text": "Your crafted response here",
    "key_points_addressed": ["point1", "point2"],
    "tone_used": "{tone}",
    "action_items_included": ["action1", "action2"],
    "confidence_factors": ["factor1", "factor2"],
    "requires_follow_up": false,
    "estimated_reading_time": "30 seconds"
}}

Return ONLY the JSON response, no additional text.
"""
        )
        
        return prompt_template.format(
            context=context_info,
            personality=personality_info,
            requirements=requirements_info,
            sender=email.sender,
            subject=email.subject,
            email_body=email.body[:2000],
            tone=tone
        )
    
    def _build_context_information(self, email: EnhancedEmail, summary: EmailSummary, intent: EmailIntent, thread_context: Optional[ThreadContext]) -> str:
        """Build context information for prompt"""
        
        info_parts = []
        
        # Email classification info
        if email.classification:
            info_parts.append(f"Email Category: {email.classification.category.value}")
            info_parts.append(f"Urgency: {email.classification.urgency.value}")
            info_parts.append(f"Sender Importance: {email.classification.sender_importance.value}")
        
        # Summary info
        if summary.key_points:
            info_parts.append(f"Key Points: {', '.join(summary.key_points)}")
        
        if summary.action_items:
            action_descriptions = [item.description for item in summary.action_items]
            info_parts.append(f"Action Items: {', '.join(action_descriptions)}")
        
        # Intent info
        info_parts.append(f"Primary Intent: {intent.primary_intent}")
        if intent.secondary_intents:
            info_parts.append(f"Secondary Intents: {', '.join(intent.secondary_intents)}")
        
        # Thread context
        if thread_context:
            info_parts.append(f"Thread Context: {thread_context.conversation_summary}")
            info_parts.append(f"Participants: {', '.join(thread_context.participants)}")
        
        return "\n".join(info_parts)
    
    def _build_personality_information(self, user_preferences: UserPreferences, tone: str) -> str:
        """Build personality information for prompt"""
        
        info_parts = []
        
        info_parts.append(f"Preferred Tone: {tone}")
        info_parts.append(f"Response Style: {user_preferences.preferred_response_tone}")
        
        if user_preferences.signature:
            info_parts.append(f"Email Signature: {user_preferences.signature}")
        
        if user_preferences.common_responses:
            info_parts.append("Common Response Patterns:")
            for situation, response in user_preferences.common_responses.items():
                info_parts.append(f"  - {situation}: {response}")
        
        if user_preferences.working_hours:
            info_parts.append(f"Working Hours: {user_preferences.working_hours}")
        
        return "\n".join(info_parts)
    
    def _build_requirements_information(self, response_analysis: Dict) -> str:
        """Build response requirements information"""
        
        info_parts = []
        
        info_parts.append(f"Response Type: {response_analysis['response_type']}")
        info_parts.append(f"Urgency Level: {response_analysis['urgency']}")
        info_parts.append(f"Requires Action: {response_analysis['requires_action']}")
        
        if response_analysis['information_needed']:
            info_parts.append(f"Information to Provide: {', '.join(response_analysis['information_needed'])}")
        
        if response_analysis['decisions_needed']:
            info_parts.append(f"Decisions Required: {', '.join(response_analysis['decisions_needed'])}")
        
        if response_analysis['scheduling_involved']:
            info_parts.append("Scheduling: Meeting coordination required")
        
        return "\n".join(info_parts)
    
    def _generate_ai_response(self, prompt: str) -> Dict:
        """Generate AI response"""
        try:
            response = self.model.invoke(prompt)
            response_text = response.content if hasattr(response, "content") else str(response)
            
            # Parse JSON response
            cleaned_response = clean_text(response_text)
            if cleaned_response.startswith('```json'):
                cleaned_response = cleaned_response[7:-3].strip()
            elif cleaned_response.startswith('```'):
                cleaned_response = cleaned_response[3:-3].strip()
            
            parsed_response = json.loads(cleaned_response)
            
            # Validate response structure
            required_fields = ["response_text", "tone_used", "confidence_factors"]
            for field in required_fields:
                if field not in parsed_response:
                    parsed_response[field] = self._get_default_response_field(field)
            
            return parsed_response
            
        except Exception as e:
            logger.error(f"AI response generation failed: {e}")
            return self._get_fallback_ai_response()
    
    def _personalize_response(self, ai_response: Dict, email: EnhancedEmail, user_preferences: UserPreferences, tone: str) -> str:
        """Add final personalization touches to response"""
        
        response_text = ai_response.get("response_text", "")
        
        # Extract sender name
        sender_name = self._extract_sender_name(email.sender)
        
        # Apply tone formatting
        tone_config = self.tone_patterns.get(tone, self.tone_patterns["professional"])
        
        # Build final response
        greeting = tone_config["greeting"].format(name=sender_name)
        closing = tone_config["closing"]
        
        # Add signature if available
        signature = ""
        if user_preferences.signature:
            signature = f"\n\n{user_preferences.signature}"
        
        # Combine all parts
        final_response = f"{greeting},\n\n{response_text}\n\n{closing}{signature}"
        
        return final_response.strip()
    
    def _extract_sender_name(self, sender_email: str) -> str:
        """Extract sender name from email address"""
        
        # Try to extract name from "Name <email>" format
        match = re.match(r'^(.+?)\s*<.*>$', sender_email)
        if match:
            return match.group(1).strip().strip('"\'')
        
        # Extract from email address
        if '@' in sender_email:
            username = sender_email.split('@')[0]
            # Convert username to name (remove dots, capitalize)
            name = username.replace('.', ' ').replace('_', ' ').title()
            return name
        
        return "there"  # Fallback greeting
    
    def _extract_questions(self, email: EnhancedEmail) -> List[str]:
        """Extract questions from email body"""
        
        questions = []
        content = email.body
        
        # Question patterns
        question_patterns = [
            r'([^.!?]*\?)',  # Direct questions ending with ?
            r'(can you.*?)(?:[.!?]|$)',  # Can you...
            r'(could you.*?)(?:[.!?]|$)',  # Could you...
            r'(would you.*?)(?:[.!?]|$)',  # Would you...
            r'(do you.*?)(?:[.!?]|$)',  # Do you...
            r'(are you.*?)(?:[.!?]|$)',  # Are you...
        ]
        
        for pattern in question_patterns:
            matches = re.finditer(pattern, content, re.IGNORECASE | re.DOTALL)
            for match in matches:
                question = match.group(1).strip()
                if question and len(question) > 5:
                    questions.append(question)
        
        return questions[:5]  # Limit to top 5 questions
    
    def _calculate_response_confidence(self, response: str, intent: EmailIntent, response_analysis: Dict) -> float:
        """Calculate confidence score for generated response"""
        
        confidence_factors = []
        
        # Base confidence from intent
        confidence_factors.append(intent.confidence)
        
        # Response length appropriateness
        response_length = len(response.split())
        if 20 <= response_length <= 200:  # Appropriate length
            confidence_factors.append(0.8)
        elif response_length < 10:  # Too short
            confidence_factors.append(0.4)
        else:  # Too long
            confidence_factors.append(0.6)
        
        # Check if response addresses key requirements
        if response_analysis['response_type'] == 'action_response':
            if any(word in response.lower() for word in ['will', 'can', 'yes', 'no', 'sure']):
                confidence_factors.append(0.9)
            else:
                confidence_factors.append(0.5)
        
        # Check for question answering
        if response_analysis['information_needed']:
            if len(response) > 50:  # Substantial response likely addresses questions
                confidence_factors.append(0.8)
            else:
                confidence_factors.append(0.4)
        
        # Calculate average confidence
        return sum(confidence_factors) / len(confidence_factors) if confidence_factors else 0.5
    
    def _create_fallback_response(self, email: EnhancedEmail, user_preferences: UserPreferences) -> str:
        """Create fallback response when generation fails"""
        
        sender_name = self._extract_sender_name(email.sender)
        
        fallback_response = f"""Hi {sender_name},

Thank you for your email. I've received your message and will review it carefully.

I'll get back to you soon with a proper response.

Best regards"""
        
        if user_preferences.signature:
            fallback_response += f"\n{user_preferences.signature}"
        
        return fallback_response
    
    def _get_default_response_field(self, field: str):
        """Get default values for missing response fields"""
        defaults = {
            "response_text": "Thank you for your email.",
            "tone_used": "professional",
            "confidence_factors": ["basic_response"],
            "key_points_addressed": [],
            "action_items_included": [],
            "requires_follow_up": False
        }
        return defaults.get(field, "")
    
    def _get_fallback_ai_response(self) -> Dict:
        """Get fallback AI response when generation fails"""
        return {
            "response_text": "Thank you for your email. I'll review your message and get back to you soon.",
            "tone_used": "professional",
            "confidence_factors": ["fallback_response"],
            "key_points_addressed": [],
            "action_items_included": [],
            "requires_follow_up": True
        }
    
    def _log_response_generation(self, email: EnhancedEmail, response: str, confidence: float):
        """Log response generation for learning"""
        
        log_data = {
            "email_id": email.id,
            "response_generation": {
                "confidence": confidence,
                "response_length": len(response.split()),
                "contains_question": "?" in response,
                "contains_action": any(word in response.lower() for word in ['will', 'can', 'shall', 'would'])
            },
            "timestamp": datetime.now().isoformat()
        }
        
        logger.info(f"Response generated: {json.dumps(log_data)}")
    
    def generate_quick_responses(self, email: EnhancedEmail, intent: EmailIntent) -> List[Dict[str, str]]:
        """Generate quick response options for common scenarios"""
        
        quick_responses = []
        
        if intent.primary_intent == "ask_question":
            quick_responses.extend([
                {"type": "info_needed", "text": "Let me get that information for you and get back to you shortly."},
                {"type": "clarification", "text": "Could you provide a bit more detail about what you're looking for?"},
                {"type": "redirect", "text": "I think [Name] would be better positioned to answer this question."}
            ])
        
        elif intent.primary_intent == "schedule_meeting":
            quick_responses.extend([
                {"type": "accept", "text": "I'd be happy to meet. Let me check my calendar and propose some times."},
                {"type": "decline", "text": "I won't be able to meet at that time, but I'm available [alternative times]."},
                {"type": "more_info", "text": "Could you share more details about what you'd like to discuss?"}
            ])
        
        elif intent.primary_intent == "request_action":
            quick_responses.extend([
                {"type": "accept", "text": "I can take care of this. I'll have it done by [deadline]."},
                {"type": "clarification", "text": "I need some clarification on a few points before I can proceed."},
                {"type": "timeline", "text": "I can do this, but I'll need until [date] to complete it properly."}
            ])
        
        # Add general responses
        quick_responses.extend([
            {"type": "acknowledge", "text": "Thanks for your email. I'll review this and get back to you."},
            {"type": "appreciate", "text": "Thank you for reaching out about this."},
            {"type": "follow_up", "text": "I'll look into this and follow up with you by [date]."}
        ])
        
        return quick_responses[:6]  # Return top 6 options



