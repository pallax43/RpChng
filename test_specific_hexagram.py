#!/usr/bin/env python3
"""
Test specific hexagram patterns to identify the off-by-one error precisely.
"""

import json
import os
from iching_service import IChingService

def test_thunder_thunder():
    """Test Thunder/Thunder pattern specifically"""
    service = IChingService()
    
    # Thunder trigram = 100 (yang, yin, yin)
    # Thunder/Thunder should be hexagram #51
    
    thunder_lines = [1, 0, 0]  # Thunder trigram
    thunder_thunder_lines = thunder_lines + thunder_lines  # [1, 0, 0, 1, 0, 0]
    
    print("Testing Thunder/Thunder pattern:")
    print(f"Lines: {thunder_thunder_lines}")
    print(f"Upper trigram (lines 3-5): {thunder_thunder_lines[3:6]} = Thunder")
    print(f"Lower trigram (lines 0-2): {thunder_thunder_lines[0:3]} = Thunder")
    
    # Test what our calculation returns
    calculated_number = service._lines_to_number(thunder_thunder_lines)
    hex_data = service.get_hexagram_by_number(calculated_number)
    
    print(f"Our calculation: Hexagram #{calculated_number}")
    print(f"Retrieved: {hex_data['name_english']}")
    
    # Check what hexagram #51 actually contains
    hex_51 = service.hexagrams['51']
    print(f"\nHexagram #51 data:")
    print(f"Name: {hex_51['name_english']}")
    print(f"Lines: {hex_51['lines']}")
    print(f"Upper: {hex_51['upper_trigram']}")
    print(f"Lower: {hex_51['lower_trigram']}")
    
    # Check what hexagram #52 contains
    hex_52 = service.hexagrams['52']
    print(f"\nHexagram #52 data:")
    print(f"Name: {hex_52['name_english']}")
    print(f"Lines: {hex_52['lines']}")
    print(f"Upper: {hex_52['upper_trigram']}")
    print(f"Lower: {hex_52['lower_trigram']}")

def test_mountain_mountain():
    """Test Mountain/Mountain pattern"""
    service = IChingService()
    
    # Mountain trigram = 001 (yin, yin, yang)
    mountain_lines = [0, 0, 1]
    mountain_mountain_lines = mountain_lines + mountain_lines  # [0, 0, 1, 0, 0, 1]
    
    print("\n" + "="*50)
    print("Testing Mountain/Mountain pattern:")
    print(f"Lines: {mountain_mountain_lines}")
    print(f"Upper trigram (lines 3-5): {mountain_mountain_lines[3:6]} = Mountain")
    print(f"Lower trigram (lines 0-2): {mountain_mountain_lines[0:3]} = Mountain")
    
    calculated_number = service._lines_to_number(mountain_mountain_lines)
    hex_data = service.get_hexagram_by_number(calculated_number)
    
    print(f"Our calculation: Hexagram #{calculated_number}")
    print(f"Retrieved: {hex_data['name_english']}")

def verify_corrected_data():
    """Verify the corrected data has the right patterns"""
    corrected_path = os.path.join('data', 'hexagrams_corrected.json')
    with open(corrected_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    print("\n" + "="*50)
    print("Checking corrected data for Thunder/Thunder and Mountain/Mountain:")
    
    for number, hex_data in data.items():
        upper = hex_data.get('upper_trigram')
        lower = hex_data.get('lower_trigram')
        
        if upper == 'Thunder' and lower == 'Thunder':
            print(f"Thunder/Thunder found: #{number} - {hex_data['name_english']}")
            print(f"  Lines: {hex_data['lines']}")
        
        if upper == 'Mountain' and lower == 'Mountain':
            print(f"Mountain/Mountain found: #{number} - {hex_data['name_english']}")
            print(f"  Lines: {hex_data['lines']}")

if __name__ == "__main__":
    test_thunder_thunder()
    test_mountain_mountain()
    verify_corrected_data()