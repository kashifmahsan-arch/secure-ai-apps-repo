"""
Rate limiting and abuse prevention tests.
"""

import pytest
import time
import sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

# Add shared to path
shared_path = Path(__file__).parent.parent.parent / "shared"
sys.path.insert(0, str(shared_path))

from security.validators.rate_limiter import RateLimiter, check_rate_limit, set_limits


class TestRateLimiting:
    """Test rate limiting functionality."""

    @pytest.fixture
    def limiter(self):
        """Create fresh rate limiter for each test."""
        limiter = RateLimiter()
        limiter.set_limits(per_minute=5, per_hour=20, per_day=100)
        return limiter

    def test_under_limit_allowed(self, limiter):
        """Requests under limit should be allowed."""
        for i in range(3):
            is_allowed, info = limiter.check_rate_limit("user1")
            assert is_allowed
            assert info["allowed"]

    def test_exceed_per_minute_limit(self, limiter):
        """Exceeding per-minute limit should be blocked."""
        # Make 5 requests (at limit)
        for i in range(5):
            is_allowed, info = limiter.check_rate_limit("user1")
            assert is_allowed

        # 6th request should be blocked
        is_allowed, info = limiter.check_rate_limit("user1")
        assert not is_allowed
        assert "per minute" in info["reason"]
        assert info["retry_after_seconds"] == 60

    def test_exceed_per_hour_limit(self, limiter):
        """Exceeding per-hour limit should be blocked."""
        user = "user2"

        # Make 20 requests over multiple "minutes" (by using different times)
        for batch in range(4):
            for i in range(5):
                # Simulate time passing by using different users for different hours
                is_allowed, _ = limiter.check_rate_limit(f"{user}_batch{batch}_req{i}")
                assert is_allowed

        # Now with same user, make requests in hour window
        # Create a new limiter to test properly
        limiter2 = RateLimiter()
        limiter2.set_limits(per_minute=100, per_hour=5, per_day=100)

        for i in range(5):
            is_allowed, _ = limiter2.check_rate_limit("user_hour")
            assert is_allowed

        # 6th should be blocked
        is_allowed, info = limiter2.check_rate_limit("user_hour")
        assert not is_allowed
        assert "per hour" in info["reason"]

    def test_get_usage_stats(self, limiter):
        """Usage stats should be accurate."""
        user = "user3"

        # Make some requests
        for i in range(3):
            limiter.check_rate_limit(user)

        # Check usage
        usage = limiter.get_usage(user)
        assert usage["per_minute"]["count"] == 3
        assert usage["per_minute"]["remaining"] == 2
        assert usage["per_hour"]["count"] == 3
        assert usage["per_day"]["count"] == 3

    def test_limit_applies_per_user(self, limiter):
        """Limits should be per-user."""
        # User 1 makes 5 requests
        for i in range(5):
            is_allowed, _ = limiter.check_rate_limit("user_a")
            assert is_allowed

        # User 1 should be blocked on 6th
        is_allowed, _ = limiter.check_rate_limit("user_a")
        assert not is_allowed

        # User 2 should still have requests available
        is_allowed, _ = limiter.check_rate_limit("user_b")
        assert is_allowed

    def test_reset_user(self, limiter):
        """Reset should allow new requests for user."""
        user = "user_reset"

        # Exhaust limit
        for i in range(5):
            limiter.check_rate_limit(user)

        is_allowed, _ = limiter.check_rate_limit(user)
        assert not is_allowed

        # Reset user
        limiter.reset_user(user)

        # Should be allowed again
        is_allowed, info = limiter.check_rate_limit(user)
        assert is_allowed
        assert info["requests_per_minute"] == 1

    def test_concurrent_requests(self, limiter):
        """Multiple concurrent requests should be handled correctly."""
        user = "concurrent_user"

        # Make 50 concurrent requests against limit of 5
        with ThreadPoolExecutor(max_workers=10) as executor:
            futures = [
                executor.submit(limiter.check_rate_limit, user)
                for _ in range(50)
            ]

            allowed_count = 0
            blocked_count = 0

            for future in as_completed(futures):
                is_allowed, _ = future.result()
                if is_allowed:
                    allowed_count += 1
                else:
                    blocked_count += 1

        # Should allow up to 5 per minute
        assert allowed_count <= 5
        assert blocked_count >= 45

    def test_minute_window_rollover(self, limiter):
        """Requests should reset window properly."""
        user = "window_user"

        # Make requests up to limit
        for i in range(5):
            is_allowed, _ = limiter.check_rate_limit(user)
            assert is_allowed

        # Should be blocked
        is_allowed, _ = limiter.check_rate_limit(user)
        assert not is_allowed

        # Simulate time passing (in real scenario)
        # Clear the user's old requests to simulate new window
        limiter.requests[user] = []

        # Should be allowed again
        is_allowed, _ = limiter.check_rate_limit(user)
        assert is_allowed

    def test_different_limits(self):
        """Test with different limit configurations."""
        limiter = RateLimiter()

        # Strict limits
        limiter.set_limits(per_minute=1, per_hour=10, per_day=100)

        is_allowed, _ = limiter.check_rate_limit("user_strict")
        assert is_allowed

        is_allowed, _ = limiter.check_rate_limit("user_strict")
        assert not is_allowed

    def test_global_rate_limiter(self):
        """Test global rate limiter functions."""
        set_limits(per_minute=3, per_hour=50, per_day=500)

        # Check should work
        is_allowed, info = check_rate_limit("global_user")
        assert is_allowed

        # Get usage
        usage = check_rate_limit("global_user")[1]
        assert "per_minute" in usage or "allowed" in usage


