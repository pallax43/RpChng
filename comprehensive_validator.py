#!/usr/bin/env python3
"""
Comprehensive I Ching validation system to identify and fix data integrity issues.
"""

import json
import os
from iching_service import IChingService

class ComprehensiveValidator:
    def __init__(self):
        self.service = IChingService()
        self.issues_found = []
        
    def validate_all_hexagrams(self):
        """Validate all 64 hexagrams for data consistency."""
        print("=" * 60)
        print("COMPREHENSIVE HEXAGRAM VALIDATION")
        print("=" * 60)
        
        all_passed = True
        
        # Test 1: Validate each stored hexagram
        print("\n=== TESTING ALL 64 HEXAGRAMS ===")
        for i in range(1, 65):
            passed = self.validate_single_hexagram(i)
            if not passed:
                all_passed = False
        
        # Test 2: Test trigram-to-hexagram mapping
        print("\n=== TESTING TRIGRAM COMBINATIONS ===")
        trigram_passed = self.validate_trigram_combinations()
        if not trigram_passed:
            all_passed = False
        
        # Test 3: Test hexagram generation consistency
        print("\n=== TESTING GENERATION CONSISTENCY ===")
        gen_passed = self.validate_generation_consistency()
        if not gen_passed:
            all_passed = False
        
        # Summary
        print("\n" + "=" * 60)
        print("VALIDATION SUMMARY")
        print("=" * 60)
        
        if all_passed:
            print("✓ ALL VALIDATIONS PASSED")
        else:
            print("✗ VALIDATION FAILURES DETECTED")
            print(f"\nIssues found: {len(self.issues_found)}")
            for issue in self.issues_found:
                print(f"  • {issue}")
        
        return all_passed
    
    def validate_single_hexagram(self, number):
        """Validate a single hexagram for internal consistency."""
        try:
            hex_data = self.service.hexagrams[str(number)]
            lines = hex_data['lines']
            
            # Convert lines to numeric
            line_values = [int(c) for c in lines]
            
            # Calculate trigrams from lines
            upper_lines = line_values[3:6]  # Lines 4-6
            lower_lines = line_values[0:3]  # Lines 1-3
            
            # Calculate binary representation
            upper_binary = ''.join(str(x) for x in upper_lines)
            lower_binary = ''.join(str(x) for x in lower_lines)
            
            # Map to trigram names
            trigram_map = {
                '111': 'Heaven', '000': 'Earth', '100': 'Thunder', '010': 'Water',
                '001': 'Mountain', '011': 'Wind', '101': 'Fire', '110': 'Lake'
            }
            
            calc_upper = trigram_map.get(upper_binary, 'Unknown')
            calc_lower = trigram_map.get(lower_binary, 'Unknown')
            
            # Get stored trigrams
            stored_upper = hex_data.get('upper_trigram', 'Missing')
            stored_lower = hex_data.get('lower_trigram', 'Missing')
            
            # Check consistency
            perfect_match = (calc_upper == stored_upper and calc_lower == stored_lower)
            swapped_match = (calc_upper == stored_lower and calc_lower == stored_upper)
            
            if perfect_match:
                status = "✓"
            elif swapped_match:
                status = "⚠"
                self.issues_found.append(f"Hexagram {number}: Trigrams swapped")
            else:
                status = "✗"
                self.issues_found.append(f"Hexagram {number}: Trigrams inconsistent")
            
            print(f"{status} #{number:2d} {hex_data['name_english']:25} | "
                  f"Lines: {lines} | "
                  f"Calc: {calc_upper}/{calc_lower} | "
                  f"Stored: {stored_upper}/{stored_lower}")
            
            return perfect_match
            
        except Exception as e:
            print(f"✗ #{number}: ERROR - {str(e)}")
            self.issues_found.append(f"Hexagram {number}: Validation error")
            return False
    
    def validate_trigram_combinations(self):
        """Validate that all possible trigram combinations have corresponding hexagrams."""
        trigrams = ['Heaven', 'Earth', 'Thunder', 'Water', 'Mountain', 'Wind', 'Fire', 'Lake']
        all_passed = True
        
        found_combinations = set()
        
        # Check each hexagram's trigram combination
        for number, hex_data in self.service.hexagrams.items():
            upper = hex_data.get('upper_trigram')
            lower = hex_data.get('lower_trigram')
            if upper and lower:
                combo = f"{upper}/{lower}"
                if combo in found_combinations:
                    print(f"✗ Duplicate combination: {combo} (Hexagram {number})")
                    self.issues_found.append(f"Duplicate trigram combination: {combo}")
                    all_passed = False
                else:
                    found_combinations.add(combo)
        
        # Check for missing combinations
        expected_total = 8 * 8  # 64 possible combinations
        if len(found_combinations) != expected_total:
            print(f"✗ Expected 64 unique combinations, found {len(found_combinations)}")
            self.issues_found.append(f"Missing trigram combinations")
            all_passed = False
        else:
            print(f"✓ All 64 trigram combinations found")
        
        return all_passed
    
    def validate_generation_consistency(self, num_tests=10):
        """Test that hexagram generation produces consistent results."""
        all_passed = True
        
        for i in range(num_tests):
            result = self.service.generate_hexagram()
            primary = result['primary']
            
            # Get generated lines
            generated_lines = primary.get('generated_lines', primary['lines'])
            if isinstance(generated_lines, str):
                line_values = [int(c) for c in generated_lines]
            else:
                line_values = generated_lines
            
            # Calculate expected hexagram number
            expected_number = self._calculate_hexagram_number(line_values)
            actual_number = primary['number']
            
            if expected_number != actual_number:
                print(f"✗ Generation test {i+1}: Expected #{expected_number}, got #{actual_number}")
                print(f"  Lines: {line_values}")
                self.issues_found.append(f"Generation inconsistency: test {i+1}")
                all_passed = False
            else:
                print(f"✓ Generation test {i+1}: Consistent")
        
        return all_passed
    
    def _calculate_hexagram_number(self, lines):
        """Calculate hexagram number from line values."""
        # Lines are stored bottom to top, but calculation is top to bottom
        binary_str = ''.join(str(line) for line in reversed(lines))
        binary_value = int(binary_str, 2)
        return binary_value + 1  # Hexagrams are numbered 1-64

if __name__ == "__main__":
    validator = ComprehensiveValidator()
    validator.validate_all_hexagrams()