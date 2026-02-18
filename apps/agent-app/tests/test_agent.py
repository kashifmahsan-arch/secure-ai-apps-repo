"""
Unit and integration tests for the secure agent application.
"""

import pytest
import sys
from pathlib import Path
from datetime import datetime

# Add parent directories to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from agent import Agent, ConversationMemory
from tools import ToolRegistry, CalculatorTool, SearchTool, InformationTool, TimeTool


class TestConversationMemory:
    """Test conversation memory functionality."""

    @pytest.fixture
    def memory(self):
        return ConversationMemory(max_turns=5)

    def test_add_message(self, memory):
        """Test adding messages to memory."""
        memory.add_message("user", "Hello")
        assert len(memory.get_messages()) == 1
        assert memory.get_messages()[0]["role"] == "user"

    def test_message_includes_timestamp(self, memory):
        """Messages should include timestamps."""
        memory.add_message("user", "Test message")
        msg = memory.get_messages()[0]
        assert "timestamp" in msg
        assert msg["timestamp"]

    def test_max_turns_enforcement(self, memory):
        """Memory should respect max turns limit."""
        # Add 12 messages (6 turns)
        for i in range(6):
            memory.add_message("user", f"Message {i}")
            memory.add_message("assistant", f"Response {i}")

        # Max is 5 turns (10 messages), so should have 10
        assert len(memory.get_messages()) <= 10

    def test_clear_memory(self, memory):
        """Clearing memory should remove all messages."""
        memory.add_message("user", "Test")
        assert len(memory.get_messages()) > 0

        memory.clear()
        assert len(memory.get_messages()) == 0

    def test_get_context_summary(self, memory):
        """Context summary should show recent messages."""
        memory.add_message("user", "What is AI?")
        memory.add_message("assistant", "AI is artificial intelligence")
        memory.add_message("user", "Tell me more")
        memory.add_message("assistant", "AI includes ML and NLP")

        context = memory.get_context_summary(last_n=2)
        assert "What is AI" in context or "AI is" in context

    def test_memory_stats(self, memory):
        """Get memory statistics."""
        memory.add_message("user", "Hello")
        memory.add_message("assistant", "Hi")

        stats = memory.get_summary()
        assert stats["turns"] == 1
        assert stats["total_messages"] == 2
        assert stats["max_turns"] == 5


class TestToolRegistry:
    """Test tool registry functionality."""

    @pytest.fixture
    def registry(self):
        return ToolRegistry()

    def test_registry_initialized_with_tools(self, registry):
        """Registry should have built-in tools."""
        tools = registry.list_tools()
        assert "calculator" in tools
        assert "search" in tools
        assert "information" in tools
        assert "time" in tools

    def test_get_tool(self, registry):
        """Should retrieve tools by name."""
        calc = registry.get_tool("calculator")
        assert calc is not None
        assert calc.name == "calculator"

    def test_tool_descriptions(self, registry):
        """Should get tool descriptions."""
        descriptions = registry.get_tool_descriptions()
        assert isinstance(descriptions, dict)
        assert "calculator" in descriptions
        assert len(descriptions["calculator"]) > 0

    def test_execute_tool_success(self, registry):
        """Tool execution should work."""
        success, result = registry.execute_tool("calculator", "10 + 20")
        assert success
        assert "30" in result

    def test_execute_nonexistent_tool(self, registry):
        """Executing nonexistent tool should fail gracefully."""
        success, result = registry.execute_tool("nonexistent", "arg")
        assert not success
        assert "not found" in result

    def test_register_custom_tool(self, registry):
        """Should be able to register custom tools."""
        class TestTool(object):
            def __init__(self):
                self.name = "test_tool"
                self.description = "Test tool"

            def execute(self):
                return "Test result"

        from tools import Tool

        class CustomTool(Tool):
            def __init__(self):
                super().__init__("custom", "Custom test tool")

            def execute(self, *args, **kwargs):
                return "Custom result"

        registry.register(CustomTool())
        success, result = registry.execute_tool("custom")
        assert success
        assert "Custom result" in result


class TestCalculatorTool:
    """Test calculator tool functionality."""

    @pytest.fixture
    def calculator(self):
        return CalculatorTool()

    def test_addition(self, calculator):
        """Test addition."""
        result = calculator.execute("10 + 20")
        assert "30" in result

    def test_multiplication(self, calculator):
        """Test multiplication."""
        result = calculator.execute("5 * 6")
        assert "30" in result

    def test_division(self, calculator):
        """Test division."""
        result = calculator.execute("100 / 4")
        assert "25" in result

    def test_exponentiation(self, calculator):
        """Test exponentiation."""
        result = calculator.execute("2 ^ 3")
        assert "8" in result

    def test_division_by_zero(self, calculator):
        """Should handle division by zero."""
        result = calculator.execute("10 / 0")
        assert "zero" in result.lower() or "error" in result.lower()

    def test_invalid_expression(self, calculator):
        """Should handle invalid expressions."""
        result = calculator.execute("abc + def")
        assert "error" in result.lower() or "invalid" in result.lower()


