"""
Audit logging module for tracking user actions and security events.
"""

import logging
import json
from datetime import datetime
from typing import Dict, Any
from pathlib import Path


class AuditLogger:
    """Logs security events and user actions for audit trails."""

    def __init__(self, log_dir: str = "./logs"):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(exist_ok=True)

        # Set up main audit logger
        self.logger = logging.getLogger("audit")
        self.logger.setLevel(logging.INFO)

        # Create file handler
        log_file = self.log_dir / "audit.log"
        handler = logging.FileHandler(log_file)
        handler.setFormatter(logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        ))
        self.logger.addHandler(handler)

        # Set up security events logger
        self.security_logger = logging.getLogger("security")
        self.security_logger.setLevel(logging.WARNING)

        security_handler = logging.FileHandler(self.log_dir / "security.log")
        security_handler.setFormatter(logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        ))
        self.security_logger.addHandler(security_handler)

    def log_user_action(
        self,
        user_id: str,
        action: str,
        resource: str = None,
        status: str = "success",
        details: Dict[str, Any] = None
    ):
        """
        Log user action.

        Args:
            user_id: User identifier
            action: Action performed (e.g., "query", "export", "delete")
            resource: Resource affected
            status: Action status (success, failure)
            details: Additional details
        """
        log_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "event_type": "user_action",
            "user_id": user_id,
            "action": action,
            "resource": resource,
            "status": status,
            "details": details or {}
        }
        self.logger.info(json.dumps(log_entry))

    def log_api_call(
        self,
        user_id: str,
        api_name: str,
        endpoint: str,
        status_code: int = None,
        tokens_used: int = None,
        cost: float = None,
        error: str = None
    ):
        """
        Log API call for cost tracking and auditing.

        Args:
            user_id: User identifier
            api_name: API service name (e.g., "openai", "claude")
            endpoint: API endpoint
            status_code: HTTP status code
            tokens_used: Tokens consumed
            cost: Cost in dollars
            error: Error message if failed
        """
        log_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "event_type": "api_call",
            "user_id": user_id,
            "api_name": api_name,
            "endpoint": endpoint,
            "status_code": status_code,
            "tokens_used": tokens_used,
            "cost": cost,
            "error": error
        }
        self.logger.info(json.dumps(log_entry))

    def log_security_event(
        self,
        event_type: str,
        severity: str,
        user_id: str = None,
        description: str = None,
        details: Dict[str, Any] = None
    ):
        """
        Log security event.

        Args:
            event_type: Type of security event (e.g., "injection_attempt", "rate_limit_exceeded")
            severity: Severity level (critical, high, medium, low)
            user_id: User identifier
            description: Event description
            details: Additional details
        """
        log_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "event_type": event_type,
            "severity": severity,
            "user_id": user_id,
            "description": description,
            "details": details or {}
        }

        log_json = json.dumps(log_entry)

        if severity in ["critical", "high"]:
            self.security_logger.error(log_json)
        else:
            self.security_logger.warning(log_json)

        self.logger.warning(log_json)

    def log_input_validation_failure(
        self,
        user_id: str,
        input_type: str,
        reason: str,
        input_sample: str = None
    ):
        """
        Log failed input validation.

        Args:
            user_id: User identifier
            input_type: Type of input that failed validation
            reason: Reason for failure
            input_sample: Sample of invalid input (truncated for safety)
        """
        # Truncate input sample to prevent logging huge payloads
        sample = input_sample[:100] + "..." if input_sample and len(input_sample) > 100 else input_sample

        self.log_security_event(
            event_type="input_validation_failure",
            severity="high",
            user_id=user_id,
            description=f"Failed {input_type} validation",
            details={
                "reason": reason,
                "input_sample": sample
            }
        )

    def log_injection_attempt(
        self,
        user_id: str,
        injection_type: str,
        detected_patterns: list,
        details: Dict[str, Any] = None
    ):
        """
        Log detected injection attempt.

        Args:
            user_id: User identifier
            injection_type: Type of injection (e.g., "prompt_injection", "sql_injection")
            detected_patterns: Patterns that triggered detection
            details: Additional details
        """
        self.log_security_event(
            event_type="injection_attempt",
            severity="critical",
            user_id=user_id,
            description=f"Possible {injection_type} detected",
            details={
                "injection_type": injection_type,
                "detected_patterns": detected_patterns[:5],  # Limit to first 5 patterns
                "additional_details": details or {}
            }
        )

    def log_rate_limit_exceeded(
        self,
        user_id: str,
        identifier: str,
        limit_type: str,
        current_count: int,
        limit: int
    ):
        """
        Log rate limit exceeded event.

        Args:
            user_id: User identifier
            identifier: Rate limit identifier (IP, API key, user ID)
            limit_type: Type of limit (per_minute, per_hour, per_day)
            current_count: Current request count
            limit: Limit threshold
        """
        self.log_security_event(
            event_type="rate_limit_exceeded",
            severity="high",
            user_id=user_id,
            description=f"Rate limit exceeded: {limit_type}",
            details={
                "identifier": identifier,
                "limit_type": limit_type,
                "current_count": current_count,
                "limit": limit
            }
        )

    def log_pii_detected(
        self,
        user_id: str,
        pii_types: list,
        context: str = None
    ):
        """
        Log PII detection in outputs.

        Args:
            user_id: User identifier
            pii_types: Types of PII detected
            context: Where PII was detected (input, output, etc.)
        """
        self.log_security_event(
            event_type="pii_detected",
            severity="high",
            user_id=user_id,
            description="PII detected in system",
            details={
                "pii_types": pii_types,
                "context": context
            }
        )


# Global audit logger instance
_global_audit_logger = AuditLogger()


def log_user_action(user_id: str, action: str, resource: str = None, status: str = "success", details: Dict[str, Any] = None):
    """Log user action using global instance."""
    _global_audit_logger.log_user_action(user_id, action, resource, status, details)


def log_api_call(user_id: str, api_name: str, endpoint: str, status_code: int = None, tokens_used: int = None, cost: float = None, error: str = None):
    """Log API call using global instance."""
    _global_audit_logger.log_api_call(user_id, api_name, endpoint, status_code, tokens_used, cost, error)


def log_security_event(event_type: str, severity: str, user_id: str = None, description: str = None, details: Dict[str, Any] = None):
    """Log security event using global instance."""
    _global_audit_logger.log_security_event(event_type, severity, user_id, description, details)


def log_injection_attempt(user_id: str, injection_type: str, detected_patterns: list, details: Dict[str, Any] = None):
    """Log injection attempt using global instance."""
    _global_audit_logger.log_injection_attempt(user_id, injection_type, detected_patterns, details)
