"""
FivMint AI - Configuration Settings
"""
from pydantic_settings import BaseSettings
from functools import lru_cache
import secrets


class Settings(BaseSettings):
    # Application
    APP_NAME: str = "FivMint AI"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    
    # Security
    SECRET_KEY: str = secrets.token_urlsafe(32)
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24 hours
    API_KEY_PREFIX: str = "fvm_sk_"
    
    # Database
    DATABASE_URL: str = "sqlite+aiosqlite:///./fivmint.db"
    
    # Stripe Configuration
    STRIPE_SECRET_KEY: str = "sk_test_placeholder"  # Replace with real key in production
    STRIPE_WEBHOOK_SECRET: str = "whsec_placeholder"
    STRIPE_PUBLISHABLE_KEY: str = "pk_test_placeholder"
    
    # Credit System
    DEFAULT_FREE_CREDITS: int = 1000
    CREDIT_COST_PER_PREDICTION: int = 1
    
    # Rate Limiting
    RATE_LIMIT_REQUESTS: int = 100
    RATE_LIMIT_WINDOW: int = 60  # seconds
    
    # Prediction Settings
    PREDICTION_TIMEOUT: int = 5  # seconds
    MAX_BATCH_SIZE: int = 100
    
    class Config:
        env_file = ".env"


# ================================
# Subscription Plans Configuration
# ================================

SUBSCRIPTION_PLANS = {
    "free": {
        "name": "Free",
        "price_monthly": 0,
        "price_yearly": 0,
        "credits_monthly": 1000,
        "rate_limit_per_min": 10,
        "domains_allowed": ["retail", "agriculture", "hr"],  # 3 domains
        "features": {
            "batch_api": False,
            "webhooks": False,
            "analytics": "basic",
            "support": "community",
            "sla_uptime": None,
            "latency_sla_ms": None,
            "custom_models": False
        },
        "stripe_price_id_monthly": None,
        "stripe_price_id_yearly": None
    },
    "starter": {
        "name": "Starter",
        "price_monthly": 49,
        "price_yearly": 470,  # ~20% discount
        "credits_monthly": 25000,
        "rate_limit_per_min": 60,
        "domains_allowed": ["security", "logistics", "finance", "healthcare", "energy", "manufacturing", "retail", "agriculture"],  # 8 domains
        "features": {
            "batch_api": False,
            "webhooks": 5,
            "analytics": "standard",
            "support": "email",
            "sla_uptime": 99.0,
            "latency_sla_ms": 100,
            "custom_models": False
        },
        "stripe_price_id_monthly": "price_starter_monthly",
        "stripe_price_id_yearly": "price_starter_yearly"
    },
    "growth": {
        "name": "Growth",
        "price_monthly": 199,
        "price_yearly": 1910,  # ~20% discount
        "credits_monthly": 150000,
        "rate_limit_per_min": 300,
        "domains_allowed": "all",  # All 13 domains
        "features": {
            "batch_api": True,
            "webhooks": 25,
            "analytics": "advanced",
            "support": "priority",
            "sla_uptime": 99.5,
            "latency_sla_ms": 50,
            "custom_models": False
        },
        "stripe_price_id_monthly": "price_growth_monthly",
        "stripe_price_id_yearly": "price_growth_yearly"
    },
    "business": {
        "name": "Business",
        "price_monthly": 499,
        "price_yearly": 4790,  # ~20% discount
        "credits_monthly": 500000,
        "rate_limit_per_min": 1000,
        "domains_allowed": "all",
        "features": {
            "batch_api": True,
            "webhooks": 100,
            "analytics": "full",
            "support": "24/7",
            "sla_uptime": 99.9,
            "latency_sla_ms": 20,
            "custom_models": "addon"
        },
        "stripe_price_id_monthly": "price_business_monthly",
        "stripe_price_id_yearly": "price_business_yearly"
    },
    "enterprise": {
        "name": "Enterprise",
        "price_monthly": None,  # Custom pricing
        "price_yearly": None,
        "credits_monthly": None,  # Unlimited
        "rate_limit_per_min": None,  # Custom
        "domains_allowed": "all",
        "features": {
            "batch_api": True,
            "webhooks": "unlimited",
            "analytics": "custom",
            "support": "dedicated",
            "sla_uptime": 99.99,
            "latency_sla_ms": 10,
            "custom_models": True,
            "on_premise": True,
            "white_label": True
        },
        "stripe_price_id_monthly": None,
        "stripe_price_id_yearly": None
    }
}

