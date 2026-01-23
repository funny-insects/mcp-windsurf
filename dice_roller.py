"""
D&D Dice Rolling Module

Provides core dice rolling functionality for the D&D MCP server.
Supports standard D&D die sizes: 4, 6, 8, 12, 20, 100
"""

import random
from typing import List, Dict, Union, Literal


class DiceRoller:
    """Core dice rolling functionality with validation."""
    
    VALID_DIE_SIZES = [4, 6, 8, 12, 20, 100]
    
    @staticmethod
    def roll_die(sides: int) -> int:
        """
        Roll a single die with specified number of sides.
        
        Args:
            sides: Number of sides on the die (must be in VALID_DIE_SIZES)
            
        Returns:
            Integer result of the die roll (1 to sides)
            
        Raises:
            ValueError: If sides is not a valid die size
        """
        if sides not in DiceRoller.VALID_DIE_SIZES:
            raise ValueError(f"Invalid die size: {sides}. Must be one of {DiceRoller.VALID_DIE_SIZES}")
        
        return random.randint(1, sides)
    
    @staticmethod
    def roll_multiple_dice(dice_count: int, sides: int) -> List[int]:
        """
        Roll multiple dice of the same size.
        
        Args:
            dice_count: Number of dice to roll (must be positive)
            sides: Number of sides on each die
            
        Returns:
            List of individual roll results
            
        Raises:
            ValueError: If dice_count is not positive or sides is invalid
        """
        if dice_count <= 0:
            raise ValueError(f"Invalid dice count: {dice_count}. Must be positive.")
        
        if sides not in DiceRoller.VALID_DIE_SIZES:
            raise ValueError(f"Invalid die size: {sides}. Must be one of {DiceRoller.VALID_DIE_SIZES}")
        
        return [DiceRoller.roll_die(sides) for _ in range(dice_count)]
    
    @staticmethod
    def roll_with_advantage(sides: int) -> Dict[str, Union[int, List[int]]]:
        """
        Roll a die with advantage (roll twice, take higher).
        
        Args:
            sides: Number of sides on the die
            
        Returns:
            Dictionary with both rolls, which roll was used, and the final result
        """
        if sides not in DiceRoller.VALID_DIE_SIZES:
            raise ValueError(f"Invalid die size: {sides}. Must be one of {DiceRoller.VALID_DIE_SIZES}")
        
        roll1 = random.randint(1, sides)
        roll2 = random.randint(1, sides)
        result = max(roll1, roll2)
        
        return {
            "rolls": [roll1, roll2],
            "advantage_roll": result,
            "mode": "advantage",
            "raw_rolls": [roll1, roll2],
            "used_roll_index": 0 if roll1 >= roll2 else 1
        }
    
    @staticmethod
    def roll_with_disadvantage(sides: int) -> Dict[str, Union[int, List[int]]]:
        """
        Roll a die with disadvantage (roll twice, take lower).
        
        Args:
            sides: Number of sides on the die
            
        Returns:
            Dictionary with both rolls, which roll was used, and the final result
        """
        if sides not in DiceRoller.VALID_DIE_SIZES:
            raise ValueError(f"Invalid die size: {sides}. Must be one of {DiceRoller.VALID_DIE_SIZES}")
        
        roll1 = random.randint(1, sides)
        roll2 = random.randint(1, sides)
        result = min(roll1, roll2)
        
        return {
            "rolls": [roll1, roll2],
            "disadvantage_roll": result,
            "mode": "disadvantage",
            "raw_rolls": [roll1, roll2],
            "used_roll_index": 0 if roll1 <= roll2 else 1
        }
    
    @staticmethod
    def apply_modifier(rolls: List[int], modifier: int) -> Dict[str, Union[int, List[int]]]:
        """
        Apply a modifier to dice rolls and return detailed breakdown.
        
        Args:
            rolls: List of individual roll results
            modifier: Integer modifier to apply (can be negative)
            
        Returns:
            Dictionary with rolls, modifier, and total
        """
        total = sum(rolls) + modifier
        
        return {
            "rolls": rolls,
            "modifier": modifier,
            "total": total
        }


def roll_dice(dice_count: int, sides: int, modifier: int = 0, advantage_mode: Literal["normal", "advantage", "disadvantage"] = "normal") -> Dict[str, Union[int, List[int], str]]:
    """
    Convenience function to roll dice with optional modifier and advantage/disadvantage.
    
    Args:
        dice_count: Number of dice to roll
        sides: Number of sides on each die
        modifier: Optional modifier to apply (default: 0)
        advantage_mode: "normal", "advantage", or "disadvantage" (default: "normal")
        
    Returns:
        Dictionary with detailed roll information
    """
    if advantage_mode == "advantage":
        if dice_count != 1:
            raise ValueError("Advantage/Disadvantage only supports single die rolls (dice_count must be 1)")
        
        result = DiceRoller.roll_with_advantage(sides)
        result["modifier"] = modifier
        result["total"] = result["advantage_roll"] + modifier
        
    elif advantage_mode == "disadvantage":
        if dice_count != 1:
            raise ValueError("Advantage/Disadvantage only supports single die rolls (dice_count must be 1)")
        
        result = DiceRoller.roll_with_disadvantage(sides)
        result["modifier"] = modifier
        result["total"] = result["disadvantage_roll"] + modifier
        
    else:  # normal mode
        rolls = DiceRoller.roll_multiple_dice(dice_count, sides)
        result = DiceRoller.apply_modifier(rolls, modifier)
        result["mode"] = "normal"
    
    return result


if __name__ == "__main__":
    # Simple demo
    print("D&D Dice Roller Demo")
    print("=" * 20)
    
    # Test single die
    result = DiceRoller.roll_die(20)
    print(f"Roll 1d20: {result}")
    
    # Test multiple dice with modifier
    result = roll_dice(3, 6, 2)
    print(f"Roll 3d6+2: {result}")
    
    # Test advantage
    result = roll_dice(1, 20, 0, "advantage")
    print(f"Roll 1d20 with advantage: {result}")
    
    # Test disadvantage
    result = roll_dice(1, 20, 0, "disadvantage")
    print(f"Roll 1d20 with disadvantage: {result}")
    
    # Test advantage with modifier
    result = roll_dice(1, 20, 3, "advantage")
    print(f"Roll 1d20+3 with advantage: {result}")
    
    # Test edge cases
    try:
        DiceRoller.roll_die(7)  # Invalid die size
    except ValueError as e:
        print(f"Expected error: {e}")
    
    try:
        roll_dice(0, 6)  # Invalid dice count
    except ValueError as e:
        print(f"Expected error: {e}")
    
    try:
        roll_dice(2, 20, 0, "advantage")  # Invalid: multiple dice with advantage
    except ValueError as e:
        print(f"Expected error: {e}")
