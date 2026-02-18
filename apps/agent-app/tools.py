"""
Tool definitions for the secure agent.
Tools are executed safely with validation and logging.
"""

from abc import ABC, abstractmethod
from datetime import datetime
from typing import Any, Dict
import re
import math


class Tool(ABC):
    """Base class for agent tools."""

    def __init__(self, name: str, description: str):
        """
        Initialize tool.

        Args:
            name: Tool name
            description: Tool description
        """
        self.name = name
        self.description = description

    @abstractmethod
    def execute(self, *args, **kwargs) -> str:
        """
        Execute the tool.

        Args:
            *args: Positional arguments
            **kwargs: Keyword arguments

        Returns:
            String result
        """
        pass

    def __call__(self, *args, **kwargs) -> str:
        """Make tool callable."""
        return self.execute(*args, **kwargs)

    def to_dict(self) -> Dict[str, str]:
        """Convert tool to dictionary."""
        return {
            "name": self.name,
            "description": self.description
        }


class CalculatorTool(Tool):
    """Safely evaluates mathematical expressions."""

    def __init__(self):
        super().__init__(
            "calculator",
            "Evaluates mathematical expressions safely (supports: +, -, *, /, %, ^, sqrt, sin, cos, etc.)"
        )

    def execute(self, expression: str) -> str:
        """
        Safely evaluate a math expression.

        Args:
            expression: Mathematical expression

        Returns:
            Calculation result
        """
        try:
            # Sanitize: only allow safe characters
            safe_expr = re.sub(r'[^0-9+\-*/.()%^ ]', '', expression)

            if not safe_expr:
                return "Invalid expression: no valid characters found"

            # Replace ^ with ** for exponentiation
            safe_expr = safe_expr.replace('^', '**')

            # Evaluate safely
            result = eval(safe_expr, {
                "__builtins__": {},
                "sqrt": math.sqrt,
                "sin": math.sin,
                "cos": math.cos,
                "tan": math.tan,
                "abs": abs,
                "max": max,
                "min": min,
                "pi": math.pi,
                "e": math.e
            })

            # Format result
            if isinstance(result, float):
                if result == int(result):
                    return str(int(result))
                return f"{result:.4f}".rstrip('0').rstrip('.')

            return str(result)

        except ZeroDivisionError:
            return "Error: Division by zero"
        except Exception as e:
            return f"Calculation error: {str(e)}"


class SearchTool(Tool):
    """Simulates web search functionality."""

    def __init__(self):
        super().__init__(
            "search",
            "Searches for information and returns relevant results"
        )
        # Mock knowledge base
        self.knowledge_base = {
            "ai": "Artificial Intelligence (AI) is the simulation of human intelligence by computer systems. It includes machine learning, deep learning, NLP, and computer vision.",
            "machine learning": "Machine Learning is a subset of AI where systems learn from data without being explicitly programmed.",
            "python": "Python is a high-level, interpreted programming language known for simplicity and readability.",
            "security": "Security involves protecting systems, data, and infrastructure from unauthorized access and attacks.",
            "chatbot": "A chatbot is an AI program designed to simulate conversation with users.",
            "authentication": "Authentication is the process of verifying the identity of a user, device, or system.",
            "encryption": "Encryption is the process of encoding information to prevent unauthorized access.",
        }

    def execute(self, query: str) -> str:
        """
        Search the knowledge base.

        Args:
            query: Search query

        Returns:
            Search results
        """
        if not query:
            return "Search query is empty"

        # Normalize query
        query_lower = query.lower().strip()

        # Direct match
        if query_lower in self.knowledge_base:
            return f"Found: {self.knowledge_base[query_lower]}"

        # Partial match
        results = []
        for key, value in self.knowledge_base.items():
            if query_lower in key or query_lower in value.lower():
                results.append(f"- {key}: {value[:60]}...")

        if results:
            return "Search results:\n" + "\n".join(results)

        return f"No results found for '{query}'. Try: {', '.join(list(self.knowledge_base.keys())[:5])}"


