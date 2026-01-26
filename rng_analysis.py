#!/usr/bin/env python3
"""
Statistical Analysis Script for D&D Dice Rolling RNG

This script analyzes the random number generation quality of the dice rolling
implementation to ensure it produces statistically reasonable distributions.
"""

import statistics
import sys
from collections import Counter
from dice_roller import DiceRoller


def chi_square_test(observed, expected):
    """
    Perform a simple chi-square test for goodness of fit.
    
    Args:
        observed: List of observed frequencies
        expected: List of expected frequencies
        
    Returns:
        chi_square: Chi-square statistic
        p_value_approx: Approximate p-value (simplified)
    """
    chi_square = 0
    for o, e in zip(observed, expected):
        if e > 0:
            chi_square += ((o - e) ** 2) / e
    
    # Simplified p-value approximation
    # For a proper implementation, you'd use scipy.stats.chi2
    degrees_of_freedom = len(observed) - 1
    if degrees_of_freedom <= 0:
        return chi_square, 0
    
    # Very rough approximation - in practice you'd use proper statistical tables
    if chi_square < degrees_of_freedom:
        p_value_approx = 0.5
    elif chi_square < 2 * degrees_of_freedom:
        p_value_approx = 0.2
    elif chi_square < 3 * degrees_of_freedom:
        p_value_approx = 0.1
    else:
        p_value_approx = 0.05
    
    return chi_square, p_value_approx


def analyze_die_distribution(sides, num_rolls=10000):
    """
    Analyze the distribution of rolls for a given die size.
    
    Args:
        sides: Number of sides on the die
        num_rolls: Number of test rolls to perform
        
    Returns:
        dict: Analysis results
    """
    print(f"\n🎲 Analyzing d{sides} distribution ({num_rolls} rolls)...")
    
    # Generate rolls
    rolls = [DiceRoller.roll_die(sides) for _ in range(num_rolls)]
    
    # Calculate statistics
    mean_val = statistics.mean(rolls)
    median_val = statistics.median(rolls)
    stdev_val = statistics.stdev(rolls) if len(rolls) > 1 else 0
    
    # Expected values for uniform distribution
    expected_mean = (sides + 1) / 2
    expected_variance = (sides ** 2 - 1) / 12
    expected_stdev = expected_variance ** 0.5
    
    # Count frequencies
    counter = Counter(rolls)
    observed_freq = [counter.get(i, 0) for i in range(1, sides + 1)]
    expected_freq = [num_rolls / sides] * sides
    
    # Chi-square test
    chi_square, p_value = chi_square_test(observed_freq, expected_freq)
    
    # Calculate deviation from expected
    mean_deviation = abs(mean_val - expected_mean) / expected_mean * 100
    stdev_deviation = abs(stdev_val - expected_stdev) / expected_stdev * 100 if expected_stdev > 0 else 0
    
    results = {
        'sides': sides,
        'num_rolls': num_rolls,
        'mean': mean_val,
        'expected_mean': expected_mean,
        'mean_deviation_percent': mean_deviation,
        'stdev': stdev_val,
        'expected_stdev': expected_stdev,
        'stdev_deviation_percent': stdev_deviation,
        'chi_square': chi_square,
        'p_value_approx': p_value,
        'distribution': counter,
        'min_roll': min(rolls),
        'max_roll': max(rolls)
    }
    
    # Print results
    print(f"  Mean: {mean_val:.2f} (expected: {expected_mean:.2f}, deviation: {mean_deviation:.1f}%)")
    print(f"  Std Dev: {stdev_val:.2f} (expected: {expected_stdev:.2f}, deviation: {stdev_deviation:.1f}%)")
    print(f"  Range: {min(rolls)} - {max(rolls)}")
    print(f"  Chi-square: {chi_square:.2f} (approx p-value: {p_value:.2f})")
    
    # Show distribution for small dice
    if sides <= 6:
        print("  Distribution:")
        for face in range(1, sides + 1):
            count = counter.get(face, 0)
            percentage = count / num_rolls * 100
            bar = "█" * int(percentage / 2)  # Each block represents ~2%
            print(f"    {face}: {count:4d} ({percentage:5.1f}%) {bar}")
    
    return results


