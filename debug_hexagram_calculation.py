#!/usr/bin/env python3
"""
Debug the hexagram calculation to identify the off-by-one error.
"""

import json
import os

def load_hexagrams():
    """Load corrected hexagram data"""
    corrected_path = os.path.join('data', 'hexagrams_corrected.json')
    with open(corrected_path, 'r', encoding='utf-8') as f:
        return json.load(f)

def current_calculation(lines):
    """Current calculation method (with bug)"""
    binary_str = ''.join(str(line) for line in reversed(lines))
    binary_value = int(binary_str, 2)
    return binary_value + 1

def test_known_hexagrams():
    """Test known hexagram patterns"""
    hexagrams = load_hexagrams()
    
    print("Testing hexagram calculation accuracy:")
    print("=" * 60)
    
    # Test specific cases that should be obvious
    test_cases = [
        ([1, 1, 1, 1, 1, 1], 1, "Heaven/Heaven - The Creative"),
        ([0, 0, 0, 0, 0, 0], 2, "Earth/Earth - The Receptive"),
        ([1, 0, 0, 1, 0, 0], 51, "Thunder/Thunder - The Arousing"),
        ([0, 1, 1, 0, 1, 1], 52, "Mountain/Mountain - Keeping Still")
    ]
    
    for lines, expected_num, description in test_cases:
        calculated = current_calculation(lines)
        stored_hex = hexagrams.get(str(expected_num))
        stored_lines = stored_hex['lines'] if stored_hex else "NOT FOUND"
        
        print(f"Lines: {lines}")
        print(f"Expected: #{expected_num} - {description}")
        print(f"Current calc: #{calculated}")
        print(f"Stored lines: {stored_lines}")
        
        # Check if calculated number matches stored lines
        if stored_hex:
            stored_line_values = [int(c) for c in stored_lines]
            lines_match = lines == stored_line_values
            print(f"Lines match stored: {lines_match}")
        
        print(f"Calculation correct: {calculated == expected_num}")
        print("-" * 40)

def find_correct_calculation():
    """Find the correct calculation method by examining all hexagrams"""
    hexagrams = load_hexagrams()
    
    print("\nAnalyzing all 64 hexagrams to find correct calculation:")
    print("=" * 60)
    
    # Try different calculation methods
    for number in [1, 2, 51, 52]:  # Test key hexagrams
        hex_data = hexagrams[str(number)]
        lines = [int(c) for c in hex_data['lines']]
        
        # Method 1: Current (binary + 1)
        method1 = current_calculation(lines)
        
        # Method 2: Just binary
        binary_str = ''.join(str(line) for line in reversed(lines))
        method2 = int(binary_str, 2)
        
        # Method 3: Binary without reversal
        binary_str_no_rev = ''.join(str(line) for line in lines)
        method3 = int(binary_str_no_rev, 2) + 1
        
        print(f"Hexagram #{number}: {hex_data['name_english']}")
        print(f"  Lines: {lines}")
        print(f"  Binary (reversed): {''.join(str(line) for line in reversed(lines))}")
        print(f"  Binary (normal): {''.join(str(line) for line in lines)}")
        print(f"  Method 1 (current): {method1}")
        print(f"  Method 2 (no +1): {method2}")
        print(f"  Method 3 (no reverse): {method3}")
        print(f"  Correct should be: {number}")
        print()

if __name__ == "__main__":
    test_known_hexagrams()
    find_correct_calculation()