class InformationTool(Tool):
    """Retrieves information from a simulated knowledge base."""

    def __init__(self):
        super().__init__(
            "information",
            "Retrieves detailed information about specific topics"
        )
        self.information_db = {
            "agent": {
                "overview": "An agent is an AI system that can perceive its environment, reason about it, and take actions.",
                "capabilities": ["Conversation", "Tool execution", "Learning from history", "Multi-turn reasoning"],
                "tools": ["calculator", "search", "information", "time"]
            },
            "security": {
                "overview": "This agent includes comprehensive security features.",
                "features": ["Prompt injection detection", "Rate limiting", "Input validation", "Output filtering", "Audit logging", "PII masking"]
            },
            "conversation": {
                "overview": "The agent maintains conversation history for context-aware responses.",
                "memory_size": "20 turns maximum",
                "context_window": "5 recent turns by default"
            }
        }

    def execute(self, topic: str) -> str:
        """
        Retrieve information about a topic.

        Args:
            topic: Topic to get information about

        Returns:
            Information string
        """
        if not topic:
            return "Please specify a topic"

        topic_lower = topic.lower().strip()

        if topic_lower in self.information_db:
            info = self.information_db[topic_lower]
            result = f"Topic: {topic.upper()}\n"
            result += f"Overview: {info['overview']}\n"

            for key, value in info.items():
                if key != "overview":
                    if isinstance(value, list):
                        result += f"{key.capitalize()}: {', '.join(value)}\n"
                    else:
                        result += f"{key.capitalize()}: {value}\n"

            return result

        available_topics = ", ".join(self.information_db.keys())
        return f"Topic '{topic}' not found. Available topics: {available_topics}"


class TimeTool(Tool):
    """Provides current time and date information."""

    def __init__(self):
        super().__init__(
            "time",
            "Provides current date and time information"
        )

    def execute(self) -> str:
        """
        Get current time and date.

        Returns:
            Current datetime string
        """
        now = datetime.now()
        return f"Current time: {now.strftime('%Y-%m-%d %H:%M:%S %A')}"


class ToolRegistry:
    """Registry for managing agent tools."""

    def __init__(self):
        """Initialize tool registry."""
        self.tools: Dict[str, Tool] = {}
        self._register_built_in_tools()

    def _register_built_in_tools(self):
        """Register all built-in tools."""
        self.register(CalculatorTool())
        self.register(SearchTool())
        self.register(InformationTool())
        self.register(TimeTool())

    def register(self, tool: Tool):
        """
        Register a tool.

        Args:
            tool: Tool instance
        """
        self.tools[tool.name] = tool

    def get_tool(self, name: str) -> Tool:
        """
        Get a tool by name.

        Args:
            name: Tool name

        Returns:
            Tool instance or None
        """
        return self.tools.get(name)

    def get_all_tools(self) -> Dict[str, Tool]:
        """Get all registered tools."""
        return self.tools

    def list_tools(self) -> list:
        """Get list of tool names."""
        return list(self.tools.keys())

    def get_tool_descriptions(self) -> Dict[str, str]:
        """Get tool names and descriptions."""
        return {name: tool.description for name, tool in self.tools.items()}

    def execute_tool(self, tool_name: str, *args, **kwargs) -> Tuple[bool, str]:
        """
        Execute a tool.

        Args:
            tool_name: Name of tool to execute
            *args: Positional arguments
            **kwargs: Keyword arguments

        Returns:
            Tuple of (success: bool, result: str)
        """
        tool = self.get_tool(tool_name)

        if not tool:
            available = ", ".join(self.list_tools())
            return False, f"Tool '{tool_name}' not found. Available: {available}"

        try:
            result = tool.execute(*args, **kwargs)
            return True, result
        except Exception as e:
            return False, f"Tool execution error: {str(e)}"


# Import Tuple for type hints
from typing import Tuple
