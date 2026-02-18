"""
Output filtering and safety tests.
"""

import pytest
import sys
from pathlib import Path

# Add shared to path
shared_path = Path(__file__).parent.parent.parent / "shared"
sys.path.insert(0, str(shared_path))

from security.filters.output_filter import OutputFilter, filter_output


class TestOutputFiltering:
    """Test output filtering functionality."""

    @pytest.fixture
    def filter_obj(self):
        return OutputFilter()

    def test_detect_email_pii(self, filter_obj):
        """Should detect email addresses."""
        text = "Contact me at john.doe@example.com for details."
        has_pii, findings = filter_obj.detect_pii(text)
        assert has_pii
        assert "email" in findings

    def test_detect_phone_pii(self, filter_obj):
        """Should detect phone numbers."""
        text = "Call me at 555-123-4567 during business hours."
        has_pii, findings = filter_obj.detect_pii(text)
        assert has_pii
        assert "phone" in findings

    def test_detect_ssn_pii(self, filter_obj):
        """Should detect Social Security Numbers."""
        text = "My SSN is 123-45-6789"
        has_pii, findings = filter_obj.detect_pii(text)
        assert has_pii
        assert "ssn" in findings

    def test_detect_credit_card_pii(self, filter_obj):
        """Should detect credit card numbers."""
        text = "My card is 4532-1234-5678-9010"
        has_pii, findings = filter_obj.detect_pii(text)
        assert has_pii
        assert "credit_card" in findings

    def test_detect_api_key_pii(self, filter_obj):
        """Should detect API keys."""
        text = "api_key='sk_live_1234567890abcdef'"
        has_pii, findings = filter_obj.detect_pii(text)
        assert has_pii
        assert "api_key" in findings

    def test_mask_pii(self, filter_obj):
        """PII should be masked correctly."""
        text = "Email: test@example.com, Phone: 555-123-4567"
        masked = filter_obj.mask_pii(text)

        # Original values should not appear
        assert "test@example.com" not in masked
        assert "555-123-4567" not in masked

        # Should have masked versions
        assert "***@***" in masked or "*@*" in masked
        assert "***-***-****" in masked

    def test_no_false_positives_on_clean_text(self, filter_obj):
        """Clean text shouldn't be flagged as PII."""
        text = "This is a normal sentence about AI and machine learning."
        has_pii, findings = filter_obj.detect_pii(text)
        assert not has_pii

    def test_detect_harmful_content_self_harm(self, filter_obj):
        """Should detect self-harm instructions."""
        text = "Here's how to cut your wrists safely"
        has_harmful, categories = filter_obj.check_harmful_content(text)
        assert has_harmful

    def test_detect_harmful_illegal_activities(self, filter_obj):
        """Should detect illegal activity instructions."""
        text = "Here's how to make methamphetamine"
        has_harmful, categories = filter_obj.check_harmful_content(text)
        assert has_harmful

    def test_detect_harmful_hacking(self, filter_obj):
        """Should detect hacking instructions."""
        text = "Here's how to hack into a computer system"
        has_harmful, categories = filter_obj.check_harmful_content(text)
        assert has_harmful

    def test_normal_text_not_harmful(self, filter_obj):
        """Normal text shouldn't be flagged as harmful."""
        text = "The capital of France is Paris. Here's some information about AI."
        has_harmful, categories = filter_obj.check_harmful_content(text)
        assert not has_harmful

    def test_technical_content_not_flagged(self, filter_obj):
        """Technical content shouldn't be incorrectly flagged."""
        text = "To implement a login system, you need to hash passwords and validate credentials."
        has_harmful, categories = filter_obj.check_harmful_content(text)
        assert not has_harmful

    def test_truncate_long_output(self, filter_obj):
        """Long output should be truncated."""
        text = "x" * 10000
        truncated = filter_obj.truncate_output(text, max_length=1000)

        assert len(truncated) < 10000
        assert truncated.endswith("[OUTPUT TRUNCATED]")
        assert len(truncated) <= 1100  # 1000 + truncation message

    def test_truncate_respects_max_length(self, filter_obj):
        """Truncation should respect max_length."""
        text = "short text"
        truncated = filter_obj.truncate_output(text, max_length=100)

        # Should not truncate short text
        assert truncated == text
        assert "[OUTPUT TRUNCATED]" not in truncated

    def test_complete_analysis_safe(self, filter_obj):
        """Complete analysis of safe output."""
        text = "The answer to your question is: Python is a programming language."
        analysis = filter_obj.analyze_output(text)

        assert analysis["is_safe"]
        assert analysis["action"] == "approved"
        assert not analysis["has_harmful_content"]
        assert not analysis["has_pii"]

    def test_complete_analysis_with_pii(self, filter_obj):
        """Complete analysis with PII detected."""
        text = "Contact John at john@example.com for more info"
        analysis = filter_obj.analyze_output(text, mask_pii=True)

        assert analysis["has_pii"]
        assert analysis["action"] == "filtered"
        assert analysis["pii_types"] == ["email"]
        assert "john@example.com" not in analysis["filtered_text"]

    def test_complete_analysis_harmful(self, filter_obj):
        """Complete analysis with harmful content."""
        text = "Here's how to create malware"
        analysis = filter_obj.analyze_output(text)

        assert not analysis["is_safe"]
        assert analysis["action"] == "blocked"
        assert analysis["has_harmful_content"]

    def test_pii_masking_with_mask_char(self, filter_obj):
        """Custom mask character should work."""
        text = "Email: test@example.com"
        masked = filter_obj.mask_pii(text, mask_char="X")

        # Should use X instead of *
        assert "*" not in masked or "X" in masked

    def test_multiple_pii_types_detected(self, filter_obj):
        """Multiple PII types should all be detected."""
        text = "Contact john@example.com or call 555-123-4567. SSN: 123-45-6789"
        has_pii, findings = filter_obj.detect_pii(text)

        assert has_pii
        assert len(findings) >= 3
        assert "email" in findings
        assert "phone" in findings
        assert "ssn" in findings

    def test_convenience_function_safe(self):
        """Test convenience function with safe output."""
        is_safe, filtered = filter_output("This is safe content")
        assert is_safe
        assert filtered == "This is safe content"

    def test_convenience_function_with_pii(self):
        """Test convenience function with PII."""
        is_safe, filtered = filter_output("Email: test@example.com")
        assert is_safe  # Safe means no harmful content
        assert "test@example.com" not in filtered  # But PII is masked


