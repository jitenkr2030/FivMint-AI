# FivMint AI

## Prediction-as-a-Service Platform

FivMint AI is an enterprise-grade, real-time probabilistic prediction platform that delivers micro-predictions within 5-minute windows across 13 industry domains. Built with calibrated machine learning models, it provides actionable insights with confidence scores and recommended actions.

![Version](https://img.shields.io/badge/version-1.0.0-blue)
![Python](https://img.shields.io/badge/python-3.11+-green)
![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-orange)
![License](https://img.shields.io/badge/license-MIT-green)

---

## Table of Contents

- [Overview](#overview)
- [Key Features](#key-features)
- [Supported Domains](#supported-domains)
- [Industry Use Cases](#industry-use-cases)
- [Platform Architecture](#platform-architecture)
- [API Reference](#api-reference)
- [Pricing & Plans](#pricing--plans)
- [Getting Started](#getting-started)
- [Configuration](#configuration)
- [Security](#security)

---

## Overview

FivMint AI transforms raw operational data into actionable predictions, enabling businesses to make proactive decisions before issues occur. The platform specializes in short-term (5-minute window) predictions that are ideal for:

- **Real-time Operations**: Security monitoring, logistics tracking, energy management
- **Risk Assessment**: Patient safety, fraud detection, equipment failure
- **Business Optimization**: Customer churn prevention, demand forecasting, resource allocation

### Why FivMint AI?

| Feature | Benefit |
|---------|---------|
| **5-Minute Predictions** | Ultra-short prediction windows for immediate action |
| **Calibrated Probabilities** | Reliable probability estimates using ML ensemble methods |
| **Multi-Domain Coverage** | 13 industry verticals in a single API |
| **Explainable AI** | Feature-level explanations for every prediction |
| **Credit-Based Billing** | Pay only for what you use, scale as needed |
| **Enterprise Ready** | SLA guarantees, webhooks, batch processing |

---

## Key Features

### Core Prediction Engine

- **Gradient Boosting Classifiers** with isotonic calibration for accurate probabilities
- **Domain-Specific Models** trained on industry patterns
- **Feature Extraction** from raw payload data
- **Confidence Scoring** based on prediction certainty
- **Recommended Actions** mapped to probability thresholds

### Platform Capabilities

| Capability | Description |
|------------|-------------|
| **Single Predictions** | Real-time individual prediction requests |
| **Batch Processing** | Up to 100 predictions per request |
| **Webhooks** | Automatic notifications when thresholds are exceeded |
| **Analytics Dashboard** | Usage metrics, accuracy tracking, domain insights |
| **API Key Management** | Create, rotate, and manage API credentials |
| **Usage Tracking** | Per-domain credit consumption and billing |

### Technical Highlights

- **Low Latency**: Sub-100ms response times (varies by plan)
- **High Availability**: Up to 99.99% uptime SLA
- **Rate Limiting**: Configurable per plan (10-1000+ requests/min)
- **Async Architecture**: Non-blocking I/O for high concurrency
- **RESTful API**: Standard HTTP/JSON interface

---

## Supported Domains

FivMint AI supports **13 industry domains**, each with specialized ML models and intent-specific predictions.

### Domain Overview

| Domain | Tier | Credits/Call | Key Intents |
|--------|------|--------------|-------------|
| Security | Critical | 10 | Incident risk, breach probability, anomaly detection |
| Energy | Critical | 10 | Demand forecast, grid failure, renewable output |
| Automotive | Critical | 10 | Accident risk, maintenance, traffic prediction |
| Healthcare | Premium | 5 | Patient risk, readmission, disease outbreak |
| Finance | Premium | 5 | Price movement, volatility, trend prediction |
| Insurance | Premium | 5 | Claim probability, fraud risk, loss prediction |
| Sports | Specialty | 3 | Match outcome, player performance, injury risk |
| Manufacturing | Professional | 2 | Equipment failure, quality defect, supply disruption |
| Logistics | Professional | 2 | ETA prediction, delay risk, route optimization |
| Telecom | Professional | 2 | Network failure, customer churn, capacity overload |
| Retail | Standard | 1 | Demand prediction, churn risk, conversion probability |
| Agriculture | Standard | 1 | Crop yield, pest outbreak, weather impact |
| HR | Standard | 1 | Employee churn, hiring success, burnout risk |

---

## Industry Use Cases

### 1. Security & Surveillance

**Target Sectors**: Physical security, smart buildings, corporate campuses, critical infrastructure

**Prediction Capabilities**:
- **Incident Risk**: Predict security incidents based on motion patterns, access attempts, and sensor data
- **Breach Probability**: Assess perimeter security and unauthorized access likelihood
- **Anomaly Detection**: Identify behavioral patterns that deviate from normal operations

**Example Payload**:
```json
{
  "domain": "security",
  "intent": "incident_risk",
  "window_minutes": 5,
  "payload": {
    "device_id": "cam_lobby_01",
    "events": {
      "motion_count_60s": 15,
      "perimeter_breaches": 0,
      "sensor_alerts": 2,
      "panic_pressed": false
    }
  }
}
```

**Recommended Actions**: `monitor`, `alert-security`, `dispatch-guard`, `lockdown`

---

### 2. Healthcare & Medical

**Target Sectors**: Hospitals, clinics, telehealth, elder care, medical devices

**Prediction Capabilities**:
- **Patient Risk**: Early warning system for patient deterioration
- **Readmission Probability**: Predict 30-day readmission risk for discharge planning
- **Disease Outbreak**: Epidemiological spread prediction
- **Treatment Response**: Predict efficacy of treatment protocols

**Example Payload**:
```json
{
  "domain": "healthcare",
  "intent": "patient_risk",
  "window_minutes": 5,
  "payload": {
    "patient": {
      "age_factor": 0.7,
      "comorbidity_index": 3,
      "medication_count": 8
    },
    "vitals": {
      "vital_score": 65,
      "lab_abnormality": 0.4,
      "infection_markers": 0.3
    }
  }
}
```

**Recommended Actions**: `stable`, `monitor-closely`, `intervention-needed`, `critical-alert`

**Benefits**:
- Reduce preventable deaths through early intervention
- Optimize ICU bed allocation
- Improve discharge planning accuracy
- Enable proactive care management

---

### 3. Finance & Trading

**Target Sectors**: Hedge funds, trading desks, wealth management, FinTech apps

**Prediction Capabilities**:
- **Price Movement**: Short-term directional prediction
- **Volatility Forecast**: Predict market turbulence
- **Trend Prediction**: Continuation or reversal signals

**Example Payload**:
```json
{
  "domain": "finance",
  "intent": "price_movement",
  "window_minutes": 5,
  "payload": {
    "symbol": "AAPL",
    "current_price": 178.50,
    "volume": 1500000,
    "indicators": {
      "rsi": 55,
      "macd_signal": 0.3,
      "volatility_index": 22
    }
  }
}
```

**Recommended Actions**: `hold`, `buy-signal`, `sell-signal`, `hedge`

**Benefits**:
- Enhance algorithmic trading strategies
- Reduce reaction time to market changes
- Improve risk management decisions
- Support quantitative research

---

### 4. Logistics & Supply Chain

**Target Sectors**: Fleet management, last-mile delivery, freight, warehousing

**Prediction Capabilities**:
- **ETA Prediction**: Dynamic arrival time estimation
- **Delay Risk**: Predict delivery delays before they occur
- **Route Optimization**: Suggest optimal paths based on conditions

**Example Payload**:
```json
{
  "domain": "logistics",
  "intent": "delay_risk",
  "window_minutes": 5,
  "payload": {
    "vehicle_id": "truck_101",
    "current_position": {"lat": 40.7128, "lon": -74.0060},
    "destination": {"lat": 40.7580, "lon": -73.9855},
    "traffic_data": {
      "density": 75,
      "current_speed": 25,
      "weather_impact": 0.2
    }
  }
}
```

**Recommended Actions**: `proceed`, `buffer-time`, `notify-customer`, `escalate`

**Benefits**:
- Improve customer communication with accurate ETAs
- Reduce failed deliveries through proactive notifications
- Optimize route planning in real-time
- Lower fuel costs through better routing

---

### 5. Energy & Utilities

**Target Sectors**: Power utilities, renewable energy, smart grids, oil & gas

**Prediction Capabilities**:
- **Demand Forecast**: Predict energy consumption patterns
- **Grid Failure Risk**: Anticipate equipment failures
- **Renewable Output**: Solar/wind generation prediction
- **Price Spike**: Wholesale market price movement

**Example Payload**:
```json
{
  "domain": "energy",
  "intent": "grid_failure_risk",
  "window_minutes": 5,
  "payload": {
    "grid": {
      "current_load": 85,
      "peak_forecast": 92,
      "grid_stability": 0.88,
      "maintenance_score": 0.75
    },
    "weather": {
      "temperature": 35,
      "humidity": 80
    }
  }
}
```

**Recommended Actions**: `normal-operation`, `schedule-maintenance`, `preemptive-repair`, `emergency-shutdown`

**Benefits**:
- Prevent blackouts through predictive maintenance
- Optimize renewable energy integration
- Reduce operational costs
- Improve grid reliability

---

### 6. Manufacturing & Industry 4.0

**Target Sectors**: Factories, assembly lines, quality control, industrial IoT

**Prediction Capabilities**:
- **Equipment Failure**: Predictive maintenance for machinery
- **Quality Defect**: Batch quality prediction
- **Supply Disruption**: Supplier reliability forecasting
- **Yield Prediction**: Production output forecasting

**Example Payload**:
```json
{
  "domain": "manufacturing",
  "intent": "equipment_failure",
  "window_minutes": 5,
  "payload": {
    "equipment": {
      "age_years": 5,
      "vibration_level": 65,
      "temperature_delta": 12,
      "runtime_hours": 4500,
      "maintenance_due": 0.7
    },
    "production": {
      "error_rate": 0.03,
      "quality_score": 0.94
    }
  }
}
```

**Recommended Actions**: `normal-operation`, `schedule-inspection`, `preventive-maintenance`, `stop-production`

**Benefits**:
- Reduce unplanned downtime by up to 50%
- Lower maintenance costs through condition-based scheduling
- Improve product quality and reduce defects
- Extend equipment lifespan

---

### 7. Retail & E-Commerce

**Target Sectors**: Online stores, brick-and-mortar, omnichannel retail, marketplaces

**Prediction Capabilities**:
- **Demand Prediction**: Product demand forecasting
- **Churn Risk**: Customer retention prediction
- **Conversion Probability**: Purchase likelihood scoring
- **Stockout Risk**: Inventory shortage prediction

**Example Payload**:
```json
{
  "domain": "retail",
  "intent": "churn_risk",
  "window_minutes": 5,
  "payload": {
    "customer": {
      "tenure_years": 2.5,
      "purchase_frequency": 4,
      "avg_order_value": 85,
      "loyalty_points": 350
    },
    "behavior": {
      "days_since_purchase": 45,
      "cart_abandonment_rate": 0.6,
      "email_engagement": 0.2
    }
  }
}
```

**Recommended Actions**: `no-action`, `engagement-email`, `retention-offer`, `personal-outreach`

**Benefits**:
- Reduce customer churn through timely intervention
- Optimize inventory levels
- Personalize marketing campaigns
- Improve conversion rates

---

### 8. Agriculture & AgriTech

**Target Sectors**: Farms, greenhouses, precision agriculture, agri-businesses

**Prediction Capabilities**:
- **Crop Yield**: Harvest output prediction
- **Pest Outbreak**: Pest and disease risk
- **Weather Impact**: Climate effect on crops
- **Soil Health**: Soil condition trends

**Example Payload**:
```json
{
  "domain": "agriculture",
  "intent": "pest_outbreak",
  "window_minutes": 5,
  "payload": {
    "soil": {
      "moisture": 55,
      "ph": 6.5,
      "fertilizer_level": 0.7
    },
    "weather": {
      "temperature_avg": 25,
      "humidity": 70,
      "rainfall_forecast": 15
    },
    "crop": {
      "growth_stage": 0.6,
      "pest_pressure": 0.35
    }
  }
}
```

**Recommended Actions**: `routine-monitoring`, `targeted-treatment`, `broad-application`, `quarantine-area`

**Benefits**:
- Optimize irrigation and fertilization
- Reduce crop losses from pests and disease
- Improve harvest timing decisions
- Enable sustainable farming practices

---

### 9. HR & Workforce

**Target Sectors**: Corporate HR, staffing agencies, gig economy, workforce analytics

**Prediction Capabilities**:
- **Employee Churn**: Resignation risk prediction
- **Hiring Success**: Candidate success probability
- **Productivity Forecast**: Team output prediction
- **Burnout Risk**: Employee wellbeing monitoring

**Example Payload**:
```json
{
  "domain": "hr",
  "intent": "employee_churn",
  "window_minutes": 5,
  "payload": {
    "employee": {
      "tenure_years": 3,
      "performance_score": 4.2,
      "salary_ratio": 0.95,
      "engagement_score": 6
    },
    "work": {
      "work_hours_avg": 48,
      "vacation_days_used": 5,
      "manager_rating": 3.5
    }
  }
}
```

**Recommended Actions**: `no-action`, `engagement-program`, `retention-offer`, `immediate-intervention`

**Benefits**:
- Reduce turnover costs
- Improve hiring quality
- Prevent employee burnout
- Optimize workforce planning

---

### 10. Telecommunications

**Target Sectors**: Mobile carriers, ISPs, network operators, 5G providers

**Prediction Capabilities**:
- **Network Failure**: Equipment/node failure prediction
- **Customer Churn**: Subscriber retention
- **Capacity Overload**: Bandwidth saturation prediction
- **Fraud Detection**: SIM/subscription fraud

**Example Payload**:
```json
{
  "domain": "telecom",
  "intent": "network_failure",
  "window_minutes": 5,
  "payload": {
    "network": {
      "equipment_age": 4,
      "signal_quality": 0.85,
      "bandwidth_usage": 70,
      "error_rate": 0.02,
      "network_load": 65
    },
    "customer": {
      "tenure_years": 3,
      "support_tickets": 1
    }
  }
}
```

**Recommended Actions**: `normal-operation`, `schedule-check`, `preventive-maintenance`, `emergency-repair`

**Benefits**:
- Improve network reliability
- Reduce customer churn
- Optimize capacity planning
- Prevent service outages

---

### 11. Sports & Gaming

**Target Sectors**: Sports teams, fantasy sports, esports, betting platforms

**Prediction Capabilities**:
- **Match Outcome**: Game result probability
- **Player Performance**: Individual stats prediction
- **Injury Risk**: Athlete injury probability
- **Betting Odds**: Odds movement prediction

**Example Payload**:
```json
{
  "domain": "sports",
  "intent": "match_outcome",
  "window_minutes": 5,
  "payload": {
    "team": {
      "rating": 85,
      "recent_form": 0.4,
      "injuries_count": 2,
      "rest_days": 4,
      "player_fitness": 0.9
    },
    "match": {
      "opponent_rating": 78,
      "home_advantage": 1,
      "head_to_head": 0.2
    }
  }
}
```

**Recommended Actions**: `underdog`, `slight-underdog`, `slight-favorite`, `heavy-favorite`

**Benefits**:
- Enhance sports analytics capabilities
- Optimize fantasy team selections
- Improve betting strategies
- Support athlete health management

---

### 12. Insurance & InsurTech

**Target Sectors**: Insurance carriers, reinsurance, claims processing, underwriting

**Prediction Capabilities**:
- **Claim Probability**: Likelihood of claim filing
- **Fraud Risk**: Fraudulent claim detection
- **Loss Prediction**: Severity estimation
- **Policy Lapse**: Cancellation prediction

**Example Payload**:
```json
{
  "domain": "insurance",
  "intent": "fraud_risk",
  "window_minutes": 5,
  "payload": {
    "policy": {
      "age_years": 2,
      "premium_ratio": 1.1,
      "coverage_amount": 150000,
      "location_risk": 0.4
    },
    "customer": {
      "claim_history": 2,
      "risk_score": 55,
      "previous_fraud": 0.05
    }
  }
}
```

**Recommended Actions**: `approved`, `standard-review`, `enhanced-review`, `investigation-required`

**Benefits**:
- Reduce fraudulent claims
- Improve underwriting accuracy
- Accelerate claims processing
- Optimize pricing models

---

### 13. Automotive & Mobility

**Target Sectors**: Fleet management, autonomous vehicles, car manufacturers, ride-sharing

**Prediction Capabilities**:
- **Accident Risk**: Collision probability
- **Maintenance Due**: Component wear prediction
- **Traffic Prediction**: Road congestion forecasting
- **EV Range**: Battery range estimation

**Example Payload**:
```json
{
  "domain": "automotive",
  "intent": "accident_risk",
  "window_minutes": 5,
  "payload": {
    "vehicle": {
      "age_years": 4,
      "mileage": 55000,
      "maintenance_score": 0.85,
      "battery_health": 0.9
    },
    "driving": {
      "driver_score": 0.88
    },
    "conditions": {
      "road_conditions": 0.4,
      "weather_impact": 0.3,
      "traffic_density": 60
    }
  }
}
```

**Recommended Actions**: `normal-driving`, `caution-advised`, `high-alert`, `pull-over-recommended`

**Benefits**:
- Improve driver safety
- Reduce fleet maintenance costs
- Optimize route planning
- Extend vehicle lifespan

---

## Platform Architecture

### System Components

```
┌─────────────────────────────────────────────────────────────────┐
│                        FivMint AI Platform                       │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐      │
│  │   FastAPI    │    │   Prediction │    │   Billing    │      │
│  │   Gateway    │───▶│   Engine     │───▶│   Service    │      │
│  └──────────────┘    └──────────────┘    └──────────────┘      │
│         │                   │                   │               │
│         ▼                   ▼                   ▼               │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐      │
│  │    Auth      │    │   13 Domain  │    │   Stripe     │      │
│  │   Service    │    │    Models    │    │ Integration  │      │
│  └──────────────┘    └──────────────┘    └──────────────┘      │
│         │                   │                   │               │
│         └───────────────────┴───────────────────┘               │
│                             │                                    │
│                    ┌────────┴────────┐                          │
│                    │    SQLite DB    │                          │
│                    │  (Async SQLAlchemy)                        │
│                    └─────────────────┘                          │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

### Technology Stack

| Layer | Technology |
|-------|------------|
| API Framework | FastAPI 0.104+ |
| ML Models | scikit-learn (Gradient Boosting, Calibrated Classifiers) |
| Database | SQLite with aiosqlite (async) |
| ORM | SQLAlchemy 2.0 (async) |
| Auth | JWT tokens + API Keys |
| Payments | Stripe |
| Validation | Pydantic v2 |

---

## API Reference

### Authentication

FivMint AI supports two authentication methods:

#### 1. JWT Token

```bash
# Login to get token
curl -X POST https://api.fivmint.ai/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "password123"}'

# Use token in requests
curl -X POST https://api.fivmint.ai/v1/predict \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
```

#### 2. API Key

```bash
# Create API key (requires JWT auth)
curl -X POST https://api.fivmint.ai/auth/api-keys \
  -H "Authorization: Bearer {jwt_token}" \
  -d '{"name": "Production Key"}'

# Use API key in requests
curl -X POST https://api.fivmint.ai/v1/predict \
  -H "X-API-Key: fvm_sk_abc123..."
```

### Endpoints

#### Predictions

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/v1/predict` | Make a single prediction |
| `POST` | `/v1/predict/batch` | Make batch predictions (up to 100) |
| `POST` | `/v1/predict/simulate` | Simulate prediction (check credits) |
| `GET` | `/v1/predictions` | List past predictions |
| `GET` | `/v1/predictions/{id}` | Get prediction details |
| `GET` | `/v1/domains` | List available domains and intents |

#### Billing

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/v1/billing/plans` | Get available subscription plans |
| `GET` | `/v1/billing/subscription` | Get current subscription |
| `POST` | `/v1/billing/subscription` | Create/update subscription |
| `DELETE` | `/v1/billing/subscription` | Cancel subscription |
| `GET` | `/v1/billing/payment-methods` | List payment methods |
| `POST` | `/v1/billing/checkout` | Create Stripe checkout session |
| `GET` | `/v1/billing/invoices` | Get invoice history |

#### Webhooks

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/v1/webhooks` | List webhooks |
| `POST` | `/v1/webhooks` | Create webhook |
| `PUT` | `/v1/webhooks/{id}` | Update webhook |
| `DELETE` | `/v1/webhooks/{id}` | Delete webhook |

#### Analytics

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/v1/analytics` | Get usage analytics |
| `GET` | `/v1/analytics/usage` | Detailed usage stats |
| `GET` | `/v1/analytics/accuracy` | Model accuracy metrics |

---

## Pricing & Plans

### Subscription Tiers

| Plan | Monthly Price | Credits/Month | Rate Limit | Domains | Support |
|------|--------------|---------------|------------|---------|---------|
| **Free** | $0 | 1,000 | 10/min | 3 | Community |
| **Starter** | $49 | 25,000 | 60/min | 8 | Email |
| **Growth** | $199 | 150,000 | 300/min | All 13 | Priority |
| **Business** | $499 | 500,000 | 1,000/min | All 13 | 24/7 |
| **Enterprise** | Custom | Unlimited | Custom | All 13 | Dedicated |

### Domain Credit Costs

| Tier | Domains | Credits/Call |
|------|---------|--------------|
| **Standard** | Retail, Agriculture, HR | 1 credit |
| **Professional** | Manufacturing, Logistics, Telecom | 2 credits |
| **Specialty** | Sports | 3 credits |
| **Premium** | Healthcare, Finance, Insurance | 5 credits |
| **Critical** | Security, Energy, Automotive | 10 credits |

### Credit Packages (Pay-as-you-go)

| Package | Credits | Price | Per Credit |
|---------|---------|-------|------------|
| 10K | 10,000 | $50 | $0.0050 |
| 50K | 50,000 | $200 | $0.0040 |
| 100K | 100,000 | $350 | $0.0035 |
| 500K | 500,000 | $1,500 | $0.0030 |
| 1M | 1,000,000 | $2,500 | $0.0025 |

### Industry Bundles

| Bundle | Monthly | Domains | Credits |
|--------|---------|---------|---------|
| Healthcare | $999 | Healthcare, Insurance | 200,000 |
| FinTech | $799 | Finance, Security, Insurance | 150,000 |
| Industrial IoT | $699 | Manufacturing, Energy, Logistics | 250,000 |
| Sports & Gaming | $599 | Sports | 100,000 |

---

## Getting Started

### Prerequisites

- Python 3.11+
- pip or uv package manager

### Installation

```bash
# Clone the repository
git clone https://github.com/fivmint/fivmint-ai.git
cd fivmint-ai

# Install backend dependencies
cd backend
pip install -r requirements.txt

# Run the server
cd ..
bash run.sh
```

### Quick Start

1. **Register an account**:
```bash
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "developer@example.com",
    "password": "securepassword123",
    "full_name": "Developer",
    "company": "ACME Inc"
  }'
```

2. **Login to get JWT token**:
```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "developer@example.com",
    "password": "securepassword123"
  }'
```

3. **Make your first prediction**:
```bash
curl -X POST http://localhost:8000/v1/predict \
  -H "Authorization: Bearer {your_token}" \
  -H "Content-Type: application/json" \
  -d '{
    "domain": "retail",
    "intent": "churn_risk",
    "window_minutes": 5,
    "payload": {
      "customer": {"tenure_years": 2, "purchase_frequency": 3},
      "behavior": {"days_since_purchase": 30, "email_engagement": 0.3}
    }
  }'
```

4. **Example Response**:
```json
{
  "prediction_id": "pred_a1b2c3d4e5f6",
  "domain": "retail",
  "intent": "churn_risk",
  "window_minutes": 5,
  "probability": 0.4523,
  "confidence": 0.9046,
  "recommended_action": "engagement-email",
  "explain": [
    {"feature": "days_since_purchase", "contribution": 0.35, "value": 30},
    {"feature": "email_engagement", "contribution": 0.28, "value": 0.3}
  ],
  "credits_consumed": 1,
  "latency_ms": 45,
  "timestamp_utc": "2025-12-02T18:15:00Z"
}
```

---

## Configuration

### Environment Variables

Create a `.env` file in the `backend` directory:

```env
# Application
APP_NAME=FivMint AI
APP_VERSION=1.0.0
DEBUG=false

# Security
SECRET_KEY=your-super-secret-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440

# Database
DATABASE_URL=sqlite+aiosqlite:///./fivmint.db

# Stripe (Production)
STRIPE_SECRET_KEY=sk_live_...
STRIPE_PUBLISHABLE_KEY=pk_live_...
STRIPE_WEBHOOK_SECRET=whsec_...

# Rate Limiting
RATE_LIMIT_REQUESTS=100
RATE_LIMIT_WINDOW=60
```

---

## Security

### Authentication Methods

- **JWT Tokens**: Short-lived tokens (24h default) for interactive sessions
- **API Keys**: Long-lived keys with `fvm_sk_` prefix for server-to-server

### Best Practices

- Store API keys securely (environment variables, secrets manager)
- Use HTTPS in production
- Implement webhook signature verification
- Rotate API keys periodically
- Monitor usage for anomalies

### Compliance

- **HIPAA Ready**: Healthcare bundle includes compliance features
- **SOC2 Ready**: FinTech bundle includes audit logging
- **GDPR**: Data deletion and export capabilities

---

## Support

| Plan | Support Channel | Response Time |
|------|-----------------|---------------|
| Free | Community Forum | Best effort |
| Starter | Email | 48 hours |
| Growth | Priority Email | 24 hours |
| Business | 24/7 Chat + Phone | 4 hours |
| Enterprise | Dedicated CSM | 1 hour |

---

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.

---

## About

**FivMint AI** is developed by Matrix Agent.

For enterprise inquiries, contact: enterprise@fivmint.ai

---

*Built with precision for predictions that matter.*
