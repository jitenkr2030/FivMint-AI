"""
FivMint AI - Billing & Subscription Service
"""
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from fastapi import HTTPException, status
import secrets

from app.models import User, Subscription, CreditTransaction, Invoice, UsageRecord, UserTier, SubscriptionStatus, BillingInterval
from app.schemas import (
    SubscriptionPlan, SubscriptionPlanFeatures, SubscriptionResponse,
    DomainPricing, InvoiceResponse, BillingOverviewResponse, PaymentMethodResponse
)
from app.config import settings, SUBSCRIPTION_PLANS, DOMAIN_PRICING, CREDIT_PACKAGES


class BillingService:
    """Service for managing subscriptions, billing, and payments"""
    
    # ================================
    # Subscription Plans
    # ================================
    
    @staticmethod
    def get_all_plans() -> List[SubscriptionPlan]:
        """Get all available subscription plans"""
        plans = []
        for plan_id, plan_data in SUBSCRIPTION_PLANS.items():
            plans.append(SubscriptionPlan(
                id=plan_id,
                name=plan_data["name"],
                price_monthly=plan_data["price_monthly"],
                price_yearly=plan_data["price_yearly"],
                credits_monthly=plan_data["credits_monthly"],
                rate_limit_per_min=plan_data["rate_limit_per_min"],
                domains_allowed=plan_data["domains_allowed"],
                features=SubscriptionPlanFeatures(**plan_data["features"])
            ))
        return plans
    
    @staticmethod
    def get_plan(plan_id: str) -> Optional[SubscriptionPlan]:
        """Get a specific subscription plan"""
        plan_data = SUBSCRIPTION_PLANS.get(plan_id)
        if not plan_data:
            return None
        
        return SubscriptionPlan(
            id=plan_id,
            name=plan_data["name"],
            price_monthly=plan_data["price_monthly"],
            price_yearly=plan_data["price_yearly"],
            credits_monthly=plan_data["credits_monthly"],
            rate_limit_per_min=plan_data["rate_limit_per_min"],
            domains_allowed=plan_data["domains_allowed"],
            features=SubscriptionPlanFeatures(**plan_data["features"])
        )
    
    @staticmethod
    def get_domain_pricing() -> List[DomainPricing]:
        """Get pricing for all domains"""
        return [
            DomainPricing(
                domain=domain,
                tier=data["tier"],
                credits=data["credits"],
                description=data["description"]
            )
            for domain, data in DOMAIN_PRICING.items()
        ]
    
    @staticmethod
    def get_credit_cost(domain: str) -> int:
        """Get credit cost for a specific domain"""
        domain_info = DOMAIN_PRICING.get(domain)
        if domain_info:
            return domain_info["credits"]
        return 1  # Default cost
    
    # ================================
    # Subscription Management
    # ================================
    
    @staticmethod
    async def get_subscription(db: AsyncSession, user: User) -> Optional[Subscription]:
        """Get user's current subscription"""
        result = await db.execute(
            select(Subscription).where(Subscription.user_id == user.id)
        )
        return result.scalar_one_or_none()
    
    @staticmethod
    async def create_subscription(
        db: AsyncSession,
        user: User,
        plan_id: str,
        billing_interval: BillingInterval = BillingInterval.MONTHLY,
        stripe_subscription_id: Optional[str] = None
    ) -> Subscription:
        """Create a new subscription for user"""
        plan = SUBSCRIPTION_PLANS.get(plan_id)
        if not plan:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid plan: {plan_id}"
            )
        
        # Check if user already has subscription
        existing = await BillingService.get_subscription(db, user)
        if existing:
            # Update existing instead
            return await BillingService.update_subscription(db, user, plan_id, billing_interval)
        
        now = datetime.utcnow()
        period_end = now + timedelta(days=30 if billing_interval == BillingInterval.MONTHLY else 365)
        
        subscription = Subscription(
            user_id=user.id,
            plan_id=plan_id,
            status=SubscriptionStatus.ACTIVE,
            billing_interval=billing_interval,
            stripe_subscription_id=stripe_subscription_id,
            current_period_start=now,
            current_period_end=period_end,
            credits_allocated=plan["credits_monthly"] or 1000,
            credits_used_this_period=0
        )
        
        db.add(subscription)
        
        # Update user tier
        tier_map = {
            "free": UserTier.FREE,
            "starter": UserTier.STARTER,
            "growth": UserTier.GROWTH,
            "business": UserTier.BUSINESS,
            "enterprise": UserTier.ENTERPRISE
        }
        user.tier = tier_map.get(plan_id, UserTier.FREE)
        
        # Add subscription credits to balance
        credits_to_add = plan["credits_monthly"] or 1000
        user.credits_balance += credits_to_add
        
        # Record transaction
        transaction = CreditTransaction(
            user_id=user.id,
            amount=credits_to_add,
            transaction_type="subscription",
            description=f"Subscription credits: {plan['name']} plan",
            balance_after=user.credits_balance
        )
        db.add(transaction)
        
        await db.commit()
        await db.refresh(subscription)
        
        return subscription
    
    @staticmethod
    async def update_subscription(
        db: AsyncSession,
        user: User,
        plan_id: str,
        billing_interval: Optional[BillingInterval] = None
    ) -> Subscription:
        """Update user's subscription (upgrade/downgrade)"""
        subscription = await BillingService.get_subscription(db, user)
        if not subscription:
            return await BillingService.create_subscription(db, user, plan_id, billing_interval or BillingInterval.MONTHLY)
        
        plan = SUBSCRIPTION_PLANS.get(plan_id)
        if not plan:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid plan: {plan_id}"
            )
        
        old_plan_id = subscription.plan_id
        subscription.plan_id = plan_id
        
        if billing_interval:
            subscription.billing_interval = billing_interval
        
        # Update credits for new plan
        old_credits = subscription.credits_allocated
        new_credits = plan["credits_monthly"] or 1000
        subscription.credits_allocated = new_credits
        
        # Prorate credits if upgrading
        if new_credits > old_credits:
            credit_diff = new_credits - old_credits
            user.credits_balance += credit_diff
            
            transaction = CreditTransaction(
                user_id=user.id,
                amount=credit_diff,
                transaction_type="upgrade",
                description=f"Plan upgrade: {old_plan_id} -> {plan_id}",
                balance_after=user.credits_balance
            )
            db.add(transaction)
        
        # Update user tier
        tier_map = {
            "free": UserTier.FREE,
            "starter": UserTier.STARTER,
            "growth": UserTier.GROWTH,
            "business": UserTier.BUSINESS,
            "enterprise": UserTier.ENTERPRISE
        }
        user.tier = tier_map.get(plan_id, UserTier.FREE)
        
        await db.commit()
        await db.refresh(subscription)
        
        return subscription
    
    @staticmethod
    async def cancel_subscription(
        db: AsyncSession,
        user: User,
        at_period_end: bool = True
    ) -> Subscription:
        """Cancel user's subscription"""
        subscription = await BillingService.get_subscription(db, user)
        if not subscription:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No active subscription found"
            )
        
        if at_period_end:
            subscription.cancel_at_period_end = True
        else:
            subscription.status = SubscriptionStatus.CANCELED
            subscription.canceled_at = datetime.utcnow()
            user.tier = UserTier.FREE
        
        await db.commit()
        await db.refresh(subscription)
        
        return subscription
    
    # ================================
    # Credit Packages
    # ================================
    
    @staticmethod
    def get_credit_packages() -> List[Dict[str, Any]]:
        """Get available credit packages"""
        return [
            {
                "id": pkg_id,
                "name": pkg["name"],
                "credits": pkg["credits"],
                "price_usd": pkg["price_usd"],
                "price_per_credit": pkg["price_per_credit"]
            }
            for pkg_id, pkg in CREDIT_PACKAGES.items()
        ]
    
    @staticmethod
    async def purchase_credits(
        db: AsyncSession,
        user: User,
        package_id: str,
        stripe_payment_intent_id: Optional[str] = None
    ) -> CreditTransaction:
        """Purchase a credit package"""
        package = CREDIT_PACKAGES.get(package_id)
        if not package:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid package: {package_id}"
            )
        
        # Add credits
        user.credits_balance += package["credits"]
        
        # Record transaction
        transaction = CreditTransaction(
            user_id=user.id,
            amount=package["credits"],
            transaction_type="purchase",
            description=f"Purchased {package['name']}",
            stripe_payment_intent_id=stripe_payment_intent_id or f"demo_{secrets.token_hex(8)}",
            balance_after=user.credits_balance
        )
        db.add(transaction)
        
        await db.commit()
        await db.refresh(transaction)
        
        return transaction
    
    # ================================
    # Billing Overview
    # ================================
    
    @staticmethod
    async def get_billing_overview(db: AsyncSession, user: User) -> Dict[str, Any]:
        """Get complete billing overview for user"""
        subscription = await BillingService.get_subscription(db, user)
        
        # Get current plan
        plan_id = subscription.plan_id if subscription else "free"
        current_plan = BillingService.get_plan(plan_id)
        
        # Get recent invoices
        invoices_result = await db.execute(
            select(Invoice)
            .where(Invoice.user_id == user.id)
            .order_by(desc(Invoice.created_at))
            .limit(5)
        )
        invoices = invoices_result.scalars().all()
        
        return {
            "subscription": subscription,
            "credits_balance": user.credits_balance,
            "credits_used_this_period": subscription.credits_used_this_period if subscription else user.total_credits_used,
            "current_plan": current_plan,
            "payment_methods": [],  # Would come from Stripe
            "recent_invoices": invoices,
            "upcoming_invoice": None  # Would come from Stripe
        }
    
    # ================================
    # Usage Tracking
    # ================================
    
    @staticmethod
    async def record_usage(
        db: AsyncSession,
        user: User,
        domain: str,
        credits_used: int
    ):
        """Record usage for billing purposes"""
        subscription = await BillingService.get_subscription(db, user)
        
        if subscription:
            subscription.credits_used_this_period += credits_used
        
        # Update running totals (would be aggregated into UsageRecord periodically)
        await db.commit()
    
    @staticmethod
    async def check_plan_limits(
        db: AsyncSession,
        user: User,
        domain: str
    ) -> Dict[str, Any]:
        """Check if user can make prediction based on plan limits"""
        subscription = await BillingService.get_subscription(db, user)
        plan_id = subscription.plan_id if subscription else "free"
        plan = SUBSCRIPTION_PLANS.get(plan_id, SUBSCRIPTION_PLANS["free"])
        
        # Check domain access
        domains_allowed = plan["domains_allowed"]
        if domains_allowed != "all" and domain not in domains_allowed:
            return {
                "allowed": False,
                "reason": f"Domain '{domain}' not available on {plan['name']} plan",
                "upgrade_to": "growth"  # Suggest upgrade
            }
        
        # Check credits
        credit_cost = BillingService.get_credit_cost(domain)
        if user.credits_balance < credit_cost:
            return {
                "allowed": False,
                "reason": f"Insufficient credits. Need {credit_cost}, have {user.credits_balance}",
                "upgrade_to": None
            }
        
        return {
            "allowed": True,
            "credit_cost": credit_cost
        }
    
    # ================================
    # Stripe Integration (Placeholder)
    # ================================
    
    @staticmethod
    async def create_checkout_session(
        user: User,
        plan_id: Optional[str] = None,
        package_id: Optional[str] = None,
        billing_interval: BillingInterval = BillingInterval.MONTHLY,
        success_url: str = "",
        cancel_url: str = ""
    ) -> Dict[str, str]:
        """
        Create Stripe checkout session.
        In production, this would use the Stripe API.
        """
        # Placeholder for Stripe integration
        # In production:
        # import stripe
        # stripe.api_key = settings.STRIPE_SECRET_KEY
        # session = stripe.checkout.Session.create(...)
        
        session_id = f"cs_{secrets.token_hex(16)}"
        
        return {
            "checkout_url": f"https://checkout.stripe.com/pay/{session_id}",
            "session_id": session_id
        }
    
    @staticmethod
    async def handle_webhook(payload: bytes, signature: str) -> Dict[str, Any]:
        """
        Handle Stripe webhook events.
        In production, this would verify and process Stripe webhooks.
        """
        # Placeholder for Stripe webhook handling
        # In production:
        # import stripe
        # event = stripe.Webhook.construct_event(payload, signature, settings.STRIPE_WEBHOOK_SECRET)
        # Process event...
        
        return {"status": "processed"}
    
    @staticmethod
    async def create_customer(user: User) -> str:
        """
        Create Stripe customer for user.
        In production, this would use the Stripe API.
        """
        # Placeholder
        customer_id = f"cus_{secrets.token_hex(12)}"
        return customer_id
    
    @staticmethod
    async def get_payment_methods(user: User) -> List[PaymentMethodResponse]:
        """
        Get user's saved payment methods from Stripe.
        In production, this would query Stripe API.
        """
        # Placeholder - would return actual payment methods from Stripe
        return []
    
    @staticmethod
    async def get_invoices(db: AsyncSession, user: User, limit: int = 10) -> List[Invoice]:
        """Get user's invoices"""
        result = await db.execute(
            select(Invoice)
            .where(Invoice.user_id == user.id)
            .order_by(desc(Invoice.created_at))
            .limit(limit)
        )
        return result.scalars().all()


billing_service = BillingService()
