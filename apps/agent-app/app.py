"""
Secure AI Agent Application
Interactive chatbot with conversation memory and tool execution.
Includes all security features: input validation, prompt injection detection,
rate limiting, output filtering, and audit logging.
"""

import os
import logging
import sys
from pathlib import Path
from typing import Dict, Tuple

# Load environment variables from .env
from dotenv import load_dotenv
load_dotenv()

# Add paths for imports
app_dir = Path(__file__).parent
sys.path.insert(0, str(app_dir))  # For local imports (config, agent, tools)
sys.path.insert(0, str(app_dir.parent.parent / "shared"))  # For shared imports

from config import Config
from agent import Agent
from tools import ToolRegistry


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


class SecureAgentApp:
    """Main agent application with CLI interface."""

    def __init__(self):
        """Initialize the application."""
        self.config = Config()
        self.agent = Agent(self.config.AGENT_NAME)
        self.tool_registry = ToolRegistry()

        # Register tools with agent
        for tool_name in self.tool_registry.list_tools():
            tool = self.tool_registry.get_tool(tool_name)
            self.agent.register_tool(tool_name, tool)

        logger.info("Application initialized")

    def print_welcome(self):
        """Print welcome message."""
        print("\n" + "=" * 60)
        print(f"  Welcome to {self.agent.agent_name}")
        print("  Secure AI Agent with Conversation Memory & Tools")
        print("=" * 60)
        print("\nAvailable Commands:")
        print("  - /help          : Show this help message")
        print("  - /tools         : List available tools")
        print("  - /history       : Show conversation stats")
        print("  - /clear         : Clear conversation memory")
        print("  - /config        : Show configuration")
        print("  - /quit          : Exit the application")
        print("\nExample queries:")
        print("  - 'What is 10 + 20?'")
        print("  - 'Search for information about AI'")
        print("  - 'What time is it?'")
        print("  - 'Tell me about security'")
        print("=" * 60 + "\n")

    def print_help(self):
        """Print help information."""
        self.print_welcome()

    def show_tools(self):
        """Display available tools."""
        print("\nAvailable Tools:")
        print("-" * 40)
        for tool_name, description in self.tool_registry.get_tool_descriptions().items():
            print(f"  • {tool_name}: {description}")
        print()

    def show_history(self):
        """Display conversation history stats."""
        stats = self.agent.get_memory_stats()
        print("\nConversation Statistics:")
        print("-" * 40)
        print(f"  Turns: {stats['turns']}")
        print(f"  Total Messages: {stats['total_messages']}")
        print(f"  Max Memory: {stats['max_turns']} turns")
        print(f"  Session Started: {stats['created_at']}")
        print()

    def show_config(self):
        """Display configuration summary."""
        config_summary = self.config.get_summary()
        print("\nConfiguration Summary:")
        print("-" * 40)
        print(f"  Agent: {config_summary['agent_name']}")
        print(f"  Environment: {config_summary['environment']}")
        print(f"  Rate Limits: {config_summary['rate_limits']['per_minute']}/min, {config_summary['rate_limits']['per_hour']}/hour")
        print(f"  Security: PII masking={config_summary['security']['mask_pii']}, Injection detection=enabled")
        print(f"  Memory: {config_summary['memory']['max_turns']} turns, Tools={config_summary['memory']['enable_tools']}")
        print()

    def handle_command(self, command: str) -> bool:
        """
        Handle special commands.

        Args:
            command: Command string

        Returns:
            True if should continue, False if should exit
        """
        command = command.strip().lower()

        if command == "/quit" or command == "/exit":
            print("\nGoodbye! Thanks for chatting with SecureAgent.")
            return False

        elif command == "/help":
            self.print_help()

        elif command == "/tools":
            self.show_tools()

        elif command == "/history":
            self.show_history()

        elif command == "/clear":
            self.agent.clear_memory()
            print("Conversation memory cleared.\n")

        elif command == "/config":
            self.show_config()

        else:
            print("Unknown command. Type '/help' for available commands.\n")

        return True

    def process_user_input(self, user_id: str, user_input: str) -> Tuple[bool, str]:
        """
        Process user input and generate response.

        Args:
            user_id: User identifier
            user_input: User's input

        Returns:
            Tuple of (success: bool, response: str)
        """
        try:
            # Stream the response
            self.agent.stream_response(user_id, user_input, token_delay=self.config.TOKEN_DELAY)
            return True, ""

        except KeyboardInterrupt:
            print("\n\nInterrupted by user.")
            return False, ""

        except Exception as e:
            logger.error(f"Error processing input: {str(e)}", exc_info=True)
            return False, f"Error: {str(e)}"

    def run(self):
        """Run the application in interactive mode."""
        logger.info("Starting agent app")
        self.print_welcome()

        user_id = input("Enter your user ID (or press Enter for 'user'): ").strip()
        if not user_id:
            user_id = "user"

        logger.info(f"User {user_id} started session")

        while True:
            try:
                # Get user input
                user_input = input(f"\nYou: ").strip()

                if not user_input:
                    continue

                # Handle commands
                if user_input.startswith("/"):
                    if not self.handle_command(user_input):
                        break
                    continue

                # Process regular input
                success, error = self.process_user_input(user_id, user_input)

                if not success and error:
                    print(f"\nError: {error}\n")

            except KeyboardInterrupt:
                logger.info(f"User {user_id} interrupted")
                print("\n\nGoodbye!")
                break

            except Exception as e:
                logger.error(f"Unexpected error: {str(e)}", exc_info=True)
                print("An unexpected error occurred. Please try again.")


def main():
    """Entry point for the application."""
    # Ensure logs directory exists
    Path("logs").mkdir(exist_ok=True)

    # Validate configuration
    try:
        Config.validate()
    except ValueError as e:
        print(f"Configuration Error: {e}")
        sys.exit(1)

    # Create and run app
    app = SecureAgentApp()
    app.run()


if __name__ == "__main__":
    main()
