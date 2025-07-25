#!/usr/bin/env python3
"""
Fix the specific swap between hexagrams 51 and 52.
"""

import json
import os

def fix_51_52_swap():
    """Fix the data swap between hexagrams 51 and 52"""
    
    # Load corrected data
    corrected_path = os.path.join('data', 'hexagrams_corrected.json')
    with open(corrected_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    print("Current state:")
    print(f"Hex 51: {data['51']['name_english']} - {data['51']['upper_trigram']}/{data['51']['lower_trigram']} - Lines: {data['51']['lines']}")
    print(f"Hex 52: {data['52']['name_english']} - {data['52']['upper_trigram']}/{data['52']['lower_trigram']} - Lines: {data['52']['lines']}")
    
    # The problem: lines and trigrams don't match
    # Lines 001001 (Mountain/Mountain) should be #52 "Keeping Still"
    # Lines 100100 (Thunder/Thunder) should be #51 "The Arousing"
    
    # But currently:
    # #51 has lines 001001 but is called "The Arousing" (should be Thunder/Thunder)
    # #52 has lines 100100 but is called "Keeping Still" (should be Mountain/Mountain)
    
    # Solution: Swap the trigram assignments to match the names
    print("\nFixing trigram assignments...")
    
    # Hexagram 51 "The Arousing" should be Thunder/Thunder with lines 100100
    data['51']['upper_trigram'] = 'Thunder'
    data['51']['lower_trigram'] = 'Thunder'
    data['51']['lines'] = '100100'
    
    # Hexagram 52 "Keeping Still" should be Mountain/Mountain with lines 001001  
    data['52']['upper_trigram'] = 'Mountain'
    data['52']['lower_trigram'] = 'Mountain'
    data['52']['lines'] = '001001'
    
    print("After fix:")
    print(f"Hex 51: {data['51']['name_english']} - {data['51']['upper_trigram']}/{data['51']['lower_trigram']} - Lines: {data['51']['lines']}")
    print(f"Hex 52: {data['52']['name_english']} - {data['52']['upper_trigram']}/{data['52']['lower_trigram']} - Lines: {data['52']['lines']}")
    
    # Save the fix
    with open(corrected_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    print(f"\nFixed data saved to {corrected_path}")

if __name__ == "__main__":
    fix_51_52_swap()