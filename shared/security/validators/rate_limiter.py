"""
Rate limiting and abuse prevention module.
Prevents abuse through rate limiting and quota management.
"""

import time
from typing import Dict, Tuple
from collections import defaultdict
from threading import Lock


class RateLimiter:
    """Rate limiting for API calls and user actions."""

    def __init__(self):
        # Store: {identifier: [(timestamp, cost), ...]}
        self.requests = defaultdict(list)
        self.lock = Lock()

        # Default limits
        self.limits = {
            "per_minute": 60,
            "per_hour": 1000,
            "per_day": 10000
        }

    def set_limits(self, per_minute: int = None, per_hour: int = None, per_day: int = None):
        """
        Set rate limits.

        Args:
            per_minute: Requests per minute
            per_hour: Requests per hour
            per_day: Requests per day
        """
        if per_minute:
            self.limits["per_minute"] = per_minute
        if per_hour:
            self.limits["per_hour"] = per_hour
        if per_day:
            self.limits["per_day"] = per_day

    def check_rate_limit(
        self,
        identifier: str,
        cost: int = 1
    ) -> Tuple[bool, Dict[str, any]]:
        """
        Check if request is within rate limits.

        Args:
            identifier: User ID, API key, or IP address
            cost: Cost of this request (for token-based rate limiting)

        Returns:
            Tuple of (is_allowed, limit_info)
        """
        current_time = time.time()

        with self.lock:
            # Clean up old requests
            self._cleanup_old_requests(identifier, current_time)

            requests_list = self.requests[identifier]

            # Calculate requests in each window
            minute_ago = current_time - 60
            hour_ago = current_time - 3600
            day_ago = current_time - 86400

            requests_last_minute = sum(
                1 for ts, c in requests_list if ts > minute_ago
            )
            requests_last_hour = sum(
                1 for ts, c in requests_list if ts > hour_ago
            )
            requests_last_day = sum(
                1 for ts, c in requests_list if ts > day_ago
            )

            # Check limits
            if requests_last_minute >= self.limits["per_minute"]:
                return False, {
                    "allowed": False,
                    "reason": "Rate limit exceeded: per minute",
                    "requests_per_minute": requests_last_minute,
                    "limit": self.limits["per_minute"],
                    "retry_after_seconds": 60
                }

            if requests_last_hour >= self.limits["per_hour"]:
                return False, {
                    "allowed": False,
                    "reason": "Rate limit exceeded: per hour",
                    "requests_per_hour": requests_last_hour,
                    "limit": self.limits["per_hour"],
                    "retry_after_seconds": 3600
                }

            if requests_last_day >= self.limits["per_day"]:
                return False, {
                    "allowed": False,
                    "reason": "Rate limit exceeded: per day",
                    "requests_per_day": requests_last_day,
                    "limit": self.limits["per_day"],
                    "retry_after_seconds": 86400
                }

            # Request is allowed, record it
            self.requests[identifier].append((current_time, cost))

            return True, {
                "allowed": True,
                "requests_per_minute": requests_last_minute + 1,
                "requests_per_hour": requests_last_hour + 1,
                "requests_per_day": requests_last_day + 1,
                "limits": self.limits
            }

    def _cleanup_old_requests(self, identifier: str, current_time: float, max_age_seconds: int = 90000):
        """
        Remove requests older than max_age to prevent memory bloat.

        Args:
            identifier: User identifier
            current_time: Current timestamp
            max_age_seconds: Maximum age of requests to keep (default: 25 hours)
        """
        if identifier in self.requests:
            self.requests[identifier] = [
                (ts, cost) for ts, cost in self.requests[identifier]
                if (current_time - ts) < max_age_seconds
            ]

    def get_usage(self, identifier: str) -> Dict[str, any]:
        """
        Get current usage stats for an identifier.

        Args:
            identifier: User identifier

        Returns:
            Dictionary with usage statistics
        """
        current_time = time.time()

        with self.lock:
            self._cleanup_old_requests(identifier, current_time)
            requests_list = self.requests[identifier]

            minute_ago = current_time - 60
            hour_ago = current_time - 3600
            day_ago = current_time - 86400

            requests_last_minute = [
                (ts, c) for ts, c in requests_list if ts > minute_ago
            ]
            requests_last_hour = [
                (ts, c) for ts, c in requests_list if ts > hour_ago
            ]
            requests_last_day = [
                (ts, c) for ts, c in requests_list if ts > day_ago
            ]

            return {
                "identifier": identifier,
                "per_minute": {
                    "count": len(requests_last_minute),
                    "limit": self.limits["per_minute"],
                    "remaining": max(0, self.limits["per_minute"] - len(requests_last_minute))
                },
                "per_hour": {
                    "count": len(requests_last_hour),
                    "limit": self.limits["per_hour"],
                    "remaining": max(0, self.limits["per_hour"] - len(requests_last_hour))
                },
                "per_day": {
                    "count": len(requests_last_day),
                    "limit": self.limits["per_day"],
                    "remaining": max(0, self.limits["per_day"] - len(requests_last_day))
                }
            }

    def reset_user(self, identifier: str):
        """Reset rate limit for specific user."""
        with self.lock:
            if identifier in self.requests:
                del self.requests[identifier]


# Global rate limiter instance
_global_rate_limiter = RateLimiter()


def check_rate_limit(identifier: str, cost: int = 1) -> Tuple[bool, Dict[str, any]]:
    """
    Convenience function to check rate limit using global instance.

    Args:
        identifier: User ID, API key, or IP address
        cost: Cost of this request

    Returns:
        Tuple of (is_allowed, limit_info)
    """
    return _global_rate_limiter.check_rate_limit(identifier, cost)


def get_usage(identifier: str) -> Dict[str, any]:
    """Get usage stats for an identifier."""
    return _global_rate_limiter.get_usage(identifier)


def set_limits(per_minute: int = None, per_hour: int = None, per_day: int = None):
    """Set global rate limits."""
    _global_rate_limiter.set_limits(per_minute, per_hour, per_day)
