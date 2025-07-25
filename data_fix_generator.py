#!/usr/bin/env python3
"""
Generate corrected hexagram data based on line patterns.
This fixes the trigram inconsistencies found in the validation.
"""

import json
import os

def generate_corrected_hexagram_data():
    """Generate corrected trigram data for all hexagrams."""
    
    # Load existing data
    json_path = os.path.join('data', 'hexagrams.json')
    with open(json_path, 'r', encoding='utf-8') as f:
        hexagrams = json.load(f)
    
    # Trigram mapping
    trigram_map = {
        '111': 'Heaven', '000': 'Earth', '100': 'Thunder', '010': 'Water',
        '001': 'Mountain', '011': 'Wind', '101': 'Fire', '110': 'Lake'
    }
    
    corrections_made = 0
    
    print("Generating corrected hexagram data...")
    print("=" * 60)
    
    for number, hex_data in hexagrams.items():
        lines = hex_data['lines']
        line_values = [int(c) for c in lines]
        
        # Calculate correct trigrams from line pattern
        upper_lines = line_values[3:6]  # Lines 4-6 (top trigram)
        lower_lines = line_values[0:3]  # Lines 1-3 (bottom trigram)
        
        upper_binary = ''.join(str(x) for x in upper_lines)
        lower_binary = ''.join(str(x) for x in lower_lines)
        
        correct_upper = trigram_map.get(upper_binary, 'Unknown')
        correct_lower = trigram_map.get(lower_binary, 'Unknown')
        
        # Check if correction is needed
        stored_upper = hex_data.get('upper_trigram', 'Missing')
        stored_lower = hex_data.get('lower_trigram', 'Missing')
        
        if correct_upper != stored_upper or correct_lower != stored_lower:
            print(f"#{number:2s} {hex_data['name_english']:25} | "
                  f"Was: {stored_upper}/{stored_lower} | "
                  f"Fixed: {correct_upper}/{correct_lower}")
            
            # Apply correction
            hex_data['upper_trigram'] = correct_upper
            hex_data['lower_trigram'] = correct_lower
            corrections_made += 1
        else:
            print(f"#{number:2s} {hex_data['name_english']:25} | ✓ Already correct")
    
    print("=" * 60)
    print(f"Corrections applied: {corrections_made}/64 hexagrams")
    
    # Save corrected data
    corrected_path = os.path.join('data', 'hexagrams_corrected.json')
    with open(corrected_path, 'w', encoding='utf-8') as f:
        json.dump(hexagrams, f, ensure_ascii=False, indent=2)
    
    print(f"Corrected data saved to: {corrected_path}")
    
    return hexagrams, corrections_made

if __name__ == "__main__":
    generate_corrected_hexagram_data()