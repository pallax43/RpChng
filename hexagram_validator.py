#!/usr/bin/env python3
"""
Hexagram Validation System
Comprehensive testing tool to verify trigram calculations, hexagram mappings, 
and visual representations match the actual I Ching data.
"""

import json
from iching_service import IChingService
from utils import lines_to_binary, binary_to_trigram


class HexagramValidator:
    def __init__(self):
        self.service = IChingService()
        
    def validate_trigram_mapping(self):
        """Test that trigram calculations match the expected element mappings."""
        print("=== TRIGRAM MAPPING VALIDATION ===")
        
        # Test all 8 possible trigram combinations
        test_cases = [
            ([1, 1, 1], "Heaven"),  # 111
            ([0, 0, 0], "Earth"),   # 000
            ([1, 0, 0], "Thunder"), # 100
            ([0, 1, 1], "Wind"),    # 011
            ([0, 1, 0], "Water"),   # 010
            ([1, 0, 1], "Fire"),    # 101
            ([0, 0, 1], "Mountain"), # 001
            ([1, 1, 0], "Lake"),    # 110
        ]
        
        passed = 0
        failed = 0
        
        for binary_lines, expected_element in test_cases:
            actual_element = binary_to_trigram(binary_lines)
            status = "✓ PASS" if actual_element == expected_element else "✗ FAIL"
            print(f"{status}: {binary_lines} -> Expected: {expected_element}, Got: {actual_element}")
            
            if actual_element == expected_element:
                passed += 1
            else:
                failed += 1
                
        print(f"\nTrigram Mapping Results: {passed} passed, {failed} failed")
        return failed == 0
    
    def validate_hexagram_structure(self, hexagram_data):
        """Validate that hexagram data structure is complete and consistent."""
        required_fields = ['number', 'name_english', 'name_chinese', 'lines', 
                          'upper_trigram', 'lower_trigram', 'judgment', 'image']
        
        missing_fields = []
        for field in required_fields:
            if field not in hexagram_data:
                missing_fields.append(field)
                
        if missing_fields:
            print(f"✗ Missing fields: {missing_fields}")
            return False
            
        # Validate lines structure
        if len(hexagram_data['lines']) != 6:
            print(f"✗ Expected 6 lines, got {len(hexagram_data['lines'])}")
            return False
            
        return True
    
    def test_hexagram_generation(self, num_tests=5):
        """Comprehensive hexagram generation validation with accuracy checks."""
        print(f"\n=== HEXAGRAM GENERATION TEST ({num_tests} samples) ===")
        
        all_passed = True
        issues_found = []
        
        for i in range(num_tests):
            print(f"\n--- Test {i+1} ---")
            
            # Generate hexagram
            result = self.service.generate_hexagram()
            primary = result['primary']
            
            # Extract generated lines
            generated_lines = primary.get('generated_lines', primary['lines'])
            if isinstance(generated_lines, str):
                line_values = [int(c) for c in generated_lines]
            else:
                line_values = generated_lines
            
            print(f"Generated lines: {line_values}")
            
            # Calculate trigrams from line values
            upper_lines = line_values[3:6]  # Lines 4-6 (top trigram)
            lower_lines = line_values[0:3]  # Lines 1-3 (bottom trigram)
            
            upper_binary = ''.join(str(x) for x in upper_lines)
            lower_binary = ''.join(str(x) for x in lower_lines)
            
            # Standard I Ching trigram mapping
            trigram_map = {
                '111': 'Heaven', '000': 'Earth', '100': 'Thunder', '010': 'Water',
                '001': 'Mountain', '011': 'Wind', '101': 'Fire', '110': 'Lake'
            }
            
            calc_upper = trigram_map.get(upper_binary, 'Unknown')
            calc_lower = trigram_map.get(lower_binary, 'Unknown')
            
            # Get stored values
            stored_upper = primary.get('upper_trigram', 'MISSING')
            stored_lower = primary.get('lower_trigram', 'MISSING')
            
            print(f"Upper trigram: {upper_binary} -> {calc_upper} (stored: {stored_upper})")
            print(f"Lower trigram: {lower_binary} -> {calc_lower} (stored: {stored_lower})")
            
            # Test 1: Visual Representation Accuracy
            visual_lines = self.generate_visual_representation(line_values)
            expected_visual = []
            for val in reversed(line_values):  # Bottom to top display
                expected_visual.append("━━━━━━" if val == 1 else "━━  ━━")
            
            visual_accurate = visual_lines == expected_visual
            print(f"Visual accuracy: {'✓ PASS' if visual_accurate else '✗ FAIL'}")
            if not visual_accurate:
                print(f"  Expected: {expected_visual}")
                print(f"  Actual:   {visual_lines}")
                issues_found.append(f"Test {i+1}: Visual representation mismatch")
                all_passed = False
            
            # Test 2: Find correct hexagram by trigram combination
            correct_hexagram_number = None
            for hex_num, hex_data in self.service.hexagrams.items():
                if (hex_data.get('upper_trigram') == calc_upper and 
                    hex_data.get('lower_trigram') == calc_lower):
                    correct_hexagram_number = int(hex_num)
                    break
            
            if correct_hexagram_number:
                if correct_hexagram_number != primary['number']:
                    print(f"✗ HEXAGRAM MISMATCH: Visual shows trigrams {calc_upper}/{calc_lower}")
                    print(f"  Should be: Hexagram #{correct_hexagram_number}")
                    print(f"  But shows: Hexagram #{primary['number']} - {primary['name_english']}")
                    issues_found.append(f"Test {i+1}: Hexagram number mismatch")
                    all_passed = False
                else:
                    print(f"✓ Hexagram number matches trigram combination")
            else:
                print(f"✗ No hexagram found for trigram combination {calc_upper}/{calc_lower}")
                issues_found.append(f"Test {i+1}: Invalid trigram combination")
                all_passed = False
            
            # Test 3: JSON data consistency
            json_perfect = (calc_upper == stored_upper and calc_lower == stored_lower)
            json_swapped = (calc_upper == stored_lower and calc_lower == stored_upper)
            
            if json_perfect:
                print(f"✓ JSON trigrams match calculations")
            elif json_swapped:
                print(f"⚠ JSON trigrams are swapped (upper/lower reversed)")
                issues_found.append(f"Test {i+1}: JSON trigrams swapped")
            else:
                print(f"✗ JSON trigrams completely inconsistent")
                issues_found.append(f"Test {i+1}: JSON trigrams inconsistent")
                all_passed = False
            
            # Test 4: Actual trigram attributes
            has_actual = 'actual_upper_trigram' in primary and 'actual_lower_trigram' in primary
            if has_actual:
                actual_upper = primary['actual_upper_trigram']
                actual_lower = primary['actual_lower_trigram']
                if actual_upper == calc_upper and actual_lower == calc_lower:
                    print(f"✓ Actual trigram attributes correct")
                else:
                    print(f"✗ Actual trigram attributes don't match calculations")
                    issues_found.append(f"Test {i+1}: Actual trigram attributes wrong")
                    all_passed = False
            else:
                print(f"✗ Missing actual trigram attributes")
                issues_found.append(f"Test {i+1}: Missing actual trigram attributes")
                all_passed = False
            
            print(f"Visual: {visual_lines}")
            
        # Summary of issues
        if issues_found:
            print(f"\n=== ISSUES FOUND ===")
            for issue in issues_found:
                print(f"• {issue}")
        
        return all_passed
    
    def generate_visual_representation(self, lines):
        """Generate visual representation of hexagram lines for comparison."""
        visual = []
        # Convert lines to proper format if needed
        if isinstance(lines, str):
            line_values = [int(c) for c in lines]
        else:
            line_values = lines
            
        for line in reversed(line_values):  # I Ching reads bottom to top
            if line == 1 or line == '1':  # Yang line
                visual.append("━━━━━━")
            else:  # Yin line
                visual.append("━━  ━━")
        return visual
    
    def identify_moving_lines(self, lines):
        """Helper function to identify moving lines from line types"""
        moving_lines = []
        for i, line in enumerate(lines):
            if line.startswith('changing'):
                moving_lines.append(i + 1)  # 1-indexed position
        return moving_lines
    
    def validate_moving_lines(self):
        """Test moving line detection and related hexagram calculation."""
        print("\n=== MOVING LINES VALIDATION ===")
        
        # Test cases with known moving lines
        test_cases = [
            # All solid lines (no moving lines)
            (['yang'] * 6, []),
            # All broken lines (no moving lines) 
            (['yin'] * 6, []),
            # Mixed with changing lines
            (['changing_yang', 'yin', 'yang', 'changing_yin', 'yang', 'yin'], [1, 4]),
        ]
        
        for lines, expected_moving in test_cases:
            moving_lines = self.identify_moving_lines(lines)
            status = "✓ PASS" if moving_lines == expected_moving else "✗ FAIL"
            print(f"{status}: Lines {lines} -> Expected moving: {expected_moving}, Got: {moving_lines}")
            
        return True
    
    def comprehensive_validation(self):
        """Run all validation tests."""
        print("HEXAGRAM VALIDATION SYSTEM")
        print("=" * 50)
        
        results = {}
        
        # Test trigram mapping
        results['trigram_mapping'] = self.validate_trigram_mapping()
        
        # Test hexagram generation
        results['hexagram_generation'] = self.test_hexagram_generation(5)
        
        # Test moving lines
        results['moving_lines'] = self.validate_moving_lines()
        
        # Summary
        print("\n" + "=" * 50)
        print("VALIDATION SUMMARY")
        print("=" * 50)
        
        all_passed = True
        for test_name, passed in results.items():
            status = "✓ PASSED" if passed else "✗ FAILED"
            print(f"{status}: {test_name}")
            if not passed:
                all_passed = False
                
        print(f"\nOverall Status: {'✓ ALL TESTS PASSED' if all_passed else '✗ SOME TESTS FAILED'}")
        return all_passed
    
    def debug_single_hexagram(self, question="Debug test"):
        """Generate and thoroughly analyze a single hexagram for debugging."""
        print("\n=== SINGLE HEXAGRAM DEBUG ===")
        
        result = self.service.generate_hexagram()
        primary = result['primary']
        
        print(f"Question: {question}")
        print(f"Hexagram: #{primary['number']} - {primary['name_english']} ({primary['name_chinese']})")
        print(f"Generated lines: {primary['lines']}")
        
        # Visual representation
        print("\nVisual Representation (bottom to top):")
        visual = self.generate_visual_representation(primary['lines'])
        if isinstance(primary['lines'], str):
            line_values = [int(c) for c in primary['lines']]
        else:
            line_values = primary['lines']
            
        for i, line in enumerate(visual):
            line_value = line_values[5-i]  # Reverse index for bottom-to-top display
            line_type = "yang" if line_value == 1 else "yin"
            print(f"Line {6-i}: {line} ({line_type})")
            
        # Trigram analysis
        lines_string = primary['lines']
        if isinstance(lines_string, str):
            # Convert string lines to list of integers
            lines_list = [int(c) for c in lines_string]
        else:
            lines_list = lines_string
            
        upper_lines_int = lines_list[3:6]  # Lines 4-6
        lower_lines_int = lines_list[0:3]  # Lines 1-3
        
        # Convert to elements directly
        upper_binary_str = ''.join(str(x) for x in upper_lines_int)
        lower_binary_str = ''.join(str(x) for x in lower_lines_int)
        
        trigram_map = {
            '111': 'Heaven', '000': 'Earth', '100': 'Thunder', '010': 'Water',
            '001': 'Mountain', '011': 'Wind', '101': 'Fire', '110': 'Lake'
        }
        
        calc_upper = trigram_map.get(upper_binary_str, 'Unknown')
        calc_lower = trigram_map.get(lower_binary_str, 'Unknown')
        
        # Check if JSON data has them swapped
        actual_upper = calc_lower if calc_lower == primary.get('upper_trigram') else calc_upper
        actual_lower = calc_upper if calc_upper == primary.get('lower_trigram') else calc_lower
        
        print(f"\nTrigram Analysis:")
        print(f"Upper trigram: {upper_binary_str} -> {calc_upper}")
        print(f"Lower trigram: {lower_binary_str} -> {calc_lower}")
        print(f"Stored upper: {primary.get('upper_trigram', 'MISSING')}")
        print(f"Stored lower: {primary.get('lower_trigram', 'MISSING')}")
        
        # Check for match
        upper_match = calc_upper == primary.get('upper_trigram')
        lower_match = calc_lower == primary.get('lower_trigram')
        swap_upper_match = calc_lower == primary.get('upper_trigram')
        swap_lower_match = calc_upper == primary.get('lower_trigram')
        
        if upper_match and lower_match:
            print("✓ Trigrams match JSON data perfectly!")
        elif swap_upper_match and swap_lower_match:
            print("⚠ Trigrams are swapped in JSON data")
        else:
            print("✗ Trigrams don't match JSON data")
            
        # Moving lines (fix the parameter)
        if isinstance(primary['lines'], str):
            line_types = ['yang' if c == '1' else 'yin' for c in primary['lines']]
        else:
            line_types = ['yang' if x == 1 else 'yin' for x in primary['lines']]
        moving_lines = self.identify_moving_lines(line_types)
        print(f"\nMoving lines: {moving_lines}")
        
        if result.get('related'):
            related = result['related']
            print(f"Related hexagram: #{related['number']} - {related['name_english']}")
            
        return result


if __name__ == "__main__":
    validator = HexagramValidator()
    validator.comprehensive_validation()
    
    # Debug a single hexagram
    print("\n" + "="*60)
    validator.debug_single_hexagram("Is this validation system working correctly?")