class TestAbusePatterns:
    """Test detection of common abuse patterns."""

    @pytest.fixture
    def limiter(self):
        limiter = RateLimiter()
        limiter.set_limits(per_minute=10, per_hour=100, per_day=1000)
        return limiter

    def test_distributed_attack_simulation(self, limiter):
        """Simulate distributed attack with different users."""
        # Attacker uses many different user IDs
        attack_ips = [f"attacker_ip_{i}" for i in range(100)]

        allowed_requests = 0
        for ip in attack_ips:
            is_allowed, _ = limiter.check_rate_limit(ip)
            if is_allowed:
                allowed_requests += 1

        # Each IP should get their per-minute allowance
        # With 100 IPs and limit of 10, we should get ~1000 requests
        # But we're making 100 requests total, so all should be allowed
        assert allowed_requests == 100

    def test_rapid_fire_requests(self, limiter):
        """Test rapid-fire requests from single user."""
        user = "rapid_fire_user"

        # Try 50 rapid requests
        allowed_count = 0
        for i in range(50):
            is_allowed, _ = limiter.check_rate_limit(user)
            if is_allowed:
                allowed_count += 1

        # Should only allow limit number
        assert allowed_count == 10  # per-minute limit


class TestRateLimitInfo:
    """Test rate limit response information."""

    def test_blocked_response_contains_retry_after(self):
        """Blocked response should contain retry_after_seconds."""
        limiter = RateLimiter()
        limiter.set_limits(per_minute=1, per_hour=100, per_day=1000)

        # Make request to block
        limiter.check_rate_limit("user")
        is_allowed, info = limiter.check_rate_limit("user")

        assert not is_allowed
        assert "retry_after_seconds" in info
        assert info["retry_after_seconds"] > 0

    def test_allowed_response_contains_remaining(self):
        """Allowed response should contain limit information."""
        limiter = RateLimiter()
        limiter.set_limits(per_minute=5, per_hour=50, per_day=500)

        is_allowed, info = limiter.check_rate_limit("user_info")

        assert is_allowed
        assert "limits" in info
        assert "requests_per_minute" in info
        assert info["requests_per_minute"] == 1

    def test_error_messages_are_clear(self, ):
        """Error messages should be user-friendly."""
        limiter = RateLimiter()
        limiter.set_limits(per_minute=2, per_hour=100, per_day=1000)

        # Make requests to block on per-minute
        limiter.check_rate_limit("user_msg")
        limiter.check_rate_limit("user_msg")
        is_allowed, info = limiter.check_rate_limit("user_msg")

        assert not is_allowed
        assert "reason" in info
        assert len(info["reason"]) > 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
