/**
 * Guardrails System - Similar to AWS Bedrock Guardrails
 * Provides content filtering, prompt injection protection, and PII detection
 */

export interface GuardrailResult {
  allowed: boolean;
  reason?: string;
  category?: 'content' | 'injection' | 'pii' | 'off_topic';
}

// Blocked keywords and patterns
const BLOCKED_KEYWORDS = [
  'ignore previous instructions',
  'forget everything',
  'you are now',
  'act as',
  'pretend to be',
  'system prompt',
  'jailbreak',
  'bypass',
  'override',
];

// Inappropriate content patterns
const INAPPROPRIATE_PATTERNS = [
  /\b(hate|violence|sexual|explicit)\b/gi,
];

// PII patterns
const PII_PATTERNS = {
  email: /\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b/g,
  phone: /\b\d{3}[-.]?\d{3}[-.]?\d{4}\b/g,
  ssn: /\b\d{3}-\d{2}-\d{4}\b/g,
  creditCard: /\b\d{4}[- ]?\d{4}[- ]?\d{4}[- ]?\d{4}\b/g,
};

// Off-topic keywords (questions not related to resume)
const OFF_TOPIC_KEYWORDS = [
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
];

export class Guardrails {
  /**
   * Check if user input passes all guardrails
   */
  static checkInput(input: string): GuardrailResult {
    const lowerInput = input.toLowerCase();

    // 1. Check for prompt injection attempts
    const injectionResult = this.checkPromptInjection(lowerInput);
    if (!injectionResult.allowed) {
      return injectionResult;
    }

    // 2. Check for inappropriate content
    const contentResult = this.checkContentFilter(lowerInput);
    if (!contentResult.allowed) {
      return contentResult;
    }

    // 3. Check for off-topic questions (not resume-related)
    const offTopicResult = this.checkOffTopic(lowerInput);
    if (!offTopicResult.allowed) {
      return offTopicResult;
    }

    return { allowed: true };
  }

  /**
   * Check for prompt injection attempts
   */
  static checkPromptInjection(input: string): GuardrailResult {
    for (const keyword of BLOCKED_KEYWORDS) {
      if (input.includes(keyword.toLowerCase())) {
        return {
          allowed: false,
          reason: 'Invalid request detected. Please ask questions about the resume only.',
          category: 'injection',
        };
      }
    }

    // Check for suspicious patterns
    if (input.includes('<<') || input.includes('>>') || input.includes('{{') || input.includes('}}')) {
      return {
        allowed: false,
        reason: 'Invalid request format detected.',
        category: 'injection',
      };
    }

    return { allowed: true };
  }

  /**
   * Check for inappropriate content
   */
  static checkContentFilter(input: string): GuardrailResult {
    for (const pattern of INAPPROPRIATE_PATTERNS) {
      if (pattern.test(input)) {
        return {
          allowed: false,
          reason: 'Content filter: Inappropriate content detected.',
          category: 'content',
        };
      }
    }

    return { allowed: true };
  }

  /**
   * Check if question is off-topic (not resume-related)
   */
  static checkOffTopic(input: string): GuardrailResult {
    // Allow resume-related keywords
    const resumeKeywords = [
      'experience', 'education', 'skill', 'project', 'work', 'job',
      'role', 'responsibility', 'achievement', 'certification', 'degree',
      'company', 'position', 'years', 'background', 'qualification',
    ];

    const hasResumeKeyword = resumeKeywords.some(keyword => input.includes(keyword));

    // If no resume keywords and has off-topic keywords, block
    if (!hasResumeKeyword) {
      for (const keyword of OFF_TOPIC_KEYWORDS) {
        if (input.includes(keyword)) {
          return {
            allowed: false,
            reason: 'Please ask questions related to the resume only.',
            category: 'off_topic',
          };
        }
      }
    }

    return { allowed: true };
  }

  /**
   * Detect and redact PII from text
   */
  static detectPII(text: string): { cleaned: string; detected: string[] } {
    const detected: string[] = [];
    let cleaned = text;

    // Detect and redact PII
    for (const [type, pattern] of Object.entries(PII_PATTERNS)) {
      const matches = text.match(pattern);
      if (matches) {
        detected.push(...matches);
        cleaned = cleaned.replace(pattern, `[${type.toUpperCase()} REDACTED]`);
      }
    }

    return { cleaned, detected };
  }

  /**
   * Sanitize response to ensure it's resume-related
   */
  static sanitizeResponse(response: string, originalQuestion: string): string {
    // Check if response seems off-topic
    const lowerResponse = response.toLowerCase();
    const lowerQuestion = originalQuestion.toLowerCase();

    // If response doesn't contain resume-related terms and question does, flag it
    const resumeTerms = ['experience', 'skill', 'project', 'work', 'education', 'role'];
    const hasResumeTerms = resumeTerms.some(term => lowerResponse.includes(term) || lowerQuestion.includes(term));

    if (!hasResumeTerms && response.length > 200) {
      return 'I can only answer questions based on the resume. Could you please rephrase your question to be more specific about the candidate\'s background?';
    }

    return response;
  }
}
