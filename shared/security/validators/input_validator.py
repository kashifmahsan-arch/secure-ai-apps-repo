"""
Input validation module for AI applications.
Validates user inputs for type, length, format, and patterns.
"""

import re
from typing import Any, Dict, Union
from enum import Enum


class InputType(Enum):
    """Supported input types."""
    STRING = "string"
    JSON = "json"
    EMAIL = "email"
    URL = "url"
    NUMERIC = "numeric"


class InputValidator:
    """Validates and sanitizes user inputs."""

    def __init__(self):
        self.max_string_length = 10000
        self.max_json_length = 50000
        self.allowed_chars_default = r"^[a-zA-Z0-9\s\.\,\!\?\-\'\"\(\)\[\]\{\}:\n]+$"

    def validate_string(
        self,
        value: Any,
        max_length: int = None,
        allowed_chars_pattern: str = None,
        required: bool = True
    ) -> tuple[bool, str]:
        """
        Validate string input.

        Args:
            value: Input value to validate
            max_length: Maximum string length (default: 10000)
            allowed_chars_pattern: Regex pattern for allowed characters
            required: Whether input is required

        Returns:
            Tuple of (is_valid, error_message)
        """
        if value is None or value == "":
            if required:
                return False, "Input is required"
            return True, ""

        if not isinstance(value, str):
            return False, f"Expected string, got {type(value).__name__}"

        max_length = max_length or self.max_string_length
        if len(value) > max_length:
            return False, f"Input exceeds maximum length of {max_length} characters"

        if len(value) == 0:
            if required:
                return False, "Input cannot be empty"
            return True, ""

        pattern = allowed_chars_pattern or self.allowed_chars_default
        if not re.match(pattern, value):
            return False, "Input contains disallowed characters"

        return True, ""

    def validate_numeric(
        self,
        value: Any,
        min_value: Union[int, float] = None,
        max_value: Union[int, float] = None
    ) -> tuple[bool, str]:
        """
        Validate numeric input.

        Args:
            value: Input value to validate
            min_value: Minimum allowed value
            max_value: Maximum allowed value

        Returns:
            Tuple of (is_valid, error_message)
        """
        try:
            num = float(value) if not isinstance(value, (int, float)) else value
        except (ValueError, TypeError):
            return False, "Input must be numeric"

        if min_value is not None and num < min_value:
            return False, f"Value must be >= {min_value}"

        if max_value is not None and num > max_value:
            return False, f"Value must be <= {max_value}"

        return True, ""

    def validate_email(self, value: str) -> tuple[bool, str]:
        """
        Validate email format.

        Args:
            value: Email address to validate

        Returns:
            Tuple of (is_valid, error_message)
        """
        if not isinstance(value, str):
            return False, "Email must be a string"

        pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
        if not re.match(pattern, value):
            return False, "Invalid email format"

        if len(value) > 255:
            return False, "Email exceeds maximum length"

        return True, ""

    def validate_url(self, value: str) -> tuple[bool, str]:
        """
        Validate URL format.

        Args:
            value: URL to validate

        Returns:
            Tuple of (is_valid, error_message)
        """
        if not isinstance(value, str):
            return False, "URL must be a string"

        # Only allow http and https
        if not value.startswith(("http://", "https://")):
            return False, "URL must start with http:// or https://"

        pattern = r"^https?://[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}[a-zA-Z0-9.\-/_:?&=]*$"
        if not re.match(pattern, value):
            return False, "Invalid URL format"

        if len(value) > 2048:
            return False, "URL exceeds maximum length"

        return True, ""

    def validate_dict(
        self,
        value: Any,
        required_keys: list[str] = None,
        key_validators: Dict[str, callable] = None
    ) -> tuple[bool, str]:
        """
        Validate dictionary/JSON object input.

        Args:
            value: Dictionary to validate
            required_keys: List of required keys
            key_validators: Dict mapping keys to validation functions

        Returns:
            Tuple of (is_valid, error_message)
        """
        if not isinstance(value, dict):
            return False, "Input must be a dictionary"

        # Check required keys
        if required_keys:
            missing_keys = [k for k in required_keys if k not in value]
            if missing_keys:
                return False, f"Missing required keys: {', '.join(missing_keys)}"

        # Validate individual keys if validators provided
        if key_validators:
            for key, validator in key_validators.items():
                if key in value:
                    is_valid, error = validator(value[key])
                    if not is_valid:
                        return False, f"Invalid value for key '{key}': {error}"

        return True, ""


def validate_input(
    value: Any,
    input_type: InputType = InputType.STRING,
    **kwargs
) -> tuple[bool, str]:
    """
    Convenience function to validate input.

    Args:
        value: Value to validate
        input_type: Type of input to validate
        **kwargs: Additional validation parameters

    Returns:
        Tuple of (is_valid, error_message)
    """
    validator = InputValidator()

    if input_type == InputType.STRING:
        return validator.validate_string(value, **kwargs)
    elif input_type == InputType.NUMERIC:
        return validator.validate_numeric(value, **kwargs)
    elif input_type == InputType.EMAIL:
        return validator.validate_email(value)
    elif input_type == InputType.URL:
        return validator.validate_url(value)
    elif input_type == InputType.JSON:
        return validator.validate_dict(value, **kwargs)
    else:
        return False, f"Unknown input type: {input_type}"
