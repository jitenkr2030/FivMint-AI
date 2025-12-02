"""
FivMint AI - Database Models
"""
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text, JSON, Enum as SQLEnum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base
import enum


class UserTier(str, enum.Enum):
    FREE = "free"
    STARTER = "starter"
    GROWTH = "growth"
    BUSINESS = "business"
    ENTERPRISE = "enterprise"


class SubscriptionStatus(str, enum.Enum):
    ACTIVE = "active"
    CANCELED = "canceled"
    PAST_DUE = "past_due"
    TRIALING = "trialing"
    PAUSED = "paused"


class BillingInterval(str, enum.Enum):
    MONTHLY = "monthly"
    YEARLY = "yearly"


class PredictionDomain(str, enum.Enum):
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


class PredictionStatus(str, enum.Enum):
    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"
    VERIFIED = "verified"


class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255))
    company = Column(String(255))
    tier = Column(SQLEnum(UserTier), default=UserTier.FREE)
    credits_balance = Column(Integer, default=1000)
    total_credits_used = Column(Integer, default=0)
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Stripe customer ID
    stripe_customer_id = Column(String(255), unique=True, nullable=True)
    
    # Relationships
    api_keys = relationship("APIKey", back_populates="user", cascade="all, delete-orphan")
    predictions = relationship("Prediction", back_populates="user", cascade="all, delete-orphan")
    webhooks = relationship("Webhook", back_populates="user", cascade="all, delete-orphan")
    credit_transactions = relationship("CreditTransaction", back_populates="user", cascade="all, delete-orphan")
    subscription = relationship("Subscription", back_populates="user", uselist=False, cascade="all, delete-orphan")
    usage_records = relationship("UsageRecord", back_populates="user", cascade="all, delete-orphan")


class Subscription(Base):
    """User subscription for recurring billing"""
    __tablename__ = "subscriptions"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    
    # Plan details
    plan_id = Column(String(50), nullable=False, default="free")  # free, starter, growth, business, enterprise
    status = Column(SQLEnum(SubscriptionStatus), default=SubscriptionStatus.ACTIVE)
    billing_interval = Column(SQLEnum(BillingInterval), default=BillingInterval.MONTHLY)
    
    # Stripe subscription data
    stripe_subscription_id = Column(String(255), unique=True, nullable=True)
    stripe_price_id = Column(String(255), nullable=True)
    
    # Billing dates
    current_period_start = Column(DateTime(timezone=True))
    current_period_end = Column(DateTime(timezone=True))
    cancel_at_period_end = Column(Boolean, default=False)
    canceled_at = Column(DateTime(timezone=True), nullable=True)
    
    # Credits allocation for current period
    credits_allocated = Column(Integer, default=1000)
    credits_used_this_period = Column(Integer, default=0)
    
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="subscription")


class UsageRecord(Base):
    """Detailed usage tracking for analytics and billing"""
    __tablename__ = "usage_records"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Time period
    period_start = Column(DateTime(timezone=True), nullable=False)
    period_end = Column(DateTime(timezone=True), nullable=False)
    
    # Usage metrics
    total_predictions = Column(Integer, default=0)
    total_credits_used = Column(Integer, default=0)
    
    # Domain breakdown (JSON)
    usage_by_domain = Column(JSON, default=dict)
    usage_by_intent = Column(JSON, default=dict)
    
    # Performance metrics
    avg_latency_ms = Column(Float)
    p95_latency_ms = Column(Float)
    error_count = Column(Integer, default=0)
    
    # Billing
    overage_credits = Column(Integer, default=0)
    overage_charged_usd = Column(Float, default=0.0)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    user = relationship("User", back_populates="usage_records")


class APIKey(Base):
    __tablename__ = "api_keys"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    key_hash = Column(String(255), unique=True, nullable=False)
    key_prefix = Column(String(20), nullable=False)  # For display: fvm_sk_xxx...
    name = Column(String(100), default="Default Key")
    is_active = Column(Boolean, default=True)
    last_used_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    expires_at = Column(DateTime(timezone=True))
    
    # Rate limiting
    requests_count = Column(Integer, default=0)
    last_request_window = Column(DateTime(timezone=True))
    
    # Relationships
    user = relationship("User", back_populates="api_keys")


