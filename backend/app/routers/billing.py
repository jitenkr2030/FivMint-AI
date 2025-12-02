"""
FivMint AI - Billing & Subscription Router
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models import User, BillingInterval
from app.schemas import (
    SubscriptionPlan, SubscriptionResponse, SubscriptionCreateRequest,
    SubscriptionUpdateRequest, DomainPricing, CheckoutSessionRequest,
    CheckoutSessionResponse, InvoiceResponse, CreditTransactionResponse
)
from app.services.auth import get_current_active_user
from app.services.billing import billing_service
from app.services.credits import credit_service


router = APIRouter(prefix="/v1/billing", tags=["Billing"])


# ================================
# Subscription Plans
# ================================

@router.get("/plans", response_model=List[SubscriptionPlan])
async def list_subscription_plans():
    """
    List all available subscription plans with features and pricing.
    """
    return billing_service.get_all_plans()


@router.get("/plans/{plan_id}", response_model=SubscriptionPlan)
async def get_subscription_plan(plan_id: str):
    """
    Get details of a specific subscription plan.
    """
    plan = billing_service.get_plan(plan_id)
    if not plan:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Plan '{plan_id}' not found"
        )
    return plan


# ================================
# Domain Pricing
# ================================

@router.get("/pricing/domains", response_model=List[DomainPricing])
async def get_domain_pricing():
    """
    Get credit pricing for all prediction domains.
    
    Pricing Tiers:
    - Standard (1 credit): retail, agriculture, hr
    - Professional (2 credits): manufacturing, logistics, telecom  
    - Specialty (3 credits): sports
    - Premium (5 credits): healthcare, finance, insurance
    - Critical (10 credits): security, energy, automotive
    """
    return billing_service.get_domain_pricing()


@router.get("/pricing/estimate")
async def estimate_prediction_cost(
    domain: str,
    count: int = 1,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Estimate credit cost for predictions in a specific domain.
    """
    return await credit_service.estimate_usage(db, current_user, domain, count)


# ================================
# Credit Packages
# ================================

@router.get("/packages")
async def list_credit_packages():
    """
    List available credit packages for one-time purchase.
    """
    return credit_service.get_available_packages()


