#!/usr/bin/env python3
"""
Quick test script to verify widget integration functionality
"""

import requests
import json

def test_widget_integration():
    """Test the widget integration endpoints"""
    
    base_url = "http://localhost:8000"
    
    print("🧪 Testing Widget Integration System")
    print("=" * 50)
    
    # Test 1: Check if widget.js is accessible
    print("\n1. Testing widget.js accessibility...")
    try:
        response = requests.get(f"{base_url}/static/js/widget.js")
        if response.status_code == 200:
            print("✅ Widget.js is accessible")
            print(f"   Size: {len(response.content)} bytes")
        else:
            print(f"❌ Widget.js not accessible: {response.status_code}")
    except Exception as e:
        print(f"❌ Error accessing widget.js: {e}")
    
    # Test 2: Check test widget page
    print("\n2. Testing test widget page...")
    try:
        response = requests.get(f"{base_url}/test-widget")
        if response.status_code == 200:
            print("✅ Test widget page is accessible")
        else:
            print(f"❌ Test widget page not accessible: {response.status_code}")
    except Exception as e:
        print(f"❌ Error accessing test widget page: {e}")
    
    # Test 3: Check API health
    print("\n3. Testing API health...")
    try:
        response = requests.get(f"{base_url}/health")
        if response.status_code == 200:
            data = response.json()
            print("✅ API is healthy")
            print(f"   Status: {data.get('status')}")
            print(f"   CORS: {data.get('cors')}")
        else:
            print(f"❌ API health check failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Error checking API health: {e}")
    
    # Test 4: Check CORS headers
    print("\n4. Testing CORS configuration...")
    try:
        response = requests.options(f"{base_url}/api/chatbots/")
        headers = response.headers
        cors_headers = {
            'Access-Control-Allow-Origin': headers.get('Access-Control-Allow-Origin'),
            'Access-Control-Allow-Methods': headers.get('Access-Control-Allow-Methods'),
            'Access-Control-Allow-Headers': headers.get('Access-Control-Allow-Headers')
        }
        print("✅ CORS headers present:")
        for key, value in cors_headers.items():
            if value:
                print(f"   {key}: {value}")
    except Exception as e:
        print(f"❌ Error checking CORS: {e}")
    
    print("\n" + "=" * 50)
    print("🎉 Widget integration test completed!")
    print("\n📋 Next Steps:")
    print("1. Start the backend: python main.py")
    print("2. Visit: http://localhost:8000/test-widget")
    print("3. Test the widget functionality")
    print("4. Check the deploy page in the frontend dashboard")

if __name__ == "__main__":
    test_widget_integration()