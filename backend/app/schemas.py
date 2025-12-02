"""
FivMint AI - Pydantic Schemas
"""
from pydantic import BaseModel, EmailStr, Field, field_validator
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


# ================================
# Enums
# ================================

class PredictionDomain(str, Enum):
    SECURITY = "security"
    LOGISTICS = "logistics"
    FINANCE = "finance"
    HEALTHCARE = "healthcare"
    ENERGY = "energy"
    MANUFACTURING = "manufacturing"
    RETAIL = "retail"
    AGRICULTURE = "agriculture"
    HR = "hr"
    TELECOM = "telecom"
    SPORTS = "sports"
    INSURANCE = "insurance"
    AUTOMOTIVE = "automotive"


class UserTier(str, Enum):
    FREE = "free"
    STARTER = "starter"
    GROWTH = "growth"
    BUSINESS = "business"
    ENTERPRISE = "enterprise"


class SubscriptionStatus(str, Enum):
    ACTIVE = "active"
    CANCELED = "canceled"
    PAST_DUE = "past_due"
    TRIALING = "trialing"
    PAUSED = "paused"


class BillingInterval(str, Enum):
    MONTHLY = "monthly"
    YEARLY = "yearly"


# ================================
# Auth Schemas
# ================================

class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=8)
    full_name: Optional[str] = None
    company: Optional[str] = None


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: int
    email: str
    full_name: Optional[str]
    company: Optional[str]
    tier: UserTier
    credits_balance: int
    total_credits_used: int
    is_active: bool
    is_verified: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    user: UserResponse


class APIKeyCreate(BaseModel):
    name: str = Field(default="Default Key", max_length=100)


class APIKeyResponse(BaseModel):
    id: int
    key_prefix: str
    name: str
    is_active: bool
    last_used_at: Optional[datetime]
    created_at: datetime
    
    class Config:
        from_attributes = True


class APIKeyCreatedResponse(APIKeyResponse):
    api_key: str  # Full key only shown once at creation


# ================================
# Prediction Schemas
# ================================

VALID_INTENTS = {
    PredictionDomain.SECURITY: ['incident_risk', 'breach_probability', 'anomaly_detection'],
    PredictionDomain.LOGISTICS: ['eta_prediction', 'delay_risk', 'route_optimization'],
    PredictionDomain.FINANCE: ['price_movement', 'volatility_forecast', 'trend_prediction'],
    PredictionDomain.HEALTHCARE: ['patient_risk', 'readmission_probability', 'disease_outbreak', 'treatment_response'],
    PredictionDomain.ENERGY: ['demand_forecast', 'grid_failure_risk', 'renewable_output', 'price_spike'],
    PredictionDomain.MANUFACTURING: ['equipment_failure', 'quality_defect', 'supply_disruption', 'yield_prediction'],
    PredictionDomain.RETAIL: ['demand_prediction', 'churn_risk', 'conversion_probability', 'stockout_risk'],
    PredictionDomain.AGRICULTURE: ['crop_yield', 'pest_outbreak', 'weather_impact', 'soil_health'],
    PredictionDomain.HR: ['employee_churn', 'hiring_success', 'productivity_forecast', 'burnout_risk'],
    PredictionDomain.TELECOM: ['network_failure', 'customer_churn', 'capacity_overload', 'fraud_detection'],
    PredictionDomain.SPORTS: ['match_outcome', 'player_performance', 'injury_risk', 'betting_odds'],
    PredictionDomain.INSURANCE: ['claim_probability', 'fraud_risk', 'loss_prediction', 'policy_lapse'],
    PredictionDomain.AUTOMOTIVE: ['accident_risk', 'maintenance_due', 'traffic_prediction', 'ev_range']
}


class SecurityPayload(BaseModel):
    device_id: str
    last_positions: Optional[List[Dict[str, Any]]] = None
    events: Optional[Dict[str, Any]] = None


class LogisticsPayload(BaseModel):
    vehicle_id: str
    origin: Optional[Dict[str, float]] = None
    destination: Optional[Dict[str, float]] = None
    current_position: Optional[Dict[str, float]] = None
    traffic_data: Optional[Dict[str, Any]] = None


class FinancePayload(BaseModel):
    symbol: str
    current_price: Optional[float] = None
    volume: Optional[float] = None
    indicators: Optional[Dict[str, Any]] = None


class PredictionRequest(BaseModel):
    domain: PredictionDomain
    intent: str
    window_minutes: int = Field(default=5, ge=1, le=60)
    payload: Dict[str, Any]
    
    @field_validator('intent')
    @classmethod
    def validate_intent(cls, v, info):
        domain = info.data.get('domain')
        if domain and v not in VALID_INTENTS.get(domain, []):
            raise ValueError(f"Invalid intent '{v}' for domain '{domain}'")
        return v


class FeatureExplanation(BaseModel):
    feature: str
    contribution: float
    value: Any


class PredictionResponse(BaseModel):
    prediction_id: str
    domain: PredictionDomain
    intent: str
    window_minutes: int
    probability: float = Field(..., ge=0, le=1)
    confidence: float = Field(..., ge=0, le=1)
    recommended_action: str
    explain: Optional[List[FeatureExplanation]] = None
    credits_consumed: int
    latency_ms: int
    timestamp_utc: datetime
    
    class Config:
        from_attributes = True


class BatchPredictionRequest(BaseModel):
    predictions: List[PredictionRequest] = Field(..., max_length=100)


class BatchPredictionResponse(BaseModel):
    results: List[PredictionResponse]
    total_credits_consumed: int
    total_latency_ms: int