@router.post("/packages/{package_id}/purchase", response_model=CreditTransactionResponse)
async def purchase_credit_package(
    package_id: str,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Purchase a credit package.
    
    In production, this would create a Stripe payment intent.
    For demo purposes, credits are added immediately.
    """
    transaction = await billing_service.purchase_credits(db, current_user, package_id)
    return CreditTransactionResponse.model_validate(transaction)


# ================================
# Subscription Management
# ================================

@router.get("/subscription", response_model=Optional[SubscriptionResponse])
async def get_current_subscription(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get current user's subscription details.
    """
    subscription = await billing_service.get_subscription(db, current_user)
    if subscription:
        return SubscriptionResponse.model_validate(subscription)
    return None


@router.post("/subscription", response_model=SubscriptionResponse)
async def create_subscription(
    request: SubscriptionCreateRequest,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Create a new subscription or upgrade from free plan.
    
    In production, this would integrate with Stripe for payment.
    """
    subscription = await billing_service.create_subscription(
        db=db,
        user=current_user,
        plan_id=request.plan_id,
        billing_interval=request.billing_interval
    )
    return SubscriptionResponse.model_validate(subscription)


@router.patch("/subscription", response_model=SubscriptionResponse)
async def update_subscription(
    request: SubscriptionUpdateRequest,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Update subscription (change plan or billing interval).
    """
    if not request.plan_id and not request.billing_interval:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Must provide plan_id or billing_interval to update"
        )
    
    subscription = await billing_service.update_subscription(
        db=db,
        user=current_user,
        plan_id=request.plan_id or (await billing_service.get_subscription(db, current_user)).plan_id,
        billing_interval=request.billing_interval
    )
    return SubscriptionResponse.model_validate(subscription)


@router.delete("/subscription")
async def cancel_subscription(
    at_period_end: bool = True,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Cancel subscription.
    
    By default, cancellation takes effect at the end of the billing period.
    Set at_period_end=False for immediate cancellation.
    """
    subscription = await billing_service.cancel_subscription(
        db=db,
        user=current_user,
        at_period_end=at_period_end
    )
    return {
        "status": "canceled",
        "effective_at": subscription.current_period_end if at_period_end else "immediate",
        "message": f"Subscription will be canceled {'at period end' if at_period_end else 'immediately'}"
    }


# ================================
# Billing Overview
# ================================

@router.get("/overview")
async def get_billing_overview(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get complete billing overview including subscription, credits, and usage.
    """
    overview = await billing_service.get_billing_overview(db, current_user)
    
    # Get usage breakdown
    usage = await credit_service.get_usage_by_domain(db, current_user, days=30)
    
    return {
        "subscription": SubscriptionResponse.model_validate(overview["subscription"]) if overview["subscription"] else None,
        "credits_balance": current_user.credits_balance,
        "credits_used_total": current_user.total_credits_used,
        "current_plan": overview["current_plan"],
        "usage_last_30_days": usage,
        "pricing_table": credit_service.get_pricing_table()
    }


# ================================
# Usage Analytics
# ================================

@router.get("/usage")
async def get_usage_analytics(
    days: int = 30,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get detailed usage analytics by domain.
    """
    return await credit_service.get_usage_by_domain(db, current_user, days=days)


@router.get("/usage/pricing")
async def get_pricing_table():
    """
    Get complete pricing table for all domains.
    """
    return {
        "pricing_tiers": {
            "standard": {"credits": 1, "domains": ["retail", "agriculture", "hr"]},
            "professional": {"credits": 2, "domains": ["manufacturing", "logistics", "telecom"]},
            "specialty": {"credits": 3, "domains": ["sports"]},
            "premium": {"credits": 5, "domains": ["healthcare", "finance", "insurance"]},
            "critical": {"credits": 10, "domains": ["security", "energy", "automotive"]}
        },
        "domains": credit_service.get_pricing_table()
    }


# ================================
# Invoices
# ================================

@router.get("/invoices", response_model=List[InvoiceResponse])
async def list_invoices(
    limit: int = 10,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """
    List user's invoices.
    """
    invoices = await billing_service.get_invoices(db, current_user, limit=limit)
    return [InvoiceResponse.model_validate(inv) for inv in invoices]


# ================================
# Checkout (Stripe Integration)
# ================================

@router.post("/checkout", response_model=CheckoutSessionResponse)
async def create_checkout_session(
    request: CheckoutSessionRequest,
    current_user: User = Depends(get_current_active_user)
):
    """
    Create a Stripe checkout session for subscription or credit purchase.
    
    In production, this returns a real Stripe checkout URL.
    """
    session = await billing_service.create_checkout_session(
        user=current_user,
        plan_id=request.plan_id,
        package_id=request.package_id,
        billing_interval=request.billing_interval,
        success_url=request.success_url,
        cancel_url=request.cancel_url
    )
    return CheckoutSessionResponse(**session)


# ================================
# Stripe Webhooks
# ================================

@router.post("/webhooks/stripe")
async def handle_stripe_webhook(
    request: Request,
    db: AsyncSession = Depends(get_db)
):
    """
    Handle Stripe webhook events.
    
    Events handled:
    - checkout.session.completed
    - invoice.paid
    - invoice.payment_failed
    - customer.subscription.updated
    - customer.subscription.deleted
    """
    payload = await request.body()
    signature = request.headers.get("stripe-signature", "")
    
    result = await billing_service.handle_webhook(payload, signature)
    return result


# ================================
# Plan Comparison
# ================================

@router.get("/compare")
async def compare_plans():
    """
    Get plan comparison matrix for pricing page.
    """
    plans = billing_service.get_all_plans()
    
    return {
        "plans": [
            {
                "id": p.id,
                "name": p.name,
                "price_monthly": p.price_monthly,
                "price_yearly": p.price_yearly,
                "savings_yearly": round((p.price_monthly * 12 - p.price_yearly) if p.price_monthly and p.price_yearly else 0, 2),
                "credits_monthly": p.credits_monthly,
                "rate_limit": p.rate_limit_per_min,
                "domains": "All 13" if p.domains_allowed == "all" else f"{len(p.domains_allowed) if isinstance(p.domains_allowed, list) else 0}",
                "features": {
                    "batch_api": p.features.batch_api,
                    "webhooks": p.features.webhooks,
                    "analytics": p.features.analytics,
                    "support": p.features.support,
                    "sla_uptime": p.features.sla_uptime,
                    "latency_sla": p.features.latency_sla_ms,
                    "custom_models": p.features.custom_models
                }
            }
            for p in plans
        ],
        "pricing_tiers": credit_service.get_pricing_table()
    }
