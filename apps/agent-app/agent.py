"""
Secure Agent/Chatbot with conversation memory and tool execution.
Extends SecureAPIClient with multi-turn reasoning and tool support.
"""

import sys
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Tuple, Any, Optional
import time
import importlib.util

# Load SecureAPIClient directly from file (api-clients has hyphen, can't import as module)
secure_api_file = Path(__file__).parent.parent.parent / "shared" / "api-clients" / "secure_api_client.py"
spec = importlib.util.spec_from_file_location("secure_api_client", secure_api_file)
secure_api_module = importlib.util.module_from_spec(spec)

# Add shared to path for other imports
shared_path = Path(__file__).parent.parent.parent / "shared"
sys.path.insert(0, str(shared_path))

# Execute the module to load SecureAPIClient
spec.loader.exec_module(secure_api_module)
SecureAPIClient = secure_api_module.SecureAPIClient


class ConversationMemory:
    """Stores and manages conversation history."""

    def __init__(self, max_turns: int = 20):
        """
        Initialize conversation memory.

        Args:
            max_turns: Maximum number of turns to keep in memory
        """
        self.messages: List[Dict[str, Any]] = []
        self.max_turns = max_turns
        self.created_at = datetime.now()

    def add_message(self, role: str, content: str, tool_used: str = None):
        """
        Add a message to conversation memory.

        Args:
            role: "user" or "assistant"
            content: Message content
            tool_used: Name of tool used (if any)
        """
        message = {
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat(),
            "tool_used": tool_used
        }
        self.messages.append(message)

        # Enforce max turns
        if len(self.messages) > self.max_turns * 2:  # *2 because user + assistant
            self.messages = self.messages[-self.max_turns * 2:]

    def get_messages(self) -> List[Dict[str, Any]]:
        """Get all messages in memory."""
        return self.messages

    def get_context_summary(self, last_n: int = 5) -> str:
        """
        Get a summary of recent conversation for context.

        Args:
            last_n: Number of recent turns to include

        Returns:
            Formatted context string
        """
        relevant_messages = self.messages[-last_n * 2:]
        context = ""
        for msg in relevant_messages:
            role = msg["role"].upper()
            tool_info = f" [used {msg['tool_used']}]" if msg.get("tool_used") else ""
            context += f"{role}{tool_info}: {msg['content'][:100]}...\n"
        return context

    def clear(self):
        """Clear conversation history."""
        self.messages = []

    def get_summary(self) -> Dict[str, Any]:
        """Get memory statistics."""
        return {
            "turns": len(self.messages) // 2 if self.messages else 0,
            "total_messages": len(self.messages),
            "created_at": self.created_at.isoformat(),
            "max_turns": self.max_turns
        }


