"""
D&D Dice Rolling MCP Server

An MCP server that provides accurate RNG for D&D dice rolling through Claude Code.
Supports standard D&D die sizes, advantage/disadvantage mechanics, and modifiers.
"""

import asyncio
import json
from typing import Any, Dict, List, Optional
from mcp.server import Server
from mcp.server.models import InitializationOptions
from mcp.server.lowlevel.server import NotificationOptions
from mcp.server.stdio import stdio_server
from mcp.types import (
    CallToolRequest,
    CallToolResult,
    ListToolsRequest,
    ListToolsResult,
    Tool,
    TextContent,
    EmbeddedResource,
)
from dice_roller import roll_dice


# Create the MCP server
server = Server("dnd-dice-roller")


@server.list_tools()
async def handle_list_tools() -> ListToolsResult:
    """List available tools."""
    return ListToolsResult(
        tools=[
            Tool(
                name="roll_dice",
                description="Roll D&D dice with support for multiple dice, modifiers, and advantage/disadvantage mechanics",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "dice_count": {
                            "type": "integer",
                            "description": "Number of dice to roll (must be positive)",
                            "minimum": 1
                        },
                        "sides": {
                            "type": "integer",
                            "description": "Number of sides on each die (must be 4, 6, 8, 12, 20, or 100)",
                            "enum": [4, 6, 8, 12, 20, 100]
                        },
                        "modifier": {
                            "type": "integer",
                            "description": "Optional modifier to add to the total (can be negative)",
                            "default": 0
                        },
                        "advantage_mode": {
                            "type": "string",
                            "description": "Roll mode - 'normal' for regular rolls, 'advantage' or 'disadvantage' for D&D mechanics",
                            "enum": ["normal", "advantage", "disadvantage"],
                            "default": "normal"
                        }
                    },
                    "required": ["dice_count", "sides"]
                }
            )
        ]
    )


@server.call_tool()
async def handle_call_tool(name: str, arguments: Optional[Dict[str, Any]]) -> CallToolResult:
    """Handle tool calls."""
    if name != "roll_dice":
        return CallToolResult(
            content=[TextContent(type="text", text=f"Unknown tool: {name}")],
            isError=True
        )
    
    try:
        # Extract and validate arguments
        if not arguments:
            return CallToolResult(
                content=[TextContent(type="text", text="Missing required arguments")],
                isError=True
            )
        
        dice_count = arguments.get("dice_count")
        sides = arguments.get("sides")
        modifier = arguments.get("modifier", 0)
        advantage_mode = arguments.get("advantage_mode", "normal")
        
        # Validate required parameters
        if dice_count is None or sides is None:
            return CallToolResult(
                content=[TextContent(type="text", text="Missing required parameters: dice_count and sides are required")],
                isError=True
            )
        
        # Call the dice rolling function
        result = roll_dice(dice_count, sides, modifier, advantage_mode)
        
        # Format the result for display
        if advantage_mode == "advantage":
            roll_description = f"1d{sides} with advantage"
            breakdown = f"Rolled {result['rolls'][0]} and {result['rolls'][1]}, took {result['advantage_roll']}"
        elif advantage_mode == "disadvantage":
            roll_description = f"1d{sides} with disadvantage"
            breakdown = f"Rolled {result['rolls'][0]} and {result['rolls'][1]}, took {result['disadvantage_roll']}"
        else:
            roll_description = f"{dice_count}d{sides}"
            breakdown = f"Rolled: {result['rolls']}"
        
        modifier_text = f" + {modifier}" if modifier != 0 else ""
        total_text = f"Total: {result['total']}"
        
        # Create human-readable output
        output_text = f"""🎲 D&D Dice Roll Result 🎲

{roll_description}{modifier_text}
{breakdown}{modifier_text}
{total_text}

Detailed breakdown:
{json.dumps(result, indent=2)}"""
        
        return CallToolResult(
            content=[TextContent(type="text", text=output_text)],
            isError=False
        )
        
    except ValueError as e:
        return CallToolResult(
            content=[TextContent(type="text", text=f"Validation error: {str(e)}")],
            isError=True
        )
    except Exception as e:
        return CallToolResult(
            content=[TextContent(type="text", text=f"Unexpected error: {str(e)}")],
            isError=True
        )

async def main():
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            InitializationOptions(
                server_name="dnd-dice-roller",
                server_version="1.0.0",
                capabilities=server.get_capabilities(
                    notification_options=NotificationOptions(),
                    experimental_capabilities={},
                ),
            ),
        )

#async def main():
#    """Run the MCP server."""
#    # Use stdio transport for communication with Claude Desktop
#    async with stdio_server() as (read_stream, write_stream):
#        await server.run(
#            read_stream,
#            write_stream,
#            InitializationOptions(
#                server_name="dnd-dice-roller",
#                server_version="1.0.0",
#                capabilities=server.get_capabilities(
#                    notification_options=None,
#                    experimental_capabilities={}
#                )
#            )
#        )


if __name__ == "__main__":
    asyncio.run(main())
