#!/usr/bin/env python3
"""Test new domains in FivMint AI"""
import requests
import json

BASE_URL = "http://localhost:8000"

def test_domains():
    print("=" * 60)
    print("Testing FivMint AI - All 8 Domains")
    print("=" * 60)
    
    # Test health
    try:
        r = requests.get(f"{BASE_URL}/health", timeout=5)
        print(f"\n1. Health Check: {r.status_code}")
        health = r.json()
        print(f"   Models Loaded: {health.get('models_loaded', {})}")
    except Exception as e:
        print(f"   Error: {e}")
        return
    
    # Test domains endpoint
    try:
        r = requests.get(f"{BASE_URL}/v1/domains", timeout=5)
        print(f"\n2. Domains Endpoint: {r.status_code}")
        domains = r.json()
        print(f"   Available Domains: {list(domains.get('domains', {}).keys())}")
    except Exception as e:
        print(f"   Error: {e}")
    
    # Register a test user
    print("\n3. Registering test user...")
    try:
        r = requests.post(f"{BASE_URL}/auth/register", json={
            "email": f"test_{int(__import__('time').time())}@example.com",
            "password": "testpassword123",
            "full_name": "Test User"
        }, timeout=10)
        if r.status_code == 200:
            auth_data = r.json()
            token = auth_data['access_token']
            print(f"   Registered! Credits: {auth_data['user']['credits_balance']}")
        else:
            print(f"   Registration failed: {r.status_code}")
            return
    except Exception as e:
        print(f"   Error: {e}")
        return
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # Test predictions for each new domain
    test_cases = [
        {
            "domain": "healthcare",
            "intent": "patient_risk",
            "payload": {
                "patient_id": "PT-12345",
                "vitals": {"vital_score": 45, "infection_markers": 0.3},
                "patient": {"age_factor": 0.6, "comorbidity_index": 2}
            }
        },
        {
            "domain": "energy",
            "intent": "grid_failure_risk",
            "payload": {
                "grid_id": "GRID-NE-001",
                "grid": {"current_load": 82, "grid_stability": 0.88},
                "weather": {"temperature": 35, "humidity": 75}
            }
        },
        {
            "domain": "manufacturing",
            "intent": "equipment_failure",
            "payload": {
                "machine_id": "CNC-M42",
                "equipment": {"age_years": 6, "vibration_level": 75, "runtime_hours": 8500},
                "production": {"error_rate": 0.04, "quality_score": 0.92}
            }
        },
        {
            "domain": "retail",
            "intent": "churn_risk",
            "payload": {
                "customer_id": "CUST-789",
                "customer": {"tenure_years": 1.5, "purchase_frequency": 3, "avg_order_value": 85},
                "behavior": {"days_since_purchase": 45, "cart_abandonment_rate": 0.65}
            }
        },
        {
            "domain": "agriculture",
            "intent": "crop_yield",
            "payload": {
                "field_id": "FIELD-A7",
                "soil": {"moisture": 42, "ph": 6.2, "fertilizer_level": 0.6},
                "weather": {"temperature_avg": 28, "rainfall_forecast": 8},
                "crop": {"growth_stage": 0.7, "pest_pressure": 0.35}
            }
        }
    ]
    
    print("\n4. Testing New Domain Predictions:")
    print("-" * 60)
    
    for i, test in enumerate(test_cases, 1):
        try:
            r = requests.post(
                f"{BASE_URL}/v1/predict",
                headers=headers,
                json={
                    "domain": test["domain"],
                    "intent": test["intent"],
                    "window_minutes": 5,
                    "payload": test["payload"]
                },
                timeout=10
            )
            
            if r.status_code == 200:
                result = r.json()
                print(f"\n   {test['domain'].upper()} - {test['intent']}:")
                print(f"      Probability: {result['probability']:.2%}")
                print(f"      Confidence:  {result['confidence']:.2%}")
                print(f"      Action:      {result['recommended_action']}")
                print(f"      Latency:     {result['latency_ms']}ms")
            else:
                print(f"\n   {test['domain']}: FAILED ({r.status_code})")
                print(f"      {r.text[:200]}")
        except Exception as e:
            print(f"\n   {test['domain']}: ERROR - {e}")
    
    print("\n" + "=" * 60)
    print("All tests completed!")
    print("=" * 60)

if __name__ == "__main__":
    test_domains()
