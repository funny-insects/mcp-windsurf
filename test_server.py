"""
Integration tests for the D&D Dice Rolling MCP Server.
"""

import asyncio
import json
from unittest.mock import AsyncMock, patch, MagicMock
import unittest
import sys
import os

# Mock the MCP module since it's not installed
class MockServer:
    def __init__(self, name):
        self.name = name
    
    @staticmethod
    def list_tools():
        def decorator(func):
            return func
        return decorator
    
    @staticmethod
    def call_tool():
        def decorator(func):
            return func
        return decorator
    
    def get_capabilities(self, *args, **kwargs):
        return {}

class MockTextContent:
    def __init__(self, type, text):
        self.type = type
        self.text = text

class MockCallToolResult:
    def __init__(self, content, isError):
        self.content = content
        self.isError = isError

class MockListToolsResult:
    def __init__(self, tools):
        self.tools = tools

class MockTool:
    def __init__(self, name, description, inputSchema):
        self.name = name
        self.description = description
        self.inputSchema = inputSchema

# Mock the mcp module
sys.modules['mcp'] = MagicMock()
sys.modules['mcp.server'] = MagicMock()
sys.modules['mcp.server.models'] = MagicMock()
sys.modules['mcp.server.stdio'] = MagicMock()
sys.modules['mcp.types'] = MagicMock()

# Set up the mock classes
sys.modules['mcp.server'].Server = MockServer
sys.modules['mcp.types'].TextContent = MockTextContent
sys.modules['mcp.types'].CallToolResult = MockCallToolResult
sys.modules['mcp.types'].ListToolsResult = MockListToolsResult
sys.modules['mcp.types'].Tool = MockTool

# Now we can import our functions
from server import handle_list_tools, handle_call_tool


class TestMCPServer(unittest.TestCase):
    
    def test_list_tools(self):
        """Test that the server lists the correct tools."""
        async def run_test():
            result = await handle_list_tools()
            
            # Check that we have the right tool
            self.assertEqual(len(result.tools), 1)
            tool = result.tools[0]
            self.assertEqual(tool.name, "roll_dice")
            self.assertIn("D&D dice", tool.description)
            
            # Check schema
            schema = tool.inputSchema
            self.assertEqual(schema["type"], "object")
            self.assertIn("dice_count", schema["properties"])
            self.assertIn("sides", schema["properties"])
            self.assertIn("modifier", schema["properties"])
            self.assertIn("advantage_mode", schema["properties"])
            
            # Check required fields
            self.assertIn("dice_count", schema["required"])
            self.assertIn("sides", schema["required"])
            
            # Check enum values
            self.assertEqual(schema["properties"]["sides"]["enum"], [4, 6, 8, 12, 20, 100])
            self.assertEqual(schema["properties"]["advantage_mode"]["enum"], ["normal", "advantage", "disadvantage"])
        
        asyncio.run(run_test())
    
    def test_call_tool_basic_roll(self):
        """Test basic dice rolling through MCP interface."""
        async def run_test():
            result = await handle_call_tool("roll_dice", {
                "dice_count": 2,
                "sides": 6,
                "modifier": 1
            })
            
            self.assertFalse(result.isError)
            self.assertEqual(len(result.content), 1)
            self.assertEqual(result.content[0].type, "text")
            
            # Check that output contains expected elements
            text = result.content[0].text
            self.assertIn("D&D Dice Roll Result", text)
            self.assertIn("2d6 + 1", text)
            self.assertIn("Total:", text)
            self.assertIn("Detailed breakdown:", text)
        
        asyncio.run(run_test())
    
    def test_call_tool_advantage(self):
        """Test advantage rolling through MCP interface."""
        async def run_test():
            result = await handle_call_tool("roll_dice", {
                "dice_count": 1,
                "sides": 20,
                "advantage_mode": "advantage"
            })
            
            self.assertFalse(result.isError)
            text = result.content[0].text
            self.assertIn("1d20 with advantage", text)
            self.assertIn("Rolled", text)
            self.assertIn("took", text)
        
        asyncio.run(run_test())
    
    def test_call_tool_disadvantage(self):
        """Test disadvantage rolling through MCP interface."""
        async def run_test():
            result = await handle_call_tool("roll_dice", {
                "dice_count": 1,
                "sides": 20,
                "advantage_mode": "disadvantage"
            })
            
            self.assertFalse(result.isError)
            text = result.content[0].text
            self.assertIn("1d20 with disadvantage", text)
            self.assertIn("Rolled", text)
            self.assertIn("took", text)
        
        asyncio.run(run_test())
    
    def test_call_tool_missing_arguments(self):
        """Test error handling for missing arguments."""
        async def run_test():
            result = await handle_call_tool("roll_dice", None)
            
            self.assertTrue(result.isError)
            self.assertIn("Missing required arguments", result.content[0].text)
        
        asyncio.run(run_test())
    
    def test_call_tool_invalid_parameters(self):
        """Test error handling for invalid parameters."""
        async def run_test():
            # Test missing required parameters
            result = await handle_call_tool("roll_dice", {"dice_count": 1})
            self.assertTrue(result.isError)
            self.assertIn("Missing required parameters", result.content[0].text)
            
            # Test invalid dice count with advantage
            result = await handle_call_tool("roll_dice", {
                "dice_count": 2,
                "sides": 20,
                "advantage_mode": "advantage"
            })
            self.assertTrue(result.isError)
            self.assertIn("Advantage/Disadvantage only supports single die rolls", result.content[0].text)
        
        asyncio.run(run_test())
    
    def test_call_tool_unknown_tool(self):
        """Test error handling for unknown tool names."""
        async def run_test():
            result = await handle_call_tool("unknown_tool", {})
            
            self.assertTrue(result.isError)
            self.assertIn("Unknown tool: unknown_tool", result.content[0].text)
        
        asyncio.run(run_test())


if __name__ == "__main__":
    unittest.main()