class Agent(SecureAPIClient):
    """
    Secure intelligent agent with conversation memory and tool execution.
    Extends SecureAPIClient with multi-turn reasoning capabilities.
    """

    def __init__(self, agent_name: str = "SecureAgent", api_key: str = None):
        """
        Initialize the agent.

        Args:
            agent_name: Name of the agent
            api_key: API key (from environment if not provided)
        """
        # Use provided api_key or load from environment
        if api_key is None:
            api_key = __import__('os').getenv("API_KEY")

        super().__init__("agent", api_key)
        self.agent_name = agent_name
        self.memory = ConversationMemory(max_turns=20)
        self.available_tools: Dict[str, callable] = {}

    def register_tool(self, tool_name: str, tool_callable: callable):
        """
        Register a tool that the agent can use.

        Args:
            tool_name: Name of the tool
            tool_callable: Function that executes the tool
        """
        self.available_tools[tool_name] = tool_callable

    def execute_tool(self, tool_name: str, *args, **kwargs) -> Tuple[bool, str]:
        """
        Execute a registered tool.

        Args:
            tool_name: Name of tool to execute
            *args: Positional arguments for tool
            **kwargs: Keyword arguments for tool

        Returns:
            Tuple of (success: bool, result: str)
        """
        if tool_name not in self.available_tools:
            return False, f"Tool '{tool_name}' not found. Available tools: {list(self.available_tools.keys())}"

        try:
            tool_func = self.available_tools[tool_name]
            result = tool_func(*args, **kwargs)
            return True, str(result)
        except Exception as e:
            return False, f"Tool execution error: {str(e)}"

    def get_available_tools(self) -> List[str]:
        """Get list of available tools."""
        return list(self.available_tools.keys())

    def process_user_input(
        self,
        user_id: str,
        user_message: str
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """
        Process user input with security checks and tool detection.

        Args:
            user_id: User identifier
            user_message: User's message

        Returns:
            Tuple of (success: bool, response: str, metadata: dict)
        """
        # Add to memory
        self.memory.add_message("user", user_message)

        # Process with full security checks inherited from SecureAPIClient
        success, response, metadata = self.call_api(
            user_id=user_id,
            prompt=user_message
        )

        if success:
            self.memory.add_message("assistant", response)

        return success, response, metadata

    def respond_with_reasoning(
        self,
        user_id: str,
        user_message: str,
        enable_tools: bool = True
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """
        Generate a response with context-aware reasoning.

        Args:
            user_id: User identifier
            user_message: User's message
            enable_tools: Whether to use tools

        Returns:
            Tuple of (success: bool, response: str, metadata: dict)
        """
        # Add user message to memory
        self.memory.add_message("user", user_message)

        # Get context from previous messages
        context = self.memory.get_context_summary(last_n=3)

        # Check if user is asking about tools
        if "tool" in user_message.lower() and enable_tools:
            tools_list = ", ".join(self.get_available_tools())
            response = f"Available tools: {tools_list}"
            metadata = {"type": "tool_query"}
        elif "history" in user_message.lower():
            # Show conversation history
            summary = self.memory.get_summary()
            response = f"Conversation Stats:\n- Turns: {summary['turns']}\n- Messages: {summary['total_messages']}\n- Duration: {summary['created_at']}"
            metadata = {"type": "history"}
        else:
            # Normal response with context
            success, response, metadata = self.call_api(
                user_id=user_id,
                prompt=f"Context: {context}\n\nRespond to: {user_message}"
            )

            if not success:
                return False, response, metadata

        # Add assistant response to memory
        self.memory.add_message("assistant", response)

        return True, response, metadata

    def stream_response(
        self,
        user_id: str,
        user_message: str,
        token_delay: float = 0.02
    ) -> None:
        """
        Stream a response token-by-token (simulate streaming).

        Args:
            user_id: User identifier
            user_message: User's message
            token_delay: Delay between tokens in seconds
        """
        print("\n[Agent thinking...]", end="", flush=True)
        time.sleep(0.5)
        print("\r" + " " * 30 + "\r", end="", flush=True)

        success, response, metadata = self.respond_with_reasoning(user_id, user_message)

        if not success:
            print(f"Error: {response}")
            return

        # Stream the response
        tokens = response.split()
        for token in tokens:
            print(token, end=" ", flush=True)
            time.sleep(token_delay)

        print("\n")

    def get_memory_stats(self) -> Dict[str, Any]:
        """Get conversation memory statistics."""
        return self.memory.get_summary()

    def clear_memory(self):
        """Clear conversation history."""
        self.memory.clear()

    def _make_api_call(
        self,
        prompt: str,
        **kwargs
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """
        Implementation of API call (using mock for now).

        Args:
            prompt: Sanitized prompt
            **kwargs: Additional parameters

        Returns:
            Tuple of (success: bool, response: str, metadata: dict)
        """
        # Simulate intelligent response based on prompt
        if "10 + 20" in prompt or "10+20" in prompt:
            response = "The answer is 30. (10 + 20 = 30)"
        elif "search" in prompt.lower():
            response = "I found search results related to your query. Like: AI is transforming industries..."
        elif "time" in prompt.lower():
            response = f"The current time is {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        elif "who are you" in prompt.lower():
            response = f"I am {self.agent_name}, a secure AI agent with conversation memory and tool execution capabilities."
        elif "history" in prompt.lower():
            response = f"We have {len(self.memory.get_messages())} messages in our conversation history."
        else:
            response = f"Mock response to: {prompt[:100]}..." if len(prompt) > 100 else f"Mock response to: {prompt}"

        metadata = {
            "model": "mock-agent",
            "tokens_used": len(prompt.split()),
            "cost": 0.0001
        }

        return True, response, metadata