class PredictionSimulateRequest(BaseModel):
    domain: PredictionDomain
    intent: str
    window_minutes: int = 5


class PredictionSimulateResponse(BaseModel):
    estimated_credits: int
    estimated_latency_ms: int
    available_credits: int
    can_proceed: bool


# ================================
# Webhook Schemas
# ================================

class WebhookCreate(BaseModel):
    url: str = Field(..., max_length=500)
    domain: Optional[PredictionDomain] = None
    probability_threshold: float = Field(default=0.7, ge=0, le=1)


class WebhookResponse(BaseModel):
    id: int
    url: str
    domain: Optional[PredictionDomain]
    probability_threshold: float
    is_active: bool
    total_calls: int
    successful_calls: int
    last_called_at: Optional[datetime]
    created_at: datetime
    
    class Config:
        from_attributes = True


class WebhookUpdate(BaseModel):
    url: Optional[str] = None
    probability_threshold: Optional[float] = None
    is_active: Optional[bool] = None


# ================================
# Credit Schemas
# ================================

class CreditPackage(BaseModel):
    id: str
    name: str
    credits: int
    price_usd: float
    price_per_credit: float


class CreditPurchaseRequest(BaseModel):
    package_id: str
    payment_method_id: Optional[str] = None


class CreditTransactionResponse(BaseModel):
    id: int
    amount: int
    transaction_type: str
    description: Optional[str]
    balance_after: int
    domain: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


class CreditBalanceResponse(BaseModel):
    credits_balance: int
    total_credits_used: int
    tier: UserTier
    recent_transactions: List[CreditTransactionResponse]


# ================================
# Subscription & Billing Schemas
# ================================

class SubscriptionPlanFeatures(BaseModel):
    batch_api: bool
    webhooks: Any  # int, "unlimited", or False
    analytics: str
    support: str
    sla_uptime: Optional[float]
    latency_sla_ms: Optional[int]
    custom_models: Any  # bool or "addon"


class SubscriptionPlan(BaseModel):
    id: str
    name: str
    price_monthly: Optional[float]
    price_yearly: Optional[float]
    credits_monthly: Optional[int]
    rate_limit_per_min: Optional[int]
    domains_allowed: Any  # list or "all"
    features: SubscriptionPlanFeatures


class SubscriptionResponse(BaseModel):
    id: int
    plan_id: str
    status: SubscriptionStatus
    billing_interval: BillingInterval
    current_period_start: Optional[datetime]
    current_period_end: Optional[datetime]
    credits_allocated: int
    credits_used_this_period: int
    cancel_at_period_end: bool
    
    class Config:
        from_attributes = True


class SubscriptionCreateRequest(BaseModel):
    plan_id: str
    billing_interval: BillingInterval = BillingInterval.MONTHLY
    payment_method_id: Optional[str] = None


class SubscriptionUpdateRequest(BaseModel):
    plan_id: Optional[str] = None
    billing_interval: Optional[BillingInterval] = None


class DomainPricing(BaseModel):
    domain: str
    tier: str
    credits: int
    description: str


class CheckoutSessionRequest(BaseModel):
    plan_id: Optional[str] = None
    package_id: Optional[str] = None
    billing_interval: BillingInterval = BillingInterval.MONTHLY
    success_url: str
    cancel_url: str


class CheckoutSessionResponse(BaseModel):
    checkout_url: str
    session_id: str


class PaymentMethodResponse(BaseModel):
    id: str
    type: str
    card_brand: Optional[str]
    card_last4: Optional[str]
    is_default: bool


class InvoiceResponse(BaseModel):
    id: int
    invoice_number: str
    status: str
    subtotal_usd: float
    tax_usd: float
    total_usd: float
    period_start: Optional[datetime]
    period_end: Optional[datetime]
    paid_at: Optional[datetime]
    invoice_pdf_url: Optional[str]
    hosted_invoice_url: Optional[str]
    created_at: datetime
    
    class Config:
        from_attributes = True


class BillingOverviewResponse(BaseModel):
    subscription: Optional[SubscriptionResponse]
    credits_balance: int
    credits_used_this_period: int
    current_plan: SubscriptionPlan
    payment_methods: List[PaymentMethodResponse]
    upcoming_invoice: Optional[Dict[str, Any]]


# ================================
# Analytics Schemas
# ================================

class UsageStats(BaseModel):
    total_predictions: int
    predictions_today: int
    predictions_this_week: int
    predictions_this_month: int
    credits_used_today: int
    credits_used_this_week: int
    credits_used_this_month: int
    avg_probability: float
    avg_latency_ms: float


class DomainAccuracy(BaseModel):
    domain: PredictionDomain
    total_predictions: int
    verified_predictions: int
    correct_predictions: int
    accuracy: float
    brier_score: Optional[float]


class DomainUsageStats(BaseModel):
    domain: str
    predictions_count: int
    credits_used: int
    avg_latency_ms: float
    avg_probability: float


class UsageAnalyticsResponse(BaseModel):
    period_start: datetime
    period_end: datetime
    total_predictions: int
    total_credits_used: int
    credits_remaining: int
    usage_by_domain: List[DomainUsageStats]
    daily_usage: List[Dict[str, Any]]
    top_intents: List[Dict[str, Any]]


class AnalyticsResponse(BaseModel):
    usage: UsageStats
    accuracy_by_domain: List[DomainAccuracy]
    recent_predictions: List[PredictionResponse]


# ================================
# Health Check
# ================================

class HealthResponse(BaseModel):
    status: str
    version: str
    timestamp: datetime
    database: str
    models_loaded: Dict[str, bool]