class Prediction(Base):
    __tablename__ = "predictions"
    
    id = Column(Integer, primary_key=True, index=True)
    prediction_id = Column(String(50), unique=True, index=True, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Request details
    domain = Column(String(50), nullable=False)
    intent = Column(String(100), nullable=False)
    window_minutes = Column(Integer, default=5)
    payload = Column(JSON)
    
    # Response details
    probability = Column(Float)
    confidence = Column(Float)
    recommended_action = Column(String(100))
    explain = Column(JSON)
    
    # Metadata
    status = Column(SQLEnum(PredictionStatus), default=PredictionStatus.PENDING)
    credits_consumed = Column(Integer, default=1)
    latency_ms = Column(Integer)
    model_version = Column(String(50))
    
    # Verification (for accuracy tracking)
    actual_outcome = Column(Boolean)
    verified_at = Column(DateTime(timezone=True))
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    user = relationship("User", back_populates="predictions")


class Webhook(Base):
    __tablename__ = "webhooks"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    url = Column(String(500), nullable=False)
    domain = Column(String(50))
    probability_threshold = Column(Float, default=0.7)
    is_active = Column(Boolean, default=True)
    secret = Column(String(255))
    
    # Stats
    total_calls = Column(Integer, default=0)
    successful_calls = Column(Integer, default=0)
    last_called_at = Column(DateTime(timezone=True))
    last_status_code = Column(Integer)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    user = relationship("User", back_populates="webhooks")


class CreditTransaction(Base):
    __tablename__ = "credit_transactions"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    amount = Column(Integer, nullable=False)  # Positive for credits added, negative for used
    transaction_type = Column(String(50), nullable=False)  # purchase, usage, refund, bonus, subscription
    description = Column(String(255))
    prediction_id = Column(String(50))
    payment_id = Column(String(100))
    stripe_payment_intent_id = Column(String(255))
    balance_after = Column(Integer)
    
    # Domain-based tracking
    domain = Column(String(50), nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    user = relationship("User", back_populates="credit_transactions")


class ModelMetrics(Base):
    __tablename__ = "model_metrics"
    
    id = Column(Integer, primary_key=True, index=True)
    domain = Column(String(50), nullable=False)
    model_version = Column(String(50), nullable=False)
    
    # Accuracy metrics
    total_predictions = Column(Integer, default=0)
    verified_predictions = Column(Integer, default=0)
    correct_predictions = Column(Integer, default=0)
    accuracy = Column(Float)
    brier_score = Column(Float)
    
    # Performance metrics
    avg_latency_ms = Column(Float)
    p95_latency_ms = Column(Float)
    p99_latency_ms = Column(Float)
    
    # Time period
    period_start = Column(DateTime(timezone=True))
    period_end = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class Invoice(Base):
    """Invoice tracking for billing"""
    __tablename__ = "invoices"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Invoice details
    invoice_number = Column(String(50), unique=True, nullable=False)
    stripe_invoice_id = Column(String(255), unique=True, nullable=True)
    
    # Amounts
    subtotal_usd = Column(Float, default=0.0)
    tax_usd = Column(Float, default=0.0)
    total_usd = Column(Float, default=0.0)
    
    # Status
    status = Column(String(50), default="draft")  # draft, open, paid, void, uncollectible
    paid_at = Column(DateTime(timezone=True), nullable=True)
    
    # Period
    period_start = Column(DateTime(timezone=True))
    period_end = Column(DateTime(timezone=True))
    
    # Line items (JSON array)
    line_items = Column(JSON, default=list)
    
    # URLs
    invoice_pdf_url = Column(String(500), nullable=True)
    hosted_invoice_url = Column(String(500), nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
