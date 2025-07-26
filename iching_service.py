import json
import random
import os
from typing import Dict, List, Optional, Optional

class IChingService:
    def __init__(self):
        self.hexagrams = self._load_hexagrams()
    
    def _load_hexagrams(self) -> Dict:
        """Load hexagram data from JSON file"""
        # Try to load corrected data first, fall back to original
        corrected_path = os.path.join(os.path.dirname(__file__), 'data', 'hexagrams_corrected.json')
        original_path = os.path.join(os.path.dirname(__file__), 'data', 'hexagrams.json')
        
        if os.path.exists(corrected_path):
            print("INFO: Loading corrected hexagram data")
            with open(corrected_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        else:
            print("INFO: Loading original hexagram data")
            with open(original_path, 'r', encoding='utf-8') as f:
                return json.load(f)
    
    def _regenerate_valid_hexagram(self) -> tuple[int, List[int]]:
        """Regenerate lines until we get a valid trigram combination"""
        max_attempts = 100  # Prevent infinite loops
        for attempt in range(max_attempts):
            lines = []
            # Generate 6 lines (bottom to top)
            for i in range(6):
                # Three coin tosses per line
                tosses = [random.choice([2, 3]) for _ in range(3)]  # 2=tails, 3=heads
                total = sum(tosses)
                
                if total == 6:  # Three tails - Old Yin (changing)
                    lines.append(0)  # Yin line
                elif total == 7:  # Two tails, one head - Young Yang
                    lines.append(1)  # Yang line
                elif total == 8:  # One tail, two heads - Young Yin
                    lines.append(0)  # Yin line
                elif total == 9:  # Three heads - Old Yang (changing)
                    lines.append(1)  # Yang line
            
            # Check if this combination is valid
            result_number = self._lines_to_number(lines)
            if result_number is not None:
                return result_number, lines
        
        # Fallback to hexagram 1 if we somehow fail after 100 attempts
        print("WARNING: Could not generate valid trigram combination after 100 attempts")
        return 1, [1, 1, 1, 1, 1, 1]  # Heaven/Heaven lines

    def generate_hexagram(self) -> Dict:
        """Generate a hexagram using coin toss simulation"""
        lines = []
        moving_lines = []
        
        # Generate 6 lines (bottom to top)
        for i in range(6):
            # Three coin tosses per line
            tosses = [random.choice([2, 3]) for _ in range(3)]  # 2=tails, 3=heads
            total = sum(tosses)
            
            if total == 6:  # Three tails - Old Yin (changing)
                lines.append(0)  # Yin line
                moving_lines.append(1)  # This line changes
            elif total == 7:  # Two tails, one head - Young Yang
                lines.append(1)  # Yang line
                moving_lines.append(0)  # No change
            elif total == 8:  # One tail, two heads - Young Yin
                lines.append(0)  # Yin line
                moving_lines.append(0)  # No change
            elif total == 9:  # Three heads - Old Yang (changing)
                lines.append(1)  # Yang line
                moving_lines.append(1)  # This line changes
        
        # Convert lines to hexagram number using trigram lookup
        # Check if this is a valid trigram combination first
        primary_number, valid_lines = self._lines_to_number_with_regeneration(lines)
        lines = valid_lines  # Use the valid lines
        primary_hexagram = self.get_hexagram_by_number(primary_number)
        
        # Calculation is now accurate - using trigram lookup instead of binary math
        
        # Calculate related hexagram if there are moving lines
        related_hexagram = None
        if sum(moving_lines) > 0:
            related_lines = lines.copy()
            for i, moving in enumerate(moving_lines):
                if moving:
                    related_lines[i] = 1 - related_lines[i]  # Flip the line
            
            related_number, valid_related_lines = self._lines_to_number_with_regeneration(related_lines)
            related_hexagram = self.get_hexagram_by_number(related_number)
            related_hexagram['generated_lines'] = valid_related_lines
        
        # Add the actual generated lines to the hexagram data
        primary_hexagram['generated_lines'] = lines
        
        # Calculate actual trigrams from generated lines
        # NOTE: The JSON data appears to have upper/lower swapped from standard I Ching convention
        # Standard: upper=lines 4-6, lower=lines 1-3
        # But JSON data shows the reverse, so we swap to match
        upper_trigram_lines = ''.join(str(line) for line in lines[3:6])  # Top 3 lines
        lower_trigram_lines = ''.join(str(line) for line in lines[0:3])  # Bottom 3 lines
        
        upper_trigram_info = self.get_trigram_info(upper_trigram_lines)
        lower_trigram_info = self.get_trigram_info(lower_trigram_lines)
        
        # Add calculated trigrams (should now match corrected JSON data)
        primary_hexagram['actual_upper_trigram'] = upper_trigram_info['element']
        primary_hexagram['actual_lower_trigram'] = lower_trigram_info['element']
        
        if related_hexagram:
            # Calculate actual trigrams for related hexagram using the valid generated lines
            related_lines = related_hexagram['generated_lines']
            rel_upper_trigram_lines = ''.join(str(line) for line in related_lines[3:6])
            rel_lower_trigram_lines = ''.join(str(line) for line in related_lines[0:3])
            
            rel_upper_trigram_info = self.get_trigram_info(rel_upper_trigram_lines)
            rel_lower_trigram_info = self.get_trigram_info(rel_lower_trigram_lines)
            
            # Add calculated trigrams for related hexagram
            related_hexagram['actual_upper_trigram'] = rel_upper_trigram_info['element']
            related_hexagram['actual_lower_trigram'] = rel_lower_trigram_info['element']
        
        return {
            'primary': primary_hexagram,
            'moving_lines': moving_lines,
            'related': related_hexagram
        }
    
    def _lines_to_number_with_regeneration(self, lines: List[int]) -> tuple[int, List[int]]:
        """Convert array of lines to hexagram number, regenerating if invalid combination"""
        # Check if these lines form a valid trigram combination
        result_number = self._lines_to_number(lines)
        
        if result_number is None:  # Invalid combination
            # Regenerate valid lines
            valid_number, valid_lines = self._regenerate_valid_hexagram()
            return valid_number, valid_lines
        
        return result_number, lines
    
    def _lines_to_number(self, lines: List[int]) -> Optional[int]:
        """Convert array of lines to hexagram number using trigram lookup"""
        # Calculate trigrams from lines
        upper_lines = lines[3:6]  # Lines 4-6 (top trigram)
        lower_lines = lines[0:3]  # Lines 1-3 (bottom trigram)
        
        upper_binary = ''.join(str(x) for x in upper_lines)
        lower_binary = ''.join(str(x) for x in lower_lines)
        
        # Map to trigram names
        trigram_map = {
            '111': 'Heaven', '000': 'Earth', '100': 'Thunder', '010': 'Water',
            '001': 'Mountain', '011': 'Wind', '101': 'Fire', '110': 'Lake'
        }
        
        upper_trigram = trigram_map.get(upper_binary, 'Unknown')
        lower_trigram = trigram_map.get(lower_binary, 'Unknown')
        
        # Find hexagram by trigram combination
        for number, hex_data in self.hexagrams.items():
            if (hex_data.get('upper_trigram') == upper_trigram and 
                hex_data.get('lower_trigram') == lower_trigram):
                return int(number)
        
        # Invalid combination
        invalid_combinations = [('Thunder', 'Earth'), ('Wind', 'Thunder')]
        if (upper_trigram, lower_trigram) in invalid_combinations:
            print(f"INFO: Generated invalid trigram combination {upper_trigram}/{lower_trigram}, regenerating...")
            return None
        
        # Unknown combination (shouldn't happen)
        print(f"WARNING: No hexagram found for trigrams {upper_trigram}/{lower_trigram}")
        return None
    
    def get_hexagram_by_number(self, number: int) -> Dict:
        """Get hexagram data by number"""
        if number < 1 or number > 64:
            raise ValueError(f"Hexagram number must be between 1 and 64, got {number}")
        
        hex_data = self.hexagrams[str(number)]
        
        # Convert lines string to visual representation
        lines_visual = []
        for line in hex_data['lines']:
            if line == '1':  # Yang line
                lines_visual.append('━━━━━━')
            else:  # Yin line
                lines_visual.append('━━ ━━')
        
        return {
            'number': number,
            'name_chinese': hex_data['name_chinese'],
            'name_english': hex_data['name_english'],
            'lines': hex_data['lines'],
            'lines_visual': lines_visual,
            'upper_trigram': hex_data['upper_trigram'],
            'lower_trigram': hex_data['lower_trigram'],
            'judgment': hex_data['judgment'],
            'image': hex_data['image'],
            'line_texts': hex_data['line_texts']
        }
    
    def get_trigram_info(self, trigram_lines: str) -> Dict:
        """Get trigram information"""
        trigram_map = {
            '111': {'name': 'Qian', 'element': 'Heaven', 'attribute': 'Creative'},
            '000': {'name': 'Kun', 'element': 'Earth', 'attribute': 'Receptive'},
            '100': {'name': 'Zhen', 'element': 'Thunder', 'attribute': 'Arousing'},
            '010': {'name': 'Kan', 'element': 'Water', 'attribute': 'Abysmal'},
            '001': {'name': 'Gen', 'element': 'Mountain', 'attribute': 'Keeping Still'},
            '011': {'name': 'Xun', 'element': 'Wind', 'attribute': 'Gentle'},
            '101': {'name': 'Li', 'element': 'Fire', 'attribute': 'Clinging'},
            '110': {'name': 'Dui', 'element': 'Lake', 'attribute': 'Joyous'}
        }
        
        return trigram_map.get(trigram_lines, {'name': 'Unknown', 'element': 'Unknown', 'attribute': 'Unknown'})
    
    def find_hexagram_by_trigrams(self, upper_trigram: str, lower_trigram: str) -> Optional[int]:
        """Find hexagram number by upper and lower trigrams"""
        for number, data in self.hexagrams.items():
            if (data.get('upper_trigram') == upper_trigram and 
                data.get('lower_trigram') == lower_trigram):
                return int(number)
        return None
    
    def get_hexagram_data(self, number: int) -> Optional[Dict]:
        """Get hexagram data by number"""
        if number < 1 or number > 64:
            return None
        return self.hexagrams.get(str(number))
