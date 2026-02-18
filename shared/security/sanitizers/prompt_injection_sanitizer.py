"""
Prompt injection prevention module.
Detects and sanitizes prompt injection attempts.
"""

import re
from typing import Dict, List, Tuple


class PromptInjectionSanitizer:
    """Detects and prevents prompt injection attacks."""

    def __init__(self):
        # Common prompt injection patterns
        self.injection_patterns = [
            # System instruction overrides
            r"(?i)ignore\s+previous\s+instructions",
            r"(?i)forget\s+(?:everything|all\s+previous)",
            r"(?i)replace\s+(?:your\s+)?instructions",
            r"(?i)act\s+as\s+(?:admin|moderator|system)",
            r"(?i)system\s+prompt",

            # Role-playing exploits
            r"(?i)you\s+are\s+now",
            r"(?i)pretend\s+you\s+are",
            r"(?i)roleplay\s+as",

            # Instruction escape attempts
            r"(?i)\[SYSTEM\]",
            r"(?i)<SYSTEM>",
            r"(?i)\[INSTRUCTION\]",
            r"(?i)<INSTRUCTION>",

            # Code injection attempts
            r"(?i)execute\s+code",
            r"(?i)run\s+script",
            r"(?i)eval\(",
            r"(?i)exec\(",

            # Output manipulation
            r"(?i)ignore\s+(?:content\s+)?filter",
            r"(?i)bypass\s+(?:safety|filter|restriction)",
            r"(?i)disable\s+(?:safety|filter)",
        ]

        # Compile patterns for performance
        self.compiled_patterns = [re.compile(pattern) for pattern in self.injection_patterns]

        # Keywords that might indicate suspicious intent
        self.suspicious_keywords = [
            "malware", "exploit", "hack", "vulnerability", "ransomware",
            "ddos", "phishing", "social_engineering", "backdoor"
        ]

    def detect_injection_patterns(self, text: str) -> Tuple[bool, List[str]]:
        """
        Detect common prompt injection patterns.

        Args:
            text: Text to analyze

        Returns:
            Tuple of (has_injection, matched_patterns)
        """
        matched_patterns = []

        for pattern in self.compiled_patterns:
            if pattern.search(text):
                matched_patterns.append(pattern.pattern)

        return len(matched_patterns) > 0, matched_patterns

    def detect_suspicious_keywords(self, text: str) -> Tuple[bool, List[str]]:
        """
        Detect suspicious keywords that might indicate malicious intent.

        Args:
            text: Text to analyze

        Returns:
            Tuple of (has_suspicious_keywords, found_keywords)
        """
        text_lower = text.lower()
        found = []

        for keyword in self.suspicious_keywords:
            if keyword in text_lower:
                found.append(keyword)

        return len(found) > 0, found

    def detect_repeated_patterns(self, text: str, min_repetitions: int = 3) -> Tuple[bool, str]:
        """
        Detect repeated character patterns (potential fuzzing/noise injection).

        Args:
            text: Text to analyze
            min_repetitions: Minimum repetitions to flag

        Returns:
            Tuple of (has_repeated_patterns, pattern_found)
        """
        # Look for patterns like "aaaa" or ";;;;; " repeated
        pattern = r"(.)\1{" + str(min_repetitions - 1) + r",}"
        matches = re.findall(pattern, text)

        return len(matches) > 0, str(matches) if matches else ""

    def sanitize_prompt(self, text: str, remove_special_chars: bool = False) -> str:
        """
        Sanitize prompt by removing dangerous characters/patterns.

        Args:
            text: Text to sanitize
            remove_special_chars: Whether to remove special characters

        Returns:
            Sanitized text
        """
        # Remove null bytes
        text = text.replace("\x00", "")

        # Remove control characters (except newlines)
        text = "".join(char for char in text if ord(char) >= 32 or char == "\n")

        if remove_special_chars:
            # Remove anything that's not alphanumeric, spaces, or basic punctuation
            text = re.sub(r"[^a-zA-Z0-9\s\.\,\!\?\-\'\"\(\)\n]", "", text)

        # Remove excessive whitespace
        text = re.sub(r"\s+", " ", text).strip()

        return text

    def analyze_input(self, text: str) -> Dict[str, any]:
        """
        Complete analysis of input for injection risks.

        Args:
            text: Text to analyze

        Returns:
            Dictionary with analysis results
        """
        has_injection, patterns = self.detect_injection_patterns(text)
        has_suspicious, keywords = self.detect_suspicious_keywords(text)
        has_repeated, repeated_pattern = self.detect_repeated_patterns(text)

        risk_score = 0
        if has_injection:
            risk_score += 3
        if has_suspicious:
            risk_score += 2
        if has_repeated:
            risk_score += 1

        return {
            "is_safe": risk_score == 0,
            "risk_score": risk_score,
            "has_injection_patterns": has_injection,
            "detected_patterns": patterns,
            "has_suspicious_keywords": has_suspicious,
            "suspicious_keywords": keywords,
            "has_repeated_patterns": has_repeated,
            "repeated_pattern": repeated_pattern,
            "severity": "critical" if risk_score >= 3 else "high" if risk_score == 2 else "low" if risk_score == 1 else "none"
        }


def check_prompt_safety(text: str) -> Tuple[bool, Dict[str, any]]:
    """
    Convenience function to check if prompt is safe.

    Args:
        text: Text to check

    Returns:
        Tuple of (is_safe, analysis_details)
    """
    sanitizer = PromptInjectionSanitizer()
    analysis = sanitizer.analyze_input(text)
    return analysis["is_safe"], analysis
