#!/usr/bin/env python3
"""
Test the xAI API connection to identify deployment issues.
"""

import os
import json
from openai import OpenAI

def test_xai_connection():
    """Test xAI Grok API connection"""
    try:
        api_key = os.environ.get("XAI_API_KEY")
        if not api_key:
            print("❌ XAI_API_KEY not found in environment")
            return False
        
        print(f"✓ API key found: {api_key[:10]}...")
        
        # Create client
        client = OpenAI(
            base_url="https://api.x.ai/v1",
            api_key=api_key
        )
        
        print("✓ Client created successfully")
        
        # Test simple completion
        print("Testing API call...")
        response = client.chat.completions.create(
            model="grok-2-1212",
            messages=[
                {
                    "role": "user", 
                    "content": "Hello, respond with just 'API working'"
                }
            ],
            max_tokens=10,
            timeout=10
        )
        
        result = response.choices[0].message.content
        print(f"✓ API Response: {result}")
        return True
        
    except Exception as e:
        print(f"❌ API Error: {e}")
        return False

def test_hexagram_generation():
    """Test hexagram generation without API"""
    from iching_service import IChingService
    
    try:
        service = IChingService()
        result = service.generate_hexagram()
        print(f"✓ Hexagram generation works: {result['primary']['name_english']}")
        return True
    except Exception as e:
        print(f"❌ Hexagram generation error: {e}")
        return False

if __name__ == "__main__":
    print("Testing deployment components...")
    print("=" * 50)
    
    api_works = test_xai_connection()
    hexagram_works = test_hexagram_generation()
    
    print("\n" + "=" * 50)
    if api_works and hexagram_works:
        print("✓ All systems operational")
    else:
        print("❌ Issues detected:")
        if not api_works:
            print("  - xAI API connection failed")
        if not hexagram_works:
            print("  - Hexagram generation failed")