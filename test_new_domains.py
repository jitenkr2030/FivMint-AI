#!/usr/bin/env python3
"""
Test script for the 5 new prediction domains
"""
import requests
import json

BASE_URL = "http://localhost:8000"

def test_health():
    """Check health endpoint"""
    response = requests.get(f"{BASE_URL}/health")
    data = response.json()
    print(f"✅ Health: {data['status']}")
    print(f"   Models loaded: {len([k for k,v in data['models_loaded'].items() if v])} domains")
    return data

def test_domains_list():
    """Check domains endpoint"""
    response = requests.get(f"{BASE_URL}/v1/domains")
    data = response.json()
    domains = list(data['domains'].keys())
    print(f"\n✅ Domains endpoint: {len(domains)} domains available")
    for d in domains:
        print(f"   - {d}: {len(data['domains'][d]['intents'])} intents")
    return data

def register_user():
    """Register a test user"""
    response = requests.post(f"{BASE_URL}/auth/register", json={
        "email": f"test_newdomains@example.com",
        "password": "testpassword123",
        "full_name": "Test User"
    })
    if response.status_code == 200:
        data = response.json()
        print(f"\n✅ User registered: {data['user']['email']}")
        print(f"   Credits: {data['user']['credits_balance']}")
        return data['access_token']
    elif response.status_code == 400:
        # User exists, try login
        response = requests.post(f"{BASE_URL}/auth/login", json={
            "email": "test_newdomains@example.com",
            "password": "testpassword123"
        })
        data = response.json()
        print(f"\n✅ User logged in: {data['user']['email']}")
        print(f"   Credits: {data['user']['credits_balance']}")
        return data['access_token']
    else:
        print(f"❌ Registration failed: {response.text}")
        return None

def test_prediction(token, domain, intent, payload, description):
    """Test a specific prediction"""
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.post(f"{BASE_URL}/v1/predict", 
        headers=headers,
        json={
            "domain": domain,
            "intent": intent,
            "window_minutes": 5,
            "payload": payload
        }
    )
    if response.status_code == 200:
        data = response.json()
        print(f"\n✅ {description}")
        print(f"   Domain: {data['domain']} | Intent: {data['intent']}")
        print(f"   Probability: {data['probability']*100:.2f}%")
        print(f"   Confidence: {data['confidence']*100:.2f}%")
        print(f"   Action: {data['recommended_action']}")
        print(f"   Latency: {data['latency_ms']}ms")
        return True
    else:
        print(f"❌ {description} failed: {response.text}")
        return False

def main():
    print("=" * 60)
    print("FivMint AI - New Domains Test Suite")
    print("=" * 60)
    
    # Health check
    health = test_health()
    
    # Domains list
    domains = test_domains_list()
    
    # Register/login
    token = register_user()
    if not token:
        print("❌ Cannot proceed without authentication")
        return
    
    # Test new domains
    print("\n" + "=" * 60)
    print("Testing New Domains")
    print("=" * 60)
    
    # HR & Workforce
    test_prediction(token, "hr", "employee_churn", {
        "employee_id": "EMP-4521",
        "employee": {"tenure_years": 1.5, "performance_score": 3.8, "salary_ratio": 0.85, "engagement_score": 6.0},
        "work": {"manager_rating": 3.5, "team_size": 12, "work_hours_avg": 52}
    }, "HR - Employee Churn Risk")
    
    test_prediction(token, "hr", "burnout_risk", {
        "employee_id": "EMP-7788",
        "employee": {"tenure_years": 5, "performance_score": 4.5, "engagement_score": 4.0},
        "work": {"work_hours_avg": 55, "vacation_days_used": 3}
    }, "HR - Burnout Risk")
    
    # Telecommunications
    test_prediction(token, "telecom", "network_failure", {
        "node_id": "NODE-NE-042",
        "network": {"equipment_age": 7.5, "signal_quality": 0.72, "bandwidth_usage": 85, "error_rate": 0.04},
        "customer": {"support_tickets": 5}
    }, "Telecom - Network Failure Risk")
    
    test_prediction(token, "telecom", "customer_churn", {
        "customer_id": "CUST-9912",
        "network": {"call_drops": 4},
        "customer": {"tenure_years": 1.2, "monthly_spend": 45, "support_tickets": 3}
    }, "Telecom - Customer Churn")
    
    # Sports & Gaming
    test_prediction(token, "sports", "match_outcome", {
        "match_id": "MATCH-2024-115",
        "team": {"rating": 85, "recent_form": 0.6, "injuries_count": 1, "player_fitness": 0.92, "motivation_score": 0.85},
        "match": {"opponent_rating": 72, "home_advantage": 1, "head_to_head": 0.4}
    }, "Sports - Match Outcome Prediction")
    
    test_prediction(token, "sports", "injury_risk", {
        "player_id": "PLAYER-23",
        "team": {"rest_days": 2, "player_fitness": 0.78},
        "match": {"weather_factor": 0.6}
    }, "Sports - Injury Risk")
    
    # Insurance
    test_prediction(token, "insurance", "claim_probability", {
        "policy_id": "POL-78923",
        "policy": {"age_years": 1.0, "coverage_amount": 250000, "deductible": 1000, "location_risk": 0.7},
        "customer": {"age": 28, "risk_score": 65, "claim_history": 2}
    }, "Insurance - Claim Probability")
    
    test_prediction(token, "insurance", "fraud_risk", {
        "claim_id": "CLM-55221",
        "policy": {"type_risk": 0.6},
        "customer": {"previous_fraud": 0.15, "claim_history": 4}
    }, "Insurance - Fraud Risk")
    
    # Automotive
    test_prediction(token, "automotive", "accident_risk", {
        "vehicle_id": "VIN-ABC123",
        "vehicle": {"age_years": 8, "mileage": 95000, "maintenance_score": 0.6},
        "driving": {"driver_score": 0.72},
        "conditions": {"road_conditions": 0.7, "weather_impact": 0.6, "traffic_density": 80}
    }, "Automotive - Accident Risk")
    
    test_prediction(token, "automotive", "ev_range", {
        "vehicle_id": "VIN-EV789",
        "vehicle": {"battery_health": 0.82, "component_wear": 0.35},
        "conditions": {"traffic_density": 45}
    }, "Automotive - EV Range Prediction")
    
    print("\n" + "=" * 60)
    print("All Tests Complete!")
    print("=" * 60)

if __name__ == "__main__":
    main()