# ================================
# Domain-Based Pricing (credits per call)
# ================================

DOMAIN_PRICING = {
    # Standard Tier (1 credit) - High volume, moderate value
    "retail": {"tier": "standard", "credits": 1, "description": "Retail & E-Commerce"},
    "agriculture": {"tier": "standard", "credits": 1, "description": "Agriculture & Farming"},
    "hr": {"tier": "standard", "credits": 1, "description": "HR & Workforce"},
    
    # Professional Tier (2 credits) - Operational efficiency
    "manufacturing": {"tier": "professional", "credits": 2, "description": "Manufacturing & Industry"},
    "logistics": {"tier": "professional", "credits": 2, "description": "Logistics & Supply Chain"},
    "telecom": {"tier": "professional", "credits": 2, "description": "Telecommunications"},
    
    # Specialty Tier (3 credits) - Entertainment, specialized
    "sports": {"tier": "specialty", "credits": 3, "description": "Sports & Gaming"},
    
    # Premium Tier (5 credits) - Regulatory, high-stakes
    "healthcare": {"tier": "premium", "credits": 5, "description": "Healthcare & Medical"},
    "finance": {"tier": "premium", "credits": 5, "description": "Finance & Trading"},
    "insurance": {"tier": "premium", "credits": 5, "description": "Insurance & InsurTech"},
    
    # Critical Tier (10 credits) - Safety-critical, real-time
    "security": {"tier": "critical", "credits": 10, "description": "Security & Surveillance"},
    "energy": {"tier": "critical", "credits": 10, "description": "Energy & Utilities"},
    "automotive": {"tier": "critical", "credits": 10, "description": "Automotive & Mobility"}
}

# ================================
# Credit Packages (Pay-as-you-go)
# ================================

CREDIT_PACKAGES = {
    "credits_10k": {
        "name": "10K Credits",
        "credits": 10000,
        "price_usd": 50,
        "price_per_credit": 0.005,
        "stripe_price_id": "price_credits_10k"
    },
    "credits_50k": {
        "name": "50K Credits",
        "credits": 50000,
        "price_usd": 200,
        "price_per_credit": 0.004,
        "stripe_price_id": "price_credits_50k"
    },
    "credits_100k": {
        "name": "100K Credits",
        "credits": 100000,
        "price_usd": 350,
        "price_per_credit": 0.0035,
        "stripe_price_id": "price_credits_100k"
    },
    "credits_500k": {
        "name": "500K Credits",
        "credits": 500000,
        "price_usd": 1500,
        "price_per_credit": 0.003,
        "stripe_price_id": "price_credits_500k"
    },
    "credits_1m": {
        "name": "1M Credits",
        "credits": 1000000,
        "price_usd": 2500,
        "price_per_credit": 0.0025,
        "stripe_price_id": "price_credits_1m"
    }
}

# ================================
# Industry Bundles
# ================================

INDUSTRY_BUNDLES = {
    "healthcare_bundle": {
        "name": "Healthcare Bundle",
        "price_monthly": 999,
        "domains": ["healthcare", "insurance"],
        "credits_monthly": 200000,
        "features": ["HIPAA compliance", "Audit logs", "Data retention"],
        "stripe_price_id": "price_healthcare_bundle"
    },
    "fintech_bundle": {
        "name": "FinTech Bundle",
        "price_monthly": 799,
        "domains": ["finance", "security", "insurance"],
        "credits_monthly": 150000,
        "features": ["SOC2 compliance", "Fraud detection priority"],
        "stripe_price_id": "price_fintech_bundle"
    },
    "industrial_bundle": {
        "name": "Industrial IoT Bundle",
        "price_monthly": 699,
        "domains": ["manufacturing", "energy", "logistics"],
        "credits_monthly": 250000,
        "features": ["Real-time webhooks", "Edge deployment option"],
        "stripe_price_id": "price_industrial_bundle"
    },
    "sports_bundle": {
        "name": "Sports & Gaming Bundle",
        "price_monthly": 599,
        "domains": ["sports"],
        "credits_monthly": 100000,
        "features": ["Real-time odds API", "Sub-10ms latency"],
        "stripe_price_id": "price_sports_bundle"
    }
}


@lru_cache()
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
