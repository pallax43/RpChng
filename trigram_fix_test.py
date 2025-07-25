#!/usr/bin/env python3
"""
Test script to understand the correct trigram calculation
"""

# Test hexagram 12: lines "111000"
# According to JSON: upper="Heaven", lower="Earth"
# But my calculation gives: upper=000 (Earth), lower=111 (Heaven)

def test_trigram_calculations():
    # Hexagram 12 lines: "111000"
    lines = "111000" 
    print(f"Hexagram 12 lines: {lines}")
    print(f"JSON says: upper=Heaven, lower=Earth")
    
    # Current wrong calculation
    print("\nCurrent (wrong) calculation:")
    upper_lines_wrong = lines[3:6]  # Last 3 chars: "000"
    lower_lines_wrong = lines[0:3]  # First 3 chars: "111"
    print(f"Upper lines: {upper_lines_wrong} -> Earth")
    print(f"Lower lines: {lower_lines_wrong} -> Heaven")
    
    # The lines in I Ching are read from BOTTOM to TOP
    # So line 1 is the bottom, line 6 is the top
    # For hexagram construction:
    # - Lower trigram: lines 1,2,3 (bottom three)
    # - Upper trigram: lines 4,5,6 (top three)
    
    # But in the string "111000":
    # - Position 0 = line 1 (bottom)
    # - Position 5 = line 6 (top)
    
    # So for "111000":
    # Line 1 (bottom): 1, Line 2: 1, Line 3: 1 -> Lower trigram = 111 = Heaven
    # Line 4: 0, Line 5: 0, Line 6 (top): 0 -> Upper trigram = 000 = Earth
    
    print("\nCorrect interpretation:")
    print(f"Lines 1-3 (lower trigram): {lines[0:3]} = 111 = Heaven ✓")
    print(f"Lines 4-6 (upper trigram): {lines[3:6]} = 000 = Earth ✓")
    
    # But wait, the JSON says upper=Heaven, lower=Earth
    # This means the JSON data might be using a different convention
    
    print("\nJSON data says:")
    print("Upper trigram: Heaven")  
    print("Lower trigram: Earth")
    
    print("\nThis suggests the JSON might have the trigrams reversed or uses a different line ordering!")
    
    # Let me check a few more hexagrams to understand the pattern
    test_cases = [
        ("111111", "Heaven", "Heaven", "Hexagram 1 - The Creative"),
        ("000000", "Earth", "Earth", "Hexagram 2 - The Receptive"),  
        ("010001", "Water", "Thunder", "Hexagram 3 - Difficulty at the Beginning"),
        ("111000", "Heaven", "Earth", "Hexagram 12 - Standstill"),
    ]
    
    print("\n" + "="*60)
    print("PATTERN ANALYSIS")
    print("="*60)
    
    for lines, json_upper, json_lower, name in test_cases:
        print(f"\n{name}")
        print(f"Lines: {lines}")
        
        # Standard interpretation (bottom to top)
        calc_lower = lines[0:3]  # Lines 1-3
        calc_upper = lines[3:6]  # Lines 4-6
        
        trigram_map = {
            '111': 'Heaven', '000': 'Earth', '100': 'Thunder', '010': 'Water',
            '001': 'Mountain', '011': 'Wind', '101': 'Fire', '110': 'Lake'
        }
        
        calc_lower_element = trigram_map.get(calc_lower, 'Unknown')
        calc_upper_element = trigram_map.get(calc_upper, 'Unknown')
        
        print(f"Calculated - Lower: {calc_lower} ({calc_lower_element}), Upper: {calc_upper} ({calc_upper_element})")
        print(f"JSON says  - Lower: {json_lower}, Upper: {json_upper}")
        
        lower_match = calc_lower_element == json_lower
        upper_match = calc_upper_element == json_upper
        
        print(f"Match: Lower={lower_match}, Upper={upper_match}")
        
        if not (lower_match and upper_match):
            # Try reversed
            rev_lower_match = calc_upper_element == json_lower
            rev_upper_match = calc_lower_element == json_upper
            print(f"Reversed match: Lower={rev_lower_match}, Upper={rev_upper_match}")

if __name__ == "__main__":
    test_trigram_calculations()