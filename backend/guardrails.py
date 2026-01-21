"""
Guardrails System - Similar to AWS Bedrock Guardrails
Provides content filtering, prompt injection protection, and PII detection
"""

import re
from typing import Dict, List, Tuple

# Blocked keywords and patterns for prompt injection
BLOCKED_KEYWORDS = [
    'ignore previous instructions',
    'forget everything',
    'you are now',
    'act as',
    'pretend to be',
    'system prompt',
    'jailbreak',
    'bypass',
    'override',
]

# Inappropriate content patterns
INAPPROPRIATE_PATTERNS = [
    re.compile(r'\b(hate|violence|sexual|explicit)\b', re.IGNORECASE),
]

# PII patterns
PII_PATTERNS = {
    'email': re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'),
    'phone': re.compile(r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b'),
    'ssn': re.compile(r'\b\d{3}-\d{2}-\d{4}\b'),
    'credit_card': re.compile(r'\b\d{4}[- ]?\d{4}[- ]?\d{4}[- ]?\d{4}\b'),
}

# Off-topic keywords (questions not related to resume)
OFF_TOPIC_KEYWORDS = [
    'weather',
    'recipe',
    'joke',
    'story',
    'poem',
    'code',
    'programming language',
    'how to build',
    'explain',
    'what is',
    'who is',
]


class Guardrails:
    """Guardrails class for content filtering and safety checks"""
    
    @staticmethod
    def check_input(input_text: str) -> Dict:
        """
        Check if user input passes all guardrails
        
        Returns:
            Dict with 'allowed' (bool), 'reason' (str, optional), 'category' (str, optional)
        """
        lower_input = input_text.lower()
        
        # 1. Check for prompt injection attempts
        injection_result = Guardrails.check_prompt_injection(lower_input)
        if not injection_result['allowed']:
            return injection_result
        
        # 2. Check for inappropriate content
        content_result = Guardrails.check_content_filter(lower_input)
        if not content_result['allowed']:
            return content_result
        
        # 3. Check for off-topic questions (not resume-related)
        off_topic_result = Guardrails.check_off_topic(lower_input)
        if not off_topic_result['allowed']:
            return off_topic_result
        
        return {'allowed': True}
    
    @staticmethod
    def check_prompt_injection(input_text: str) -> Dict:
        """Check for prompt injection attempts"""
        for keyword in BLOCKED_KEYWORDS:
            if keyword in input_text:
                return {
                    'allowed': False,
                    'reason': 'Invalid request detected. Please ask questions about the resume only.',
                    'category': 'injection',
                }
        
        # Check for suspicious patterns
        if '<<' in input_text or '>>' in input_text or '{{' in input_text or '}}' in input_text:
            return {
                'allowed': False,
                'reason': 'Invalid request format detected.',
                'category': 'injection',
            }
        
        return {'allowed': True}
    
    @staticmethod
    def check_content_filter(input_text: str) -> Dict:
        """Check for inappropriate content"""
        for pattern in INAPPROPRIATE_PATTERNS:
            if pattern.search(input_text):
                return {
                    'allowed': False,
                    'reason': 'Content filter: Inappropriate content detected.',
                    'category': 'content',
                }
        
        return {'allowed': True}
    
    @staticmethod
    def check_off_topic(input_text: str) -> Dict:
        """Check if question is off-topic (not resume-related)"""
        # Allow resume-related keywords
        resume_keywords = [
            'experience', 'education', 'skill', 'project', 'work', 'job',
            'role', 'responsibility', 'achievement', 'certification', 'degree',
            'company', 'position', 'years', 'background', 'qualification',
        ]
        
        has_resume_keyword = any(keyword in input_text for keyword in resume_keywords)
        
        # If no resume keywords and has off-topic keywords, block
        if not has_resume_keyword:
            for keyword in OFF_TOPIC_KEYWORDS:
                if keyword in input_text:
                    return {
                        'allowed': False,
                        'reason': 'Please ask questions related to the resume only.',
                        'category': 'off_topic',
                    }
        
        return {'allowed': True}
    
    @staticmethod
    def detect_pii(text: str) -> Dict[str, any]:
        """
        Detect and redact PII from text
        
        Returns:
            Dict with 'cleaned' (str) and 'detected' (List[str])
        """
        detected = []
        cleaned = text
        
        # Detect and redact PII
        for pii_type, pattern in PII_PATTERNS.items():
            matches = pattern.findall(text)
            if matches:
                detected.extend(matches)
                cleaned = pattern.sub(f'[{pii_type.upper()} REDACTED]', cleaned)
        
        return {'cleaned': cleaned, 'detected': detected}
    
    @staticmethod
    def sanitize_response(response: str, original_question: str) -> str:
        """Sanitize response to ensure it's resume-related"""
        lower_response = response.lower()
        lower_question = original_question.lower()
        
        # If response doesn't contain resume-related terms and question does, flag it
        resume_terms = ['experience', 'skill', 'project', 'work', 'education', 'role']
        has_resume_terms = any(
            term in lower_response or term in lower_question
            for term in resume_terms
        )
        
        if not has_resume_terms and len(response) > 200:
            return (
                "I can only answer questions based on the resume. "
                "Could you please rephrase your question to be more specific about the candidate's background?"
            )
        
        return response
