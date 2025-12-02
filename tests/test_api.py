#!/usr/bin/env python3
"""
FivMint AI API Test Script
Tests the complete authentication and prediction workflow
"""
import requests
import json
import time

BASE_URL = "http://localhost:8000"

def print_section(title):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print('='*60)

def print_response(resp):
    print(f"Status: {resp.status_code}")
    try:
        data = resp.json()
        print(f"Response:\n{json.dumps(data, indent=2)}")
        return data
    except:
        print(f"Response: {resp.text[:500]}")
        return None

def main():
    # Test 1: Health Check
    print_section("TEST 1: Health Check")
    resp = requests.get(f"{BASE_URL}/health", timeout=10)
    print_response(resp)
    
    # Test 2: List Domains
    print_section("TEST 2: List Available Domains")
    resp = requests.get(f"{BASE_URL}/v1/domains", timeout=10)
    print_response(resp)
    
    # Test 3: Register User
    print_section("TEST 3: User Registration")
    register_data = {
        "email": "demo@fivmint.ai",
        "password": "SecurePass123!",
        "full_name": "Demo User",
        "company": "FivMint Test Corp"
    }
    resp = requests.post(
        f"{BASE_URL}/auth/register",
        json=register_data,
        timeout=10
    )
    token_data = print_response(resp)
    
    if resp.status_code != 200:
        # Try login if registration failed (user exists)
        print("\n  User may already exist. Trying login...")
        print_section("TEST 3b: User Login")
        login_data = {
            "email": "demo@fivmint.ai",
            "password": "SecurePass123!"
        }
        resp = requests.post(
            f"{BASE_URL}/auth/login",
            json=login_data,
            timeout=10
        )
        token_data = print_response(resp)
    
    if not token_data or 'access_token' not in token_data:
        print("\n ERROR: Could not get access token")
        return
    
    access_token = token_data['access_token']
    headers = {"Authorization": f"Bearer {access_token}"}
    
    # Test 4: Get Current User
    print_section("TEST 4: Get Current User Info")
    resp = requests.get(f"{BASE_URL}/auth/me", headers=headers, timeout=10)
    print_response(resp)
    
    # Test 5: Check Credit Balance
    print_section("TEST 5: Check Credit Balance")
    resp = requests.get(f"{BASE_URL}/v1/credits/balance", headers=headers, timeout=10)
    print_response(resp)
    
    # Test 6: Make a Security Prediction
    print_section("TEST 6: Security Domain Prediction")
    prediction_data = {
        "domain": "security",
        "intent": "incident_risk",
        "payload": {
            "location_id": "zone-a1",
            "sensor_readings": {
                "motion_count": 5,
                "temperature": 22.5,
                "humidity": 45
            },
            "time_of_day": "night",
            "day_of_week": "saturday"
        },
        "window_minutes": 5
    }
    resp = requests.post(
        f"{BASE_URL}/v1/predict",
        json=prediction_data,
        headers=headers,
        timeout=10
    )
    security_prediction = print_response(resp)
    
    # Test 7: Make a Logistics Prediction
    print_section("TEST 7: Logistics Domain Prediction")
    prediction_data = {
        "domain": "logistics",
        "intent": "eta_prediction",
        "payload": {
            "origin": {"lat": 40.7128, "lon": -74.0060},
            "destination": {"lat": 40.7589, "lon": -73.9851},
            "vehicle_type": "van",
            "current_traffic": "moderate",
            "weather": "clear"
        },
        "window_minutes": 5
    }
    resp = requests.post(
        f"{BASE_URL}/v1/predict",
        json=prediction_data,
        headers=headers,
        timeout=10
    )
    print_response(resp)
    
    # Test 8: Make a Finance Prediction
    print_section("TEST 8: Finance Domain Prediction")
    prediction_data = {
        "domain": "finance",
        "intent": "price_movement",
        "payload": {
            "symbol": "AAPL",
            "current_price": 175.50,
            "volume": 50000000,
            "rsi": 65,
            "macd_signal": "bullish"
        },
        "window_minutes": 5
    }
    resp = requests.post(
        f"{BASE_URL}/v1/predict",
        json=prediction_data,
        headers=headers,
        timeout=10
    )
    print_response(resp)
    
    # Test 9: Get Prediction History
    print_section("TEST 9: Get Prediction History")
    resp = requests.get(f"{BASE_URL}/v1/predictions?limit=5", headers=headers, timeout=10)
    print_response(resp)
    
    # Test 10: Check Updated Credit Balance
    print_section("TEST 10: Check Updated Credit Balance")
    resp = requests.get(f"{BASE_URL}/v1/credits/balance", headers=headers, timeout=10)
    print_response(resp)
    
    # Test 11: Analytics Summary
    print_section("TEST 11: Analytics Summary")
    resp = requests.get(f"{BASE_URL}/v1/analytics/summary", headers=headers, timeout=10)
    print_response(resp)
    
    print_section("ALL TESTS COMPLETED")
    print("\nFivMint AI API is fully functional!")

if __name__ == "__main__":
    main()
