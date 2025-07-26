#!/usr/bin/env python3
"""
Test the deployed I Ching app to identify issues
"""
import requests
import time
import sys

def test_deployed_app():
    """Test the deployed app functionality"""
    
    # Test URLs
    base_url = "https://i-ching-oracle-AndreasCarter.replit.app"
    
    print("Testing deployed I Ching Oracle app...")
    print("=" * 50)
    
    # Test 1: Homepage accessibility
    print("1. Testing homepage...")
    try:
        response = requests.get(f"{base_url}/", timeout=10)
        if response.status_code == 200:
            print("✓ Homepage loads successfully")
        else:
            print(f"❌ Homepage returned status {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Homepage failed: {e}")
        return False
    
    # Test 2: Divination page GET
    print("\n2. Testing divination page GET...")
    try:
        response = requests.get(f"{base_url}/divination", timeout=10)
        if response.status_code == 200:
            print("✓ Divination page loads successfully")
        else:
            print(f"❌ Divination page returned status {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Divination page failed: {e}")
        return False
    
    # Test 3: Divination POST (the critical test)
    print("\n3. Testing divination POST request...")
    try:
        start_time = time.time()
        
        session = requests.Session()
        
        # First get the page to establish session
        session.get(f"{base_url}/divination", timeout=10)
        
        # Then submit the form
        data = {'question': 'Test question for deployment verification'}
        
        print("   Submitting divination request...")
        response = session.post(
            f"{base_url}/divination", 
            data=data,
            timeout=60,  # Extended timeout for AI processing
            headers={
                'Content-Type': 'application/x-www-form-urlencoded',
                'User-Agent': 'Mozilla/5.0 (compatible; Test/1.0)'
            }
        )
        
        elapsed = time.time() - start_time
        print(f"   Request completed in {elapsed:.1f} seconds")
        
        if response.status_code == 200:
            # Check if we got a proper divination result
            if "Your I Ching Reading" in response.text:
                print("✓ Divination request successful!")
                print("✓ Got proper I Ching reading response")
                return True
            else:
                print("❌ Got response but no divination content")
                print("Response preview:", response.text[:200])
                return False
        else:
            print(f"❌ Divination POST returned status {response.status_code}")
            print("Response:", response.text[:200])
            return False
            
    except requests.exceptions.Timeout:
        print("❌ Divination request timed out (>60 seconds)")
        return False
    except Exception as e:
        print(f"❌ Divination request failed: {e}")
        return False

if __name__ == "__main__":
    success = test_deployed_app()
    
    print("\n" + "=" * 50)
    if success:
        print("🎉 ALL TESTS PASSED - Deployed app is working!")
    else:
        print("❌ TESTS FAILED - Deployed app has issues")
        sys.exit(1)