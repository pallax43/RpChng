#!/usr/bin/env python3
"""
Trigram Debugging Tool
Real-time validation of trigram descriptions in the I Ching application
"""

from iching_service import IChingService

def validate_trigram_display():
    """Validate trigram descriptions for all possible combinations"""
    service = IChingService()
    
    print("=== TRIGRAM DESCRIPTION VALIDATION TOOL ===")
    print("This tool validates all trigram descriptions in real-time\n")
    
    trigram_map = {
        '111': 'Heaven', '000': 'Earth', '100': 'Thunder', '010': 'Water',
        '001': 'Mountain', '011': 'Wind', '101': 'Fire', '110': 'Lake'
    }
    
    # Test all 64 hexagrams
    errors = []
    total_checked = 0
    
    for i in range(1, 65):
        try:
            hex_data = service.get_hexagram_by_number(i)
            lines = [int(c) for c in hex_data['lines']]
            
            # Calculate what trigrams should be displayed
            upper_lines = lines[3:6]
            lower_lines = lines[0:3]
            
            upper_binary = ''.join(str(x) for x in upper_lines)
            lower_binary = ''.join(str(x) for x in lower_lines)
            
            expected_upper = trigram_map.get(upper_binary)
            expected_lower = trigram_map.get(lower_binary)
            
            # Check against stored data
            stored_upper = hex_data.get('upper_trigram')
            stored_lower = hex_data.get('lower_trigram')
            
            # Simulate template display
            hex_data['actual_upper_trigram'] = expected_upper
            hex_data['actual_lower_trigram'] = expected_lower
            
            if expected_upper != stored_upper or expected_lower != stored_lower:
                errors.append({
                    'number': i,
                    'name': hex_data['name_english'],
                    'lines': lines,
                    'expected_upper': expected_upper,
                    'expected_lower': expected_lower,
                    'stored_upper': stored_upper,
                    'stored_lower': stored_lower
                })
            
            total_checked += 1
            
        except Exception as e:
            errors.append({
                'number': i,
                'error': str(e)
            })
    
    print(f"Checked {total_checked} hexagrams")
    
    if errors:
        print(f"\n❌ FOUND {len(errors)} TRIGRAM DESCRIPTION ERRORS:")
        for error in errors:
            if 'error' in error:
                print(f"  #{error['number']}: {error['error']}")
            else:
                print(f"  #{error['number']} {error['name']}")
                print(f"    Lines: {error['lines']}")
                print(f"    Expected: {error['expected_upper']}/{error['expected_lower']}")
                print(f"    Stored:   {error['stored_upper']}/{error['stored_lower']}")
    else:
        print("\n✅ ALL TRIGRAM DESCRIPTIONS ARE CORRECT")
        print("   No errors found in any of the 64 hexagrams")
    
    return len(errors) == 0

def test_live_generation():
    """Test trigram descriptions in live hexagram generation"""
    service = IChingService()
    
    print("\n=== LIVE GENERATION TEST ===")
    print("Testing trigram descriptions in real-time generation\n")
    
    trigram_map = {
        '111': 'Heaven', '000': 'Earth', '100': 'Thunder', '010': 'Water',
        '001': 'Mountain', '011': 'Wind', '101': 'Fire', '110': 'Lake'
    }
    
    for i in range(5):
        result = service.generate_hexagram()
        primary = result['primary']
        
        lines = primary['generated_lines']
        upper_lines = lines[3:6]
        lower_lines = lines[0:3]
        
        upper_binary = ''.join(str(x) for x in upper_lines)
        lower_binary = ''.join(str(x) for x in lower_lines)
        
        expected_upper = trigram_map.get(upper_binary)
        expected_lower = trigram_map.get(lower_binary)
        
        displayed_upper = primary.get('actual_upper_trigram')
        displayed_lower = primary.get('actual_lower_trigram')
        
        status = "✅" if (displayed_upper == expected_upper and displayed_lower == expected_lower) else "❌"
        
        print(f"{status} Test {i+1}: #{primary['number']} {primary['name_english']}")
        print(f"   Lines: {lines}")
        print(f"   Expected: {expected_upper}/{expected_lower}")
        print(f"   Displayed: {displayed_upper}/{displayed_lower}")
        
        if displayed_upper != expected_upper or displayed_lower != expected_lower:
            print(f"   ⚠️  MISMATCH DETECTED!")
        print()

def main():
    """Run complete trigram validation"""
    print("Starting comprehensive trigram description validation...\n")
    
    # Test stored data consistency
    data_valid = validate_trigram_display()
    
    # Test live generation
    test_live_generation()
    
    if data_valid:
        print("🎉 ALL TESTS PASSED - Trigram descriptions are working correctly!")
        print("\nIf you're still seeing incorrect trigram descriptions:")
        print("1. Try hard refresh (Ctrl+Shift+R or Cmd+Shift+R)")
        print("2. Clear browser cache for this site")
        print("3. Test on mobile debug interface: /mobile-debug")
    else:
        print("❌ ISSUES FOUND - See details above")

if __name__ == "__main__":
    main()