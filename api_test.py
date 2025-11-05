import requests
import json

# Test registration
register_data = {
    "email": "api_test@example.com",
    "password": "testpassword",
    "full_name": "API Test User"
}

try:
    response = requests.post(
        "http://localhost:8000/api/auth/register/",
        json=register_data,
        headers={"Content-Type": "application/json"}
    )
    print(f"Registration Status: {response.status_code}")
    print(f"Registration Response: {response.json()}")
except Exception as e:
    print(f"Registration Error: {e}")

# Test login
login_data = {
    "email": "api_test@example.com",
    "password": "testpassword"
}

try:
    response = requests.post(
        "http://localhost:8000/api/auth/login/",
        json=login_data,
        headers={"Content-Type": "application/json"}
    )
    print(f"Login Status: {response.status_code}")
    print(f"Login Response: {response.json()}")
    
    if response.status_code == 200:
        token = response.json()["access_token"]
        print(f"Token: {token[:20]}...")
        
        # Test authenticated endpoint
        try:
            response = requests.get(
                "http://localhost:8000/api/auth/me",
                headers={"Authorization": f"Bearer {token}"}
            )
            print(f"Auth Me Status: {response.status_code}")
            print(f"Auth Me Response: {response.json()}")
        except Exception as e:
            print(f"Auth Me Error: {e}")
            
        # Test chatbot listing
        try:
            response = requests.get(
                "http://localhost:8000/api/chatbots/",
                headers={"Authorization": f"Bearer {token}"}
            )
            print(f"Chatbots List Status: {response.status_code}")
            print(f"Chatbots List Response: {response.json()}")
        except Exception as e:
            print(f"Chatbots List Error: {e}")
            
except Exception as e:
    print(f"Login Error: {e}")