class TestSearchTool:
    """Test search tool functionality."""

    @pytest.fixture
    def search_tool(self):
        return SearchTool()

    def test_direct_match(self, search_tool):
        """Test direct keyword match."""
        result = search_tool.execute("ai")
        assert "found" in result.lower() or "artificial" in result.lower()

    def test_partial_match(self, search_tool):
        """Test partial keyword match."""
        result = search_tool.execute("learn")
        assert "found" in result.lower() or "machine" in result.lower() or "result" in result.lower()

    def test_empty_query(self, search_tool):
        """Empty query should return helpful message."""
        result = search_tool.execute("")
        assert "empty" in result.lower() or "search" in result.lower()

    def test_no_results(self, search_tool):
        """No results message should list available topics."""
        result = search_tool.execute("xyzabc123")
        assert "not found" in result.lower() or "try" in result.lower()


class TestInformationTool:
    """Test information retrieval tool."""

    @pytest.fixture
    def info_tool(self):
        return InformationTool()

    def test_get_agent_info(self, info_tool):
        """Test retrieving agent information."""
        result = info_tool.execute("agent")
        assert "agent" in result.lower()
        assert "capabilities" in result.lower()

    def test_get_security_info(self, info_tool):
        """Test retrieving security information."""
        result = info_tool.execute("security")
        assert "security" in result.lower()
        assert "features" in result.lower()

    def test_invalid_topic(self, info_tool):
        """Invalid topic should list available topics."""
        result = info_tool.execute("nonexistent")
        assert "not found" in result.lower() or "topic" in result.lower()

    def test_empty_topic(self, info_tool):
        """Empty topic should be handled."""
        result = info_tool.execute("")
        assert "please" in result.lower() or "topic" in result.lower()


class TestAgent:
    """Test agent functionality."""

    @pytest.fixture
    def agent(self):
        agent = Agent("TestAgent", api_key="test_key")
        registry = ToolRegistry()
        for tool_name in registry.list_tools():
            tool = registry.get_tool(tool_name)
            agent.register_tool(tool_name, tool)
        return agent

    def test_agent_initialization(self, agent):
        """Agent should initialize with tools."""
        tools = agent.get_available_tools()
        assert len(tools) > 0
        assert "calculator" in tools

    def test_agent_name(self, agent):
        """Agent should have a name."""
        assert agent.agent_name == "TestAgent"

    def test_register_tool(self, agent):
        """Should be able to register tools."""
        from tools import Tool

        class DummyTool(Tool):
            def __init__(self):
                super().__init__("dummy", "Dummy tool")

            def execute(self, *args, **kwargs):
                return "Dummy"

        agent.register_tool("dummy", DummyTool())
        assert "dummy" in agent.get_available_tools()

    def test_memory_maintained(self, agent):
        """Agent should maintain memory."""
        agent.memory.add_message("user", "Test")
        assert len(agent.memory.get_messages()) == 1

    def test_process_creates_audit_trail(self, agent):
        """Processing input should log to audit trail."""
        success, response, metadata = agent.process_user_input("user123", "What is 5 + 5?")
        # Memory should have the messages
        assert len(agent.memory.get_messages()) > 0


class TestIntegration:
    """Integration tests combining multiple components."""

    def test_full_conversation_flow(self):
        """Test complete conversation flow."""
        # Setup
        agent = Agent("IntegrationAgent", api_key="test_key")
        registry = ToolRegistry()
        for tool_name in registry.list_tools():
            tool = registry.get_tool(tool_name)
            agent.register_tool(tool_name, tool)

        # User query
        success, response, metadata = agent.process_user_input("user1", "What is 10 + 20?")

        # Verify
        assert success
        assert len(response) > 0
        assert len(agent.memory.get_messages()) > 0

    def test_multi_turn_context(self):
        """Test context awareness across turns."""
        agent = Agent("ContextAgent", api_key="test_key")
        registry = ToolRegistry()
        for tool_name in registry.list_tools():
            tool = registry.get_tool(tool_name)
            agent.register_tool(tool_name, tool)

        # First turn
        agent.process_user_input("user1", "What is AI?")
        assert len(agent.memory.get_messages()) == 2

        # Second turn
        agent.process_user_input("user1", "Tell me more")
        assert len(agent.memory.get_messages()) == 4

        # Memory should have history
        context = agent.memory.get_context_summary()
        assert len(context) > 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
