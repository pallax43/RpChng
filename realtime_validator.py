#!/usr/bin/env python3
"""
Real-time Validation System
Monitors live divination sessions for any inconsistencies or errors
"""

import json
from iching_service import IChingService

class RealtimeValidator:
    def __init__(self):
        self.service = IChingService()
        self.issues_found = []
    
    def validate_divination_result(self, result):
        """Validate a complete divination result for any inconsistencies"""
        issues = []
        primary = result['primary']
        
        # Check 1: Verify generated lines match trigram calculations
        if 'generated_lines' in primary:
            lines = primary['generated_lines']
            upper_lines = lines[3:6]
            lower_lines = lines[0:3]
            
            trigram_map = {
                '111': 'Heaven', '000': 'Earth', '100': 'Thunder', '010': 'Water',
                '001': 'Mountain', '011': 'Wind', '101': 'Fire', '110': 'Lake'
            }
            
            upper_binary = ''.join(str(x) for x in upper_lines)
            lower_binary = ''.join(str(x) for x in lower_lines)
            
            calc_upper = trigram_map.get(upper_binary, 'Unknown')
            calc_lower = trigram_map.get(lower_binary, 'Unknown')
            
            # Check calculated vs actual_* fields
            if 'actual_upper_trigram' in primary:
                if primary['actual_upper_trigram'] != calc_upper:
                    issues.append(f"actual_upper_trigram mismatch: {primary['actual_upper_trigram']} vs calculated {calc_upper}")
            
            if 'actual_lower_trigram' in primary:
                if primary['actual_lower_trigram'] != calc_lower:
                    issues.append(f"actual_lower_trigram mismatch: {primary['actual_lower_trigram']} vs calculated {calc_lower}")
            
            # Check calculated vs stored fields
            stored_upper = primary.get('upper_trigram', 'Missing')
            stored_lower = primary.get('lower_trigram', 'Missing')
            
            if calc_upper != stored_upper:
                issues.append(f"Stored upper trigram mismatch: stored={stored_upper}, calculated={calc_upper}")
            
            if calc_lower != stored_lower:
                issues.append(f"Stored lower trigram mismatch: stored={stored_lower}, calculated={calc_lower}")
        
        # Check 2: Verify hexagram number matches trigram combination
        if 'actual_upper_trigram' in primary and 'actual_lower_trigram' in primary:
            upper = primary['actual_upper_trigram']
            lower = primary['actual_lower_trigram']
            
            correct_number = None
            for hex_num, hex_data in self.service.hexagrams.items():
                if (hex_data.get('upper_trigram') == upper and 
                    hex_data.get('lower_trigram') == lower):
                    correct_number = int(hex_num)
                    break
            
            if correct_number and correct_number != primary['number']:
                issues.append(f"Hexagram number mismatch: shows #{primary['number']} but trigrams {upper}/{lower} indicate #{correct_number}")
        
        # Check 3: Verify visual lines match stored lines
        if 'generated_lines' in primary and 'lines' in primary:
            gen_lines = primary['generated_lines']
            stored_lines = [int(c) for c in primary['lines']]
            
            if gen_lines != stored_lines:
                issues.append(f"Line mismatch: generated={gen_lines}, stored={stored_lines}")
        
        # Check 4: Related hexagram consistency (if exists)
        if result.get('related'):
            related = result['related']
            moving_lines = result.get('moving_lines', [])
            
            if 'generated_lines' in related and 'generated_lines' in primary:
                # Verify related hexagram lines are correctly transformed
                expected_related = primary['generated_lines'].copy()
                for i, moving in enumerate(moving_lines):
                    if moving:
                        expected_related[i] = 1 - expected_related[i]
                
                if related['generated_lines'] != expected_related:
                    issues.append(f"Related hexagram lines incorrect: {related['generated_lines']} vs expected {expected_related}")
        
        self.issues_found.extend(issues)
        return len(issues) == 0, issues
    
    def test_multiple_generations(self, count=10):
        """Test multiple hexagram generations for consistency"""
        print(f"=== TESTING {count} LIVE DIVINATION GENERATIONS ===")
        
        all_passed = True
        total_issues = 0
        
        for i in range(count):
            result = self.service.generate_hexagram()
            passed, issues = self.validate_divination_result(result)
            
            status = "✓" if passed else "✗"
            print(f"{status} Test {i+1}: #{result['primary']['number']} {result['primary']['name_english']}")
            
            if not passed:
                all_passed = False
                total_issues += len(issues)
                for issue in issues:
                    print(f"  - {issue}")
            else:
                # Show brief success info
                primary = result['primary']
                if 'actual_upper_trigram' in primary:
                    print(f"  Trigrams: {primary['actual_upper_trigram']}/{primary['actual_lower_trigram']}")
        
        print(f"\nSummary: {count - total_issues}/{count} passed, {total_issues} total issues")
        
        if self.issues_found:
            print("\nAll issues found:")
            for issue in self.issues_found[:10]:  # Show first 10
                print(f"  - {issue}")
        
        return all_passed
    
    def validate_specific_hexagram(self, number):
        """Validate a specific hexagram by number"""
        print(f"=== VALIDATING HEXAGRAM #{number} ===")
        
        hex_data = self.service.get_hexagram_by_number(number)
        
        # Create a mock result as if it was generated
        result = {
            'primary': hex_data.copy(),
            'moving_lines': [0] * 6,
            'related': None
        }
        
        # Add generated lines
        result['primary']['generated_lines'] = [int(c) for c in hex_data['lines']]
        
        # Trigger trigram calculation
        lines = result['primary']['generated_lines']
        upper_lines = lines[3:6]
        lower_lines = lines[0:3]
        
        trigram_map = {
            '111': 'Heaven', '000': 'Earth', '100': 'Thunder', '010': 'Water',
            '001': 'Mountain', '011': 'Wind', '101': 'Fire', '110': 'Lake'
        }
        
        upper_binary = ''.join(str(x) for x in upper_lines)
        lower_binary = ''.join(str(x) for x in lower_lines)
        
        calc_upper = trigram_map.get(upper_binary)
        calc_lower = trigram_map.get(lower_binary)
        
        result['primary']['actual_upper_trigram'] = calc_upper
        result['primary']['actual_lower_trigram'] = calc_lower
        
        passed, issues = self.validate_divination_result(result)
        
        print(f"Hexagram: {hex_data['name_english']}")
        print(f"Lines: {lines}")
        print(f"Stored trigrams: {hex_data['upper_trigram']}/{hex_data['lower_trigram']}")
        print(f"Calculated trigrams: {calc_upper}/{calc_lower}")
        print(f"Status: {'✓ PASS' if passed else '✗ FAIL'}")
        
        if issues:
            print("Issues found:")
            for issue in issues:
                print(f"  - {issue}")
        
        return passed


if __name__ == "__main__":
    validator = RealtimeValidator()
    
    # Test multiple generations
    validator.test_multiple_generations(10)
    
    # Test specific hexagrams that had historical issues
    print("\n" + "="*50)
    for num in [51, 52, 49, 55]:
        validator.validate_specific_hexagram(num)
        print()