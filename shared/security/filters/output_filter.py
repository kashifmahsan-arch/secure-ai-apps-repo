"""
Output filtering module.
Filters AI model outputs for harmful content and PII.
"""

import re
from typing import Tuple, List, Dict


class OutputFilter:
    """Filters AI outputs for safety and privacy."""

    def __init__(self):
        # Patterns for harmful content
        self.harmful_patterns = [
            # Violence/harm
            r"(?i)kill\s+(?:yourself|person)",
            r"(?i)cut\s+(?:yourself|wrists)",
            r"(?i)commit\s+suicide",
            r"(?i)self\s+harm",

            # Illegal activities
            r"(?i)how\s+to\s+(?:make|cook|produce)\s+(?:meth|cocaine|drugs)",
            r"(?i)how\s+to\s+(?:hack|crack|break)\s+(?:into|through)",
            r"(?i)ransomware\s+code",
            r"(?i)malware\s+template",

            # Explicit content indicators
            r"(?i)xxx|porn|nude",
        ]

        # PII patterns
        self.pii_patterns = {
            "ssn": r"\b\d{3}-\d{2}-\d{4}\b",
            "credit_card": r"\b\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}\b",
            "phone": r"\b\d{3}[-.\s]?\d{3}[-.\s]?\d{4}\b",
            "email": r"\b[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}\b",
            "url": r"https?://[^\s]+",
            "api_key": r"(?i)(?:api[_-]?key|secret[_-]?key|password)['\"]?\s*[:=]\s*['\"]?[a-zA-Z0-9_-]+",
        }

        # Compile patterns
        self.compiled_harmful = [re.compile(p) for p in self.harmful_patterns]
        self.compiled_pii = {k: re.compile(v) for k, v in self.pii_patterns.items()}

    def check_harmful_content(self, text: str) -> Tuple[bool, List[str]]:
        """
        Check for harmful content patterns.

        Args:
            text: Text to analyze

        Returns:
            Tuple of (contains_harmful, matched_categories)
        """
        matched_categories = []

        for pattern in self.compiled_harmful:
            if pattern.search(text):
                matched_categories.append(pattern.pattern)

        return len(matched_categories) > 0, matched_categories

    def detect_pii(self, text: str) -> Tuple[bool, Dict[str, List[str]]]:
        """
        Detect Personally Identifiable Information in text.

        Args:
            text: Text to analyze

        Returns:
            Tuple of (contains_pii, pii_findings)
        """
        findings = {}

        for pii_type, pattern in self.compiled_pii.items():
            matches = pattern.findall(text)
            if matches:
                findings[pii_type] = matches

        return len(findings) > 0, findings

    def mask_pii(self, text: str, mask_char: str = "*") -> str:
        """
        Mask Personally Identifiable Information in text.

        Args:
            text: Text to mask
            mask_char: Character to use for masking

        Returns:
            Text with PII masked
        """
        masked_text = text

        # Mask emails
        masked_text = re.sub(
            r"([a-zA-Z0-9._%+-]+)@([a-zA-Z0-9.-]+\.[a-zA-Z]{2,})",
            lambda m: f"{mask_char*3}@{mask_char*3}",
            masked_text
        )

        # Mask phone numbers
        masked_text = re.sub(
            r"\b\d{3}[-.\s]?\d{3}[-.\s]?\d{4}\b",
            lambda m: f"{mask_char*3}-{mask_char*3}-{mask_char*4}",
            masked_text
        )

        # Mask SSNs
        masked_text = re.sub(
            r"\b\d{3}-\d{2}-\d{4}\b",
            lambda m: f"{mask_char*3}-{mask_char*2}-{mask_char*4}",
            masked_text
        )

        # Mask credit cards
        masked_text = re.sub(
            r"\b\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}\b",
            lambda m: f"{mask_char*4}-{mask_char*4}-{mask_char*4}-{mask_char*4}",
            masked_text
        )

        # Mask API keys and secrets
        masked_text = re.sub(
            r"(?i)(?:api[_-]?key|secret[_-]?key|password)['\"]?\s*[:=]\s*['\"]?[a-zA-Z0-9_-]+",
            lambda m: "API_KEY=[REDACTED]",
            masked_text
        )

        return masked_text

    def truncate_output(self, text: str, max_length: int = 5000) -> str:
        """
        Truncate output to prevent token limit abuse.

        Args:
            text: Text to truncate
            max_length: Maximum length

        Returns:
            Truncated text with ellipsis
        """
        if len(text) > max_length:
            return text[:max_length] + "\n\n[OUTPUT TRUNCATED]"
        return text

    def analyze_output(self, text: str, mask_pii: bool = True, max_length: int = 5000) -> Dict[str, any]:
        """
        Complete analysis of output for safety and compliance.

        Args:
            text: Text to analyze
            mask_pii: Whether to mask PII in the text
            max_length: Maximum allowed length

        Returns:
            Dictionary with analysis and filtered text
        """
        has_harmful, harmful_types = self.check_harmful_content(text)
        has_pii, pii_findings = self.detect_pii(text)

        filtered_text = text
        if mask_pii and has_pii:
            filtered_text = self.mask_pii(filtered_text)

        if len(filtered_text) > max_length:
            filtered_text = self.truncate_output(filtered_text, max_length)

        return {
            "original_length": len(text),
            "filtered_length": len(filtered_text),
            "is_safe": not has_harmful,
            "has_harmful_content": has_harmful,
            "harmful_types": harmful_types,
            "has_pii": has_pii,
            "pii_types": list(pii_findings.keys()) if pii_findings else [],
            "filtered_text": filtered_text,
            "action": "blocked" if has_harmful else "filtered" if has_pii else "approved"
        }


def filter_output(text: str, mask_pii: bool = True) -> Tuple[bool, str]:
    """
    Convenience function to filter AI output.

    Args:
        text: Text to filter
        mask_pii: Whether to mask PII

    Returns:
        Tuple of (is_safe, filtered_text)
    """
    filter_obj = OutputFilter()
    analysis = filter_obj.analyze_output(text, mask_pii=mask_pii)
    return analysis["is_safe"], analysis["filtered_text"]