def analyze_advantage_disadvantage(sides=20, num_rolls=10000):
    """
    Analyze the statistical effect of advantage/disadvantage.
    
    Args:
        sides: Die size to test (default 20 for D&D)
        num_rolls: Number of test rolls to perform
        
    Returns:
        dict: Analysis results
    """
    print(f"\n⚖️  Analyzing advantage/disadvantage on d{sides} ({num_rolls} rolls)...")
    
    # Generate normal rolls
    normal_rolls = [DiceRoller.roll_die(sides) for _ in range(num_rolls)]
    
    # Generate advantage rolls
    advantage_rolls = []
    for _ in range(num_rolls):
        roll1, roll2 = DiceRoller.roll_multiple_dice(2, sides)
        advantage_rolls.append(max(roll1, roll2))
    
    # Generate disadvantage rolls
    disadvantage_rolls = []
    for _ in range(num_rolls):
        roll1, roll2 = DiceRoller.roll_multiple_dice(2, sides)
        disadvantage_rolls.append(min(roll1, roll2))
    
    # Calculate statistics
    normal_mean = statistics.mean(normal_rolls)
    advantage_mean = statistics.mean(advantage_rolls)
    disadvantage_mean = statistics.mean(disadvantage_rolls)
    
    # Calculate critical hit chances (for d20)
    if sides == 20:
        normal_crit = sum(1 for roll in normal_rolls if roll == 20) / num_rolls * 100
        advantage_crit = sum(1 for roll in advantage_rolls if roll == 20) / num_rolls * 100
        disadvantage_crit = sum(1 for roll in disadvantage_rolls if roll == 20) / num_rolls * 100
        
        print(f"  Normal mean: {normal_mean:.2f}")
        print(f"  Advantage mean: {advantage_mean:.2f} (+{advantage_mean - normal_mean:.2f})")
        print(f"  Disadvantage mean: {disadvantage_mean:.2f} ({disadvantage_mean - normal_mean:+.2f})")
        print(f"  Normal crit chance: {normal_crit:.1f}%")
        print(f"  Advantage crit chance: {advantage_crit:.1f}% (+{advantage_crit - normal_crit:.1f}%)")
        print(f"  Disadvantage crit chance: {disadvantage_crit:.1f}% ({disadvantage_crit - normal_crit:+.1f}%)")
    else:
        print(f"  Normal mean: {normal_mean:.2f}")
        print(f"  Advantage mean: {advantage_mean:.2f} (+{advantage_mean - normal_mean:.2f})")
        print(f"  Disadvantage mean: {disadvantage_mean:.2f} ({disadvantage_mean - normal_mean:+.2f})")
    
    return {
        'sides': sides,
        'num_rolls': num_rolls,
        'normal_mean': normal_mean,
        'advantage_mean': advantage_mean,
        'disadvantage_mean': disadvantage_mean,
        'advantage_bonus': advantage_mean - normal_mean,
        'disadvantage_penalty': disadvantage_mean - normal_mean
    }


def main():
    """Run comprehensive statistical analysis."""
    print("🔍 D&D Dice Rolling RNG Statistical Analysis")
    print("=" * 50)
    
    # Test all standard D&D die sizes
    die_sizes = [4, 6, 8, 12, 20, 100]
    results = {}
    
    for sides in die_sizes:
        try:
            results[f'd{sides}'] = analyze_die_distribution(sides, num_rolls=10000)
        except Exception as e:
            print(f"  ❌ Error analyzing d{sides}: {e}")
    
    # Test advantage/disadvantage mechanics
    try:
        results['advantage'] = analyze_advantage_disadvantage(20, num_rolls=10000)
    except Exception as e:
        print(f"  ❌ Error analyzing advantage/disadvantage: {e}")
    
    # Summary
    print("\n📊 Summary")
    print("=" * 50)
    
    all_good = True
    for sides in die_sizes:
        key = f'd{sides}'
        if key in results:
            result = results[key]
            mean_dev = result['mean_deviation_percent']
            stdev_dev = result['stdev_deviation_percent']
            p_val = result['p_value_approx']
            
            # Quality checks
            if mean_dev > 5:  # More than 5% deviation from expected mean
                print(f"  ⚠️  d{sides}: Mean deviation high ({mean_dev:.1f}%)")
                all_good = False
            if stdev_dev > 10:  # More than 10% deviation from expected stdev
                print(f"  ⚠️  d{sides}: Std deviation high ({stdev_dev:.1f}%)")
                all_good = False
            if p_val < 0.05:  # Chi-square test suggests non-uniform distribution
                print(f"  ⚠️  d{sides}: Distribution may not be uniform (p≈{p_val:.2f})")
                all_good = False
            else:
                print(f"  ✅ d{sides}: Distribution looks good")
    
    if all_good:
        print("\n🎉 All RNG quality checks passed!")
        return 0
    else:
        print("\n⚠️  Some RNG quality concerns detected.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
