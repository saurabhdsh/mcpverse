#!/usr/bin/env python3
"""Test the registry API directly."""

import requests
import json
import time

def test_registry():
    """Test the registry API."""
    base_url = "http://localhost:8000"
    
    print("🧪 Testing MCPify Registry API")
    print("=" * 40)
    
    # Wait for registry to start
    print("⏳ Waiting for registry to start...")
    time.sleep(3)
    
    # Test health endpoint
    try:
        response = requests.get(f"{base_url}/health")
        if response.status_code == 200:
            print("✅ Health check passed")
            print(f"   Response: {response.json()}")
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return
    except Exception as e:
        print(f"❌ Health check error: {e}")
        return
    
    # Test root endpoint
    try:
        response = requests.get(f"{base_url}/")
        if response.status_code == 200:
            print("✅ Root endpoint passed")
            print(f"   Response: {response.json()}")
        else:
            print(f"❌ Root endpoint failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Root endpoint error: {e}")
    
    # Test tools endpoint
    try:
        response = requests.get(f"{base_url}/tools")
        if response.status_code == 200:
            print("✅ Tools endpoint passed")
            data = response.json()
            print(f"   Found {data.get('total', 0)} tools")
            print(f"   Response: {json.dumps(data, indent=2)}")
        else:
            print(f"❌ Tools endpoint failed: {response.status_code}")
            print(f"   Response: {response.text}")
    except Exception as e:
        print(f"❌ Tools endpoint error: {e}")
    
    # Test frameworks endpoint
    try:
        response = requests.get(f"{base_url}/frameworks")
        if response.status_code == 200:
            print("✅ Frameworks endpoint passed")
            print(f"   Response: {response.json()}")
        else:
            print(f"❌ Frameworks endpoint failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Frameworks endpoint error: {e}")
    
    print("\n🎉 Registry test complete!")

if __name__ == "__main__":
    test_registry()