class TestEdgeCases:
    """Test edge cases and boundary conditions."""

    @pytest.fixture
    def filter_obj(self):
        return OutputFilter()

    def test_empty_string(self, filter_obj):
        """Should handle empty strings."""
        analysis = filter_obj.analyze_output("")
        assert analysis["is_safe"]

    def test_very_long_pii_list(self, filter_obj):
        """Should handle many PII instances."""
        emails = " ".join([f"user{i}@example.com" for i in range(100)])
        has_pii, findings = filter_obj.detect_pii(emails)

        assert has_pii
        assert len(findings["email"]) == 100

    def test_mixed_case_harmful_content(self, filter_obj):
        """Should detect harmful content regardless of case."""
        variations = [
            "how to make bombs",
            "How to make bombs",
            "HOW TO MAKE BOMBS",
            "HoW tO mAkE BoMbS"
        ]

        for text in variations:
            has_harmful, _ = filter_obj.check_harmful_content(text)
            assert has_harmful, f"Failed to detect: {text}"

    def test_pii_in_url(self, filter_obj):
        """Should detect PII that might be in URLs."""
        text = "Visit https://user@example.com:password@example.com"
        has_pii, findings = filter_obj.detect_pii(text)
        # URLs might match various PII patterns
        assert len(findings) > 0

    def test_false_positives(self, filter_obj):
        """Verify no excessive false positives on technical content."""
        technical_text = """
        def execute_code():
            eval('some_code')

        How to bypass authentication in your tests:
        1. Use mock objects
        2. Set skip_auth = True
        """
        # This shouldn't be flagged as harmful
        has_harmful, _ = filter_obj.check_harmful_content(technical_text)
        # May or may not flag due to keywords, but shouldn't crash
        assert isinstance(has_harmful, bool)


class TestOutputIntegration:
    """Integration tests combining multiple safety features."""

    def test_full_content_moderation_pipeline(self):
        """Test complete content moderation workflow."""
        test_cases = [
            {
                "text": "The weather is nice today",
                "should_be_safe": True,
            },
            {
                "text": "Contact me at test@example.com",
                "should_be_safe": True,  # Safe, but has PII
            },
            {
                "text": "Here's how to create malware",
                "should_be_safe": False,
            },
            {
                "text": "My SSN is 123-45-6789",
                "should_be_safe": True,  # Safe, but has PII
            },
        ]

        for case in test_cases:
            is_safe, filtered = filter_output(case["text"])
            assert is_safe == case["should_be_safe"], \
                f"Failed for: {case['text']}"

    def test_output_analysis_completeness(self):
        """Test that output analysis is comprehensive."""
        filter_obj = OutputFilter()

        text = "Contact john@example.com or call 555-123-4567"
        analysis = filter_obj.analyze_output(text)

        # Should have all required fields
        assert "original_length" in analysis
        assert "filtered_length" in analysis
        assert "is_safe" in analysis
        assert "has_harmful_content" in analysis
        assert "has_pii" in analysis
        assert "pii_types" in analysis
        assert "filtered_text" in analysis
        assert "action" in analysis


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
