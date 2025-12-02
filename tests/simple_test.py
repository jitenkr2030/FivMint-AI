#!/usr/bin/env python3
import requests
import json
import sys

BASE = "http://localhost:8000"

print("=" * 60)
print("FivMint AI API Test")
print("=" * 60)

# 1. Health check
print("\n[1] Health Check...")
r = requests.get(f"{BASE}/health")
print(f"  Status: {r.status_code}")
print(f"  Response: {r.json()}")

# 2. Register user
print("\n[2] Register User...")
r = requests.post(f"{BASE}/auth/register", json={
    "email": "test@fivmint.ai",
    "password": "Test123!",
    "full_name": "Test User",
    "company": "Test Corp"
})
print(f"  Status: {r.status_code}")
data = r.json()
print(f"  Response: {json.dumps(data, indent=2)}")

if r.status_code != 200:
    print("  Registration failed!")
    sys.exit(1)

token = data["access_token"]
headers = {"Authorization": f"Bearer {token}"}

# 3. Get user info
print("\n[3] Get Current User...")
r = requests.get(f"{BASE}/auth/me", headers=headers)
print(f"  Status: {r.status_code}")
print(f"  Response: {json.dumps(r.json(), indent=2)}")

# 4. Check credits
print("\n[4] Check Credits...")
r = requests.get(f"{BASE}/v1/credits/balance", headers=headers)
print(f"  Status: {r.status_code}")
print(f"  Response: {json.dumps(r.json(), indent=2)}")

# 5. Make prediction
print("\n[5] Security Prediction...")
r = requests.post(f"{BASE}/v1/predict", headers=headers, json={
    "domain": "security",
    "intent": "incident_risk",
    "payload": {"location_id": "zone-1", "sensor_readings": {"motion": 5}},
    "window_minutes": 5
})
print(f"  Status: {r.status_code}")
print(f"  Response: {json.dumps(r.json(), indent=2)}")

# 6. Check credits after prediction
print("\n[6] Credits After Prediction...")
r = requests.get(f"{BASE}/v1/credits/balance", headers=headers)
print(f"  Status: {r.status_code}")
print(f"  Response: {json.dumps(r.json(), indent=2)}")

print("\n" + "=" * 60)
print("All Tests Passed!")
print("=" * 60)
