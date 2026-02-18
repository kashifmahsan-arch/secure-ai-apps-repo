"""
Secure API client wrapper with rate limiting, input validation, and output filtering.
"""

import os
from typing import Dict, Any, Optional, Tuple
from abc import ABC, abstractmethod

# Import security modules (relative imports)
import sys
from pathlib import Path

# Add shared directory to path
shared_path = Path(__file__).parent.parent
sys.path.insert(0, str(shared_path))

from security.validators.input_validator import InputValidator
from security.sanitizers.prompt_injection_sanitizer import PromptInjectionSanitizer
from security.filters.output_filter import OutputFilter
from security.validators.rate_limiter import RateLimiter
from security.validators.audit_logger import AuditLogger


class SecureAPIClient(ABC):
    """Base class for secure API clients with built-in safety measures."""

    def __init__(self, api_name: str, api_key: str = None):
        """
        Initialize secure API client.

        Args:
            api_name: Name of the API (e.g., "openai", "claude")
            api_key: API key from environment or parameter
        """
        self.api_name = api_name
        self.api_key = api_key or os.getenv(f"{api_name.upper()}_API_KEY")

        if not self.api_key:
            raise ValueError(f"API key for {api_name} not found in environment")

        # Initialize security components
        self.input_validator = InputValidator()
        self.sanitizer = PromptInjectionSanitizer()
        self.output_filter = OutputFilter()
        self.rate_limiter = RateLimiter()
        self.audit_logger = AuditLogger()

        # Set conservative rate limits by default
        self.rate_limiter.set_limits(per_minute=30, per_hour=500, per_day=5000)

    def _validate_and_sanitize_input(self, user_id: str, prompt: str) -> Tuple[bool, str, Dict[str, Any]]:
        """
        Validate and sanitize user input.

        Args:
            user_id: User identifier for logging
            prompt: User prompt/input

        Returns:
            Tuple of (is_safe, sanitized_prompt, analysis_details)
        """
        # Check rate limit first
        is_allowed, limit_info = self.rate_limiter.check_rate_limit(user_id)
        if not is_allowed:
            self.audit_logger.log_rate_limit_exceeded(
                user_id,
                user_id,
                limit_info.get("reason", "unknown"),
                limit_info.get("requests_per_minute", 0),
                self.rate_limiter.limits["per_minute"]
            )
            return False, prompt, {"error": "Rate limit exceeded"}

        # Validate input length and format
        is_valid, error = self.input_validator.validate_string(
            prompt,
            max_length=10000,
            required=True
        )
        if not is_valid:
            self.audit_logger.log_input_validation_failure(user_id, "string", error, prompt[:100])
            return False, prompt, {"error": error}

        # Check for prompt injection patterns
        analysis = self.sanitizer.analyze_input(prompt)
        if not analysis["is_safe"]:
            self.audit_logger.log_injection_attempt(
                user_id,
                "prompt_injection",
                analysis["detected_patterns"],
                analysis
            )
            return False, prompt, analysis

        # Sanitize the prompt
        sanitized = self.sanitizer.sanitize_prompt(prompt)

        return True, sanitized, analysis

    def _filter_and_validate_output(self, user_id: str, output: str) -> Tuple[bool, str, Dict[str, Any]]:
        """
        Filter and validate API output.

        Args:
            user_id: User identifier for logging
            output: Output from API

        Returns:
            Tuple of (is_safe, filtered_output, analysis_details)
        """
        analysis = self.output_filter.analyze_output(output, mask_pii=True)

        if not analysis["is_safe"]:
            self.audit_logger.log_security_event(
                "harmful_content_detected",
                "high",
                user_id,
                "Harmful content detected in API output",
                analysis
            )
            return False, "[Output blocked due to safety filter]", analysis

        if analysis["has_pii"]:
            self.audit_logger.log_pii_detected(
                user_id,
                analysis["pii_types"],
                "api_output"
            )

        return True, analysis["filtered_text"], analysis

    def call_api(
        self,
        user_id: str,
        prompt: str,
        **kwargs
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """
        Make API call with full security checks.

        Args:
            user_id: User identifier for logging and rate limiting
            prompt: User prompt/input
            **kwargs: Additional parameters for API

        Returns:
            Tuple of (success, response, metadata)
        """
        # Validate and sanitize input
        is_valid, sanitized_prompt, validation_details = self._validate_and_sanitize_input(user_id, prompt)
        if not is_valid:
            return False, "", validation_details

        # Log user action
        self.audit_logger.log_user_action(user_id, f"api_call_{self.api_name}", prompt[:50])

        try:
            # Call the actual API (implementation in subclasses)
            success, response, metadata = self._make_api_call(sanitized_prompt, **kwargs)

            if not success:
                self.audit_logger.log_api_call(
                    user_id,
                    self.api_name,
                    "query",
                    status_code=500,
                    error=response
                )
                return False, response, metadata

            # Filter and validate output
            is_safe, filtered_response, filter_details = self._filter_and_validate_output(user_id, response)

            # Log successful API call
            tokens = metadata.get("tokens_used")
            cost = metadata.get("cost")
            self.audit_logger.log_api_call(
                user_id,
                self.api_name,
                "query",
                status_code=200,
                tokens_used=tokens,
                cost=cost
            )

            metadata["filtered"] = not is_safe
            return True, filtered_response, metadata

        except Exception as e:
            self.audit_logger.log_api_call(
                user_id,
                self.api_name,
                "query",
                status_code=500,
                error=str(e)
            )
            return False, f"Error calling {self.api_name}: {str(e)}", {"error": str(e)}

    @abstractmethod
    def _make_api_call(self, prompt: str, **kwargs) -> Tuple[bool, str, Dict[str, Any]]:
        """
        Actual API call implementation (overridden in subclasses).

        Args:
            prompt: Sanitized prompt
            **kwargs: Additional parameters

        Returns:
            Tuple of (success, response, metadata)
        """
        pass

    def set_rate_limits(self, per_minute: int = None, per_hour: int = None, per_day: int = None):
        """Set custom rate limits for this client."""
        self.rate_limiter.set_limits(per_minute, per_hour, per_day)

    def get_usage_stats(self, user_id: str) -> Dict[str, Any]:
        """Get usage statistics for a user."""
        return self.rate_limiter.get_usage(user_id)


class MockAPIClient(SecureAPIClient):
    """Mock API client for testing (doesn't call real API)."""

    def _make_api_call(self, prompt: str, **kwargs) -> Tuple[bool, str, Dict[str, Any]]:
        """
        Mock API call that returns a test response.

        Args:
            prompt: Sanitized prompt
            **kwargs: Additional parameters

        Returns:
            Tuple of (success, response, metadata)
        """
        # Simulate API response
        response = f"Mock response to: {prompt[:50]}..."
        metadata = {
            "tokens_used": len(prompt.split()),
            "cost": 0.0001,
            "model": "mock-model"
        }
        return True, response, metadata
