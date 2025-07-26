import os
import json
import logging
from openai import OpenAI
from typing import Dict, List, Optional

# Testing mode - set to True to disable API calls for faster testing
TESTING_MODE = True  # Temporarily enabled for fast preview testing

class OpenAIService:
    def __init__(self):
        # Try xAI first, then fallback to OpenAI
        self.xai_api_key = os.environ.get("XAI_API_KEY")
        self.openai_api_key = os.environ.get("OPENAI_API_KEY")
        
        if self.xai_api_key:
            # Use xAI Grok
            self.client = OpenAI(
                base_url="https://api.x.ai/v1",
                api_key=self.xai_api_key
            )
            self.model = "grok-2-1212"
            self.provider = "xAI Grok"
            logging.info("Using xAI Grok for AI interpretations")
        elif self.openai_api_key:
            # Use OpenAI
            self.client = OpenAI(api_key=self.openai_api_key)
            self.model = "gpt-4o"
            self.provider = "OpenAI"
            logging.info("Using OpenAI GPT-4o for AI interpretations")
        else:
            logging.warning("No AI API key found in environment variables")
            self.client = None
            self.model = None
            self.provider = None
    
    def get_interpretation(self, question: str, primary_hexagram: Dict, 
                          moving_lines: List[int], related_hexagram: Optional[Dict] = None) -> str:
        """Generate personalized I Ching interpretation using OpenAI"""
        
        # If in testing mode, return quick fallback interpretation
        if TESTING_MODE:
            logging.info("TESTING_MODE enabled - using fallback interpretation")
            return self._fallback_interpretation(primary_hexagram, moving_lines, related_hexagram)
        
        if not self.client or not self.model:
            return self._fallback_interpretation(primary_hexagram, moving_lines, related_hexagram)
        
        try:
            # Construct the prompt
            prompt = self._build_interpretation_prompt(question, primary_hexagram, moving_lines, related_hexagram)
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": f"You are a wise I Ching interpreter powered by {self.provider} with deep knowledge of ancient Chinese philosophy and modern psychology. Provide thoughtful, nuanced interpretations that blend traditional wisdom with practical, contemporary guidance. Your interpretations should be insightful, respectful of the tradition, and genuinely helpful to the seeker."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                max_tokens=1500,
                temperature=0.7,
                timeout=30  # Add 30 second timeout to prevent hanging
            )
            
            content = response.choices[0].message.content
            return content.strip() if content else ""
            
        except Exception as e:
            logging.error(f"AI API error: {str(e)}")
            return self._fallback_interpretation(primary_hexagram, moving_lines, related_hexagram)
    
    def _build_interpretation_prompt(self, question: str, primary_hexagram: Dict, 
                                   moving_lines: List[int], related_hexagram: Optional[Dict] = None) -> str:
        """Build the prompt for OpenAI interpretation"""
        
        moving_lines_text = ""
        if sum(moving_lines) > 0:
            moving_positions = [i+1 for i, moving in enumerate(moving_lines) if moving]
            moving_lines_text = f"\n\nMoving Lines: Lines {', '.join(map(str, moving_positions))} are changing."
            if related_hexagram:
                moving_lines_text += f" This transforms the hexagram into {related_hexagram['name_english']} ({related_hexagram['name_chinese']})."
        
        prompt = f"""Please provide a comprehensive I Ching interpretation for this divination:

Question: "{question}"

Primary Hexagram: {primary_hexagram['name_english']} ({primary_hexagram['name_chinese']}) - Hexagram {primary_hexagram['number']}

Traditional Judgment: {primary_hexagram['judgment']}
Traditional Image: {primary_hexagram['image']}

Trigrams:
- Upper Trigram: {primary_hexagram['upper_trigram']}
- Lower Trigram: {primary_hexagram['lower_trigram']}

{moving_lines_text}

Please provide an interpretation that:
1. Addresses the specific question asked
2. Explains the meaning of the hexagram in context
3. Incorporates the traditional judgment and image symbolism
4. If there are moving lines, explains their significance and the transformation
5. Offers practical, actionable guidance
6. Uses accessible, modern language while respecting the ancient wisdom
7. Provides hope and constructive direction

Structure your response with clear sections and make it personally relevant to the question asked."""

        return prompt
    
    def _fallback_interpretation(self, primary_hexagram: Dict, moving_lines: List[int], 
                               related_hexagram: Optional[Dict] = None) -> str:
        """Provide a basic interpretation when OpenAI is unavailable"""
        
        chinese_name = primary_hexagram.get('name_chinese', '')
        interpretation = f"**{primary_hexagram['name_english']} ({chinese_name})**\n\n"
        interpretation += f"**Traditional Judgment:** {primary_hexagram['judgment']}\n\n"
        interpretation += f"**Traditional Image:** {primary_hexagram['image']}\n\n"
        
        if sum(moving_lines) > 0:
            moving_positions = [i+1 for i, moving in enumerate(moving_lines) if moving]
            interpretation += f"**Moving Lines:** Lines {', '.join(map(str, moving_positions))} are changing, "
            if related_hexagram:
                interpretation += f"transforming this hexagram into {related_hexagram['name_english']} ({related_hexagram['name_chinese']}).\n\n"
        
        interpretation += "**Note:** AI interpretation is currently unavailable. Please refer to traditional I Ching texts for detailed guidance, or check that your AI API key is properly configured."
        
        return interpretation
