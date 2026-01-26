# D&D Dice Rolling MCP Server

An MCP server that provides accurate RNG for D&D dice rolling through Claude Code.

## Features

- Support for standard D&D die sizes: 4, 6, 8, 12, 20, 100
- Multiple dice rolls (e.g., 3d6)
- Advantage and disadvantage mechanics
- Modifiers support
- Detailed roll breakdowns
- Comprehensive input validation

## Installation

### MacOS

1. Install python3.13
```bash
brew install python@3.13
```

2. Set up a `venv` with python3.13
```
/opt/homebrew/bin/python3.13 -m venv .venv && \
source .venv/bin/activate && \
pip install -r requirements.txt
```

2. Clone or download this repository

## Configuration for Claude Desktop

Add the following to your Claude Desktop configuration file:

```json
{
  "mcpServers": {
    "dnd-dice-roller": {
      "command": "/Users/YOUR_USERNAME/YOUR_PROJECT_DIRECTORY/.venv/bin/python",
      "args": ["/Users/YOUR_USERNAME/YOUR_PROJECT_DIRECTORY/server.py"],
      "env": {
        "PYTHONUNBUFFERED": "1"
      }
    }
  }
}
```

## Usage

Once configured with Claude Desktop, you can use natural language commands like:

- "Roll a d20 with advantage"
- "Roll 3d6+2" 
- "Roll a d8 with disadvantage and a -1 modifier"
- "Roll 2d12"

## Tool Interface

The server provides a single `roll_dice` tool with the following parameters:

- `dice_count` (required): Number of dice to roll (positive integer)
- `sides` (required): Number of sides on each die (4, 6, 8, 12, 20, or 100)
- `modifier` (optional): Integer modifier to apply (default: 0)
- `advantage_mode` (optional): "normal", "advantage", or "disadvantage" (default: "normal")

## Development

### Running Tests

```bash
python3 -m unittest test_dice_roller.py -v
```

### Testing the Server

You can test the server directly:

```bash
python3 server.py
```

## Project Structure

- `server.py` - Main MCP server implementation
- `dice_roller.py` - Core dice rolling logic
- `test_dice_roller.py` - Unit tests for dice rolling
- `requirements.txt` - Python dependencies
- `claude_desktop_config.json` - Example Claude Desktop configuration

## License

This project is for learning purposes.
