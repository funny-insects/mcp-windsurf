# D&D Dice Rolling MCP Server Specification

## Project Goals and Success Metrics
- **Primary Goal**: Provide accurate RNG for D&D dice rolling through Claude Code
- **Target Users**: Anyone wanting to simulate dice rolls using an LLM
- **Success Metrics**: Statistical accuracy of dice roll distributions (reasonable RNG for learning, not cryptographic-grade)
- **Learning Objectives**: Working MCP server, understanding MCP protocol/Python SDK, reusable dice rolling component

## Functional Requirements
- **Core Features**:
  - Single `roll_dice` tool accepting structured parameters
  - Support for die sizes: 4, 6, 8, 12, 20, 100
  - Multiple dice rolls (e.g., "roll 3d6")
  - Advantage/disadvantage mechanics
  - Modifiers support
- **Interface**: Claude handles natural language parsing, sends structured parameters to MCP server
- **Output**: Detailed breakdown (individual rolls, modifiers applied, final total)

## Non-Functional Requirements
- **Simplicity**: Minimal dependencies, focused on learning
- **Error Handling**: Structured error messages for invalid inputs
- **Performance**: Reasonable response time for dice calculations

## Architecture and Technology Choices
- **Language**: Python
- **Dependencies**: MCP Python SDK + Python's built-in `random` module only
- **Tool Interface**: Single `roll_dice` tool with parameters:
  - `dice_count` (integer)
  - `sides` (integer: 4, 6, 8, 12, 20, 100)
  - `modifier` (integer, default 0)
  - `advantage_mode` (enum: "normal", "advantage", "disadvantage")

## Security and Compliance Considerations
- Input validation for dice counts and die sizes
- Error handling for edge cases
- No external dependencies that could introduce vulnerabilities

## Testing Strategy
- Basic unit tests for dice rolling logic
- Test edge cases (negative values, invalid die sizes)
- Verify statistical reasonableness of RNG

## Deployment Approach
- Local deployment with Claude Desktop
- Simple configuration for learning environment
- No complex packaging or distribution needed
