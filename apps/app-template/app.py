"""
Secure AI Application Template
Built with security best practices for preventing prompt injection and abuse.
"""

import os
import logging
from pathlib import Path
from typing import Dict, Tuple
from config import Config


# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/app.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class SecureAIApp:
    """Main application class with security features."""

    def __init__(self):
        """Initialize the application."""
        self.config = Config()
        logger.info("Application initialized")

    def process_user_input(self, user_id: str, user_input: str) -> Tuple[bool, str, Dict]:
        """
        Process user input with security checks.

        Args:
            user_id: User identifier
            user_input: User's input

        Returns:
            Tuple of (success, response, metadata)
        """
        try:
            # Initialize API client (example with mock)
            from shared.api_clients.secure_api_client import MockAPIClient

            client = MockAPIClient("demo")
            client.set_rate_limits(
                per_minute=self.config.RATE_LIMIT_PER_MINUTE,
                per_hour=self.config.RATE_LIMIT_PER_HOUR,
                per_day=self.config.RATE_LIMIT_PER_DAY
            )

            # Make secure API call (with all security checks built-in)
            success, response, metadata = client.call_api(
                user_id=user_id,
                prompt=user_input
            )

            return success, response, metadata

        except Exception as e:
            logger.error(f"Error processing input: {str(e)}", exc_info=True)
            return False, "An error occurred processing your request", {"error": str(e)}

    def run(self):
        """Run the application in interactive mode."""
        logger.info("Starting interactive mode")
        print("Secure AI Application")
        print("=" * 50)
        print("Type 'quit' to exit")
        print("=" * 50)

        user_id = input("Enter your user ID: ").strip()
        if not user_id:
            user_id = "anonymous"

        while True:
            try:
                user_input = input("\nYou: ").strip()

                if user_input.lower() == "quit":
                    logger.info(f"User {user_id} exited")
                    print("Goodbye!")
                    break

                if not user_input:
                    continue

                success, response, metadata = self.process_user_input(user_id, user_input)

                if success:
                    print(f"\nApp: {response}\n")
                else:
                    print(f"\nError: {response}\n")
                    if "error" in metadata:
                        logger.warning(f"Request failed: {metadata['error']}")

            except KeyboardInterrupt:
                logger.info(f"User {user_id} interrupted")
                print("\n\nGoodbye!")
                break
            except Exception as e:
                logger.error(f"Unexpected error: {str(e)}", exc_info=True)
                print("An unexpected error occurred. Please try again.")


def main():
    """Entry point."""
    # Ensure logs directory exists
    Path("logs").mkdir(exist_ok=True)

    app = SecureAIApp()
    app.run()


if __name__ == "__main__":
    main()
