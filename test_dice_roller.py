"""
Unit tests for the D&D dice rolling module.
"""

import unittest
from dice_roller import DiceRoller, roll_dice


class TestDiceRoller(unittest.TestCase):
    
    def test_valid_die_sizes(self):
        """Test that all valid die sizes work correctly."""
        for sides in DiceRoller.VALID_DIE_SIZES:
            result = DiceRoller.roll_die(sides)
            self.assertGreaterEqual(result, 1)
            self.assertLessEqual(result, sides)
    
    def test_invalid_die_size(self):
        """Test that invalid die sizes raise appropriate errors."""
        with self.assertRaises(ValueError) as context:
            DiceRoller.roll_die(7)
        self.assertIn("Invalid die size", str(context.exception))
        
        with self.assertRaises(ValueError) as context:
            DiceRoller.roll_die(0)
        self.assertIn("Invalid die size", str(context.exception))
    
    def test_single_die_roll(self):
        """Test single die rolling functionality."""
        # Test d20
        result = DiceRoller.roll_die(20)
        self.assertIsInstance(result, int)
        self.assertGreaterEqual(result, 1)
        self.assertLessEqual(result, 20)
        
        # Test d6
        result = DiceRoller.roll_die(6)
        self.assertIsInstance(result, int)
        self.assertGreaterEqual(result, 1)
        self.assertLessEqual(result, 6)
    
    def test_multiple_dice_roll(self):
        """Test multiple dice rolling functionality."""
        # Test 3d6
        results = DiceRoller.roll_multiple_dice(3, 6)
        self.assertEqual(len(results), 3)
        for result in results:
            self.assertGreaterEqual(result, 1)
            self.assertLessEqual(result, 6)
        
        # Test 1d20 (single die)
        results = DiceRoller.roll_multiple_dice(1, 20)
        self.assertEqual(len(results), 1)
        self.assertGreaterEqual(results[0], 1)
        self.assertLessEqual(results[0], 20)
    
    def test_invalid_dice_count(self):
        """Test that invalid dice counts raise appropriate errors."""
        with self.assertRaises(ValueError) as context:
            DiceRoller.roll_multiple_dice(0, 6)
        self.assertIn("Invalid dice count", str(context.exception))
        
        with self.assertRaises(ValueError) as context:
            DiceRoller.roll_multiple_dice(-1, 6)
        self.assertIn("Invalid dice count", str(context.exception))
    
    def test_apply_modifier_positive(self):
        """Test applying positive modifiers."""
        rolls = [3, 5, 2]
        result = DiceRoller.apply_modifier(rolls, 4)
        
        expected = {
            "rolls": [3, 5, 2],
            "modifier": 4,
            "total": 14  # 3+5+2+4
        }
        self.assertEqual(result, expected)
    
    def test_apply_modifier_negative(self):
        """Test applying negative modifiers."""
        rolls = [4, 2, 6]
        result = DiceRoller.apply_modifier(rolls, -3)
        
        expected = {
            "rolls": [4, 2, 6],
            "modifier": -3,
            "total": 9  # 4+2+6-3
        }
        self.assertEqual(result, expected)
    
    def test_apply_modifier_zero(self):
        """Test applying zero modifier."""
        rolls = [1, 6, 4]
        result = DiceRoller.apply_modifier(rolls, 0)
        
        expected = {
            "rolls": [1, 6, 4],
            "modifier": 0,
            "total": 11  # 1+6+4
        }
        self.assertEqual(result, expected)
    
    def test_convenience_function(self):
        """Test the convenience roll_dice function."""
        result = roll_dice(2, 8, 1)
        
        # Check structure
        self.assertIn("rolls", result)
        self.assertIn("modifier", result)
        self.assertIn("total", result)
        
        # Check values
        self.assertEqual(len(result["rolls"]), 2)
        self.assertEqual(result["modifier"], 1)
        self.assertEqual(result["total"], sum(result["rolls"]) + 1)
        
        # Check roll ranges
        for roll in result["rolls"]:
            self.assertGreaterEqual(roll, 1)
            self.assertLessEqual(roll, 8)
    
    def test_statistical_distribution(self):
        """Test that dice rolls have reasonable statistical distribution."""
        # Roll d6 many times and check distribution
        rolls = [DiceRoller.roll_die(6) for _ in range(600)]
        
        # Each face should appear roughly 100 times (±30% tolerance)
        for face in range(1, 7):
            count = rolls.count(face)
            self.assertGreaterEqual(count, 70)  # 100 - 30%
            self.assertLessEqual(count, 130)   # 100 + 30%
    
    def test_advantage_rolling(self):
        """Test advantage rolling functionality."""
        result = DiceRoller.roll_with_advantage(20)
        
        # Check structure
        self.assertIn("rolls", result)
        self.assertIn("advantage_roll", result)
        self.assertIn("mode", result)
        self.assertIn("raw_rolls", result)
        self.assertIn("used_roll_index", result)
        
        # Check values
        self.assertEqual(len(result["rolls"]), 2)
        self.assertEqual(result["mode"], "advantage")
        self.assertEqual(result["advantage_roll"], max(result["rolls"]))
        self.assertIn(result["used_roll_index"], [0, 1])
        
        # Check roll ranges
        for roll in result["rolls"]:
            self.assertGreaterEqual(roll, 1)
            self.assertLessEqual(roll, 20)
    
    def test_disadvantage_rolling(self):
        """Test disadvantage rolling functionality."""
        result = DiceRoller.roll_with_disadvantage(20)
        
        # Check structure
        self.assertIn("rolls", result)
        self.assertIn("disadvantage_roll", result)
        self.assertIn("mode", result)
        self.assertIn("raw_rolls", result)
        self.assertIn("used_roll_index", result)
        
        # Check values
        self.assertEqual(len(result["rolls"]), 2)
        self.assertEqual(result["mode"], "disadvantage")
        self.assertEqual(result["disadvantage_roll"], min(result["rolls"]))
        self.assertIn(result["used_roll_index"], [0, 1])
        
        # Check roll ranges
        for roll in result["rolls"]:
            self.assertGreaterEqual(roll, 1)
            self.assertLessEqual(roll, 20)
    
    def test_roll_dice_with_advantage(self):
        """Test roll_dice function with advantage mode."""
        result = roll_dice(1, 20, 3, "advantage")
        
        # Check structure
        self.assertIn("rolls", result)
        self.assertIn("advantage_roll", result)
        self.assertIn("modifier", result)
        self.assertIn("total", result)
        self.assertIn("mode", result)
        
        # Check values
        self.assertEqual(result["modifier"], 3)
        self.assertEqual(result["total"], result["advantage_roll"] + 3)
        self.assertEqual(result["mode"], "advantage")
    
    def test_roll_dice_with_disadvantage(self):
        """Test roll_dice function with disadvantage mode."""
        result = roll_dice(1, 20, -2, "disadvantage")
        
        # Check structure
        self.assertIn("rolls", result)
        self.assertIn("disadvantage_roll", result)
        self.assertIn("modifier", result)
        self.assertIn("total", result)
        self.assertIn("mode", result)
        
        # Check values
        self.assertEqual(result["modifier"], -2)
        self.assertEqual(result["total"], result["disadvantage_roll"] - 2)
        self.assertEqual(result["mode"], "disadvantage")
    
    def test_advantage_disadvantage_validation(self):
        """Test validation for advantage/disadvantage with multiple dice."""
        with self.assertRaises(ValueError) as context:
            roll_dice(2, 20, 0, "advantage")
        self.assertIn("Advantage/Disadvantage only supports single die rolls", str(context.exception))
        
        with self.assertRaises(ValueError) as context:
            roll_dice(3, 6, 1, "disadvantage")
        self.assertIn("Advantage/Disadvantage only supports single die rolls", str(context.exception))
    
    def test_advantage_statistical_advantage(self):
        """Test that advantage actually provides statistical advantage."""
        # Simulate many advantage rolls vs normal rolls
        advantage_results = []
        normal_results = []
        
        for _ in range(1000):
            adv_result = DiceRoller.roll_with_advantage(20)
            advantage_results.append(adv_result["advantage_roll"])
            
            normal_result = DiceRoller.roll_die(20)
            normal_results.append(normal_result)
        
        # Advantage should have higher average than normal
        avg_advantage = sum(advantage_results) / len(advantage_results)
        avg_normal = sum(normal_results) / len(normal_results)
        
        # Advantage should be significantly better
        self.assertGreater(avg_advantage, avg_normal + 2)  # At least 2 points better on average


if __name__ == "__main__":
    unittest.main()
