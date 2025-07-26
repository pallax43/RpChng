#!/usr/bin/env python3
"""
Hexagram Verification Tool
Verify any specific hexagram number matches its visual display
"""

import sys
from iching_service import IChingService

def verify_hexagram(number):
    """Verify a specific hexagram number matches its visual display"""
    service = IChingService()
    
    try:
        hex_data = service.get_hexagram_by_number(number)
        lines = [int(c) for c in hex_data['lines']]
        
        print(f"=== HEXAGRAM #{number} VERIFICATION ===")
        print(f"Name: {hex_data['name_english']}")
        print(f"Chinese: {hex_data['name_chinese']}")
        print(f"Stored lines: {hex_data['lines']}")
        print()
        
        print("Visual display (top to bottom):")
        for i in range(5, -1, -1):  # Display top to bottom
            line_symbol = "━━━━━━" if lines[i] == 1 else "━━ ━━"
            line_type = "Yang" if lines[i] == 1 else "Yin"
            print(f"  Line {i+1}: {line_symbol} ({line_type})")
        
        yang_count = lines.count(1)
        yin_count = lines.count(0)
        print(f"\nTotal: {yang_count} Yang lines, {yin_count} Yin lines")
        
        # Verify this matches what the generation system would produce
        test_result = service.generate_hexagram()
        if test_result['primary']['number'] == number:
            if test_result['primary']['generated_lines'] == lines:
                print("✅ Generation system produces matching lines")
            else:
                print("❌ Generation system mismatch detected")
        
    except Exception as e:
        print(f"❌ Error verifying hexagram #{number}: {e}")

def main():
    if len(sys.argv) != 2:
        print("Usage: python3 verify_hexagram.py <hexagram_number>")
        print("Example: python3 verify_hexagram.py 40")
        return
    
    try:
        number = int(sys.argv[1])
        if number < 1 or number > 64:
            print("Hexagram number must be between 1 and 64")
            return
        
        verify_hexagram(number)
        
    except ValueError:
        print("Please provide a valid hexagram number (1-64)")

if __name__ == "__main__":
    main()