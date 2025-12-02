"""
FivMint AI - Credit Management Service
"""
from typing import Optional, List
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from fastapi import HTTPException, status

from app.models import User, CreditTransaction, Prediction
from app.schemas import CreditPackage, CreditTransactionResponse
from app.config import settings, CREDIT_PACKAGES, DOMAIN_PRICING


class CreditService:
    """Service for managing user credits with domain-based pricing"""
    
    @staticmethod
    def get_credit_cost(domain: str) -> int:
        """
        Get credit cost for a specific domain.
        
        Pricing Tiers:
        - Standard (1 credit): retail, agriculture, hr
        - Professional (2 credits): manufacturing, logistics, telecom
        - Specialty (3 credits): sports
        - Premium (5 credits): healthcare, finance, insurance
        - Critical (10 credits): security, energy, automotive
        """
        domain_info = DOMAIN_PRICING.get(domain.lower())
        if domain_info:
            return domain_info["credits"]
        return settings.CREDIT_COST_PER_PREDICTION
    
    @staticmethod
    def get_domain_tier(domain: str) -> str:
        """Get the pricing tier for a domain"""
        domain_info = DOMAIN_PRICING.get(domain.lower())
        if domain_info:
            return domain_info["tier"]
        return "standard"
    
    @staticmethod
    async def get_balance(db: AsyncSession, user: User) -> dict:
        """Get user's credit balance and recent transactions"""
        # Get recent transactions
        result = await db.execute(
            select(CreditTransaction)
            .where(CreditTransaction.user_id == user.id)
            .order_by(desc(CreditTransaction.created_at))
            .limit(10)
        )
        transactions = result.scalars().all()
        
        return {
            'credits_balance': user.credits_balance,
            'total_credits_used': user.total_credits_used,
            'tier': user.tier,
            'recent_transactions': [
                CreditTransactionResponse.model_validate(t) for t in transactions
            ]
        }
    
    @staticmethod
    async def consume_credits(
        db: AsyncSession,
        user: User,
        domain: str,
        prediction_id: str,
        description: str = None
    ) -> int:
        """
        Consume credits for a prediction based on domain pricing.
        Returns the number of credits consumed.
        """
        # Get domain-specific credit cost
        amount = CreditService.get_credit_cost(domain)
        
        if user.credits_balance < amount:
            raise HTTPException(
                status_code=status.HTTP_402_PAYMENT_REQUIRED,
                detail={
                    "error": "insufficient_credits",
                    "message": f"Insufficient credits. Balance: {user.credits_balance}, Required: {amount}",
                    "balance": user.credits_balance,
                    "required": amount,
                    "domain": domain,
                    "tier": CreditService.get_domain_tier(domain)
                }
            )
        
        # Deduct credits
        user.credits_balance -= amount
        user.total_credits_used += amount
        
        # Record transaction with domain info
        transaction = CreditTransaction(
            user_id=user.id,
            amount=-amount,
            transaction_type="usage",
            description=description or f"Prediction: {domain}",
            prediction_id=prediction_id,
            domain=domain,
            balance_after=user.credits_balance
        )
        db.add(transaction)
        await db.commit()
        
        return amount
    
    @staticmethod
    async def add_credits(
        db: AsyncSession,
        user: User,
        amount: int,
        transaction_type: str = "purchase",
        description: str = None,
        payment_id: str = None
    ) -> CreditTransaction:
        """Add credits to user account"""
        user.credits_balance += amount
        
        transaction = CreditTransaction(
            user_id=user.id,
            amount=amount,
            transaction_type=transaction_type,
            description=description or f"Added {amount} credits",
            payment_id=payment_id,
            balance_after=user.credits_balance
        )
        db.add(transaction)
        await db.commit()
        await db.refresh(transaction)
        
        return transaction
    
    @staticmethod
    async def purchase_package(
        db: AsyncSession,
        user: User,
        package_id: str,
        payment_id: Optional[str] = None
    ) -> CreditTransaction:
        """Purchase a credit package"""
        package = CREDIT_PACKAGES.get(package_id)
        if not package:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid package: {package_id}"
            )
        
        # In production, this would verify payment with Stripe/payment gateway
        # For demo, we just add the credits
        
        transaction = await CreditService.add_credits(
            db=db,
            user=user,
            amount=package["credits"],
            transaction_type="purchase",
            description=f"Purchased {package['name']}",
            payment_id=payment_id or f"demo_{datetime.utcnow().timestamp()}"
        )
        
        return transaction
    
    @staticmethod
    async def refund_credits(
        db: AsyncSession,
        user: User,
        amount: int,
        reason: str,
        prediction_id: Optional[str] = None
    ) -> CreditTransaction:
        """Refund credits to user account"""
        return await CreditService.add_credits(
            db=db,
            user=user,
            amount=amount,
            transaction_type="refund",
            description=reason
        )
    
    @staticmethod
    async def get_transaction_history(
        db: AsyncSession,
        user: User,
        limit: int = 50,
        offset: int = 0,
        transaction_type: Optional[str] = None
    ) -> List[CreditTransaction]:
        """Get user's transaction history with optional filtering"""
        query = select(CreditTransaction).where(CreditTransaction.user_id == user.id)
        
        if transaction_type:
            query = query.where(CreditTransaction.transaction_type == transaction_type)
        
        query = query.order_by(desc(CreditTransaction.created_at)).offset(offset).limit(limit)
        
        result = await db.execute(query)
        return result.scalars().all()
    
    @staticmethod
    def get_available_packages() -> List[dict]:
        """Get list of available credit packages"""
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
    async def estimate_usage(
        db: AsyncSession,
        user: User,
        domain: str,
        predictions_count: int = 1
    ) -> dict:
        """Estimate credit usage for predictions in a specific domain"""
        credits_per_prediction = CreditService.get_credit_cost(domain)
        credits_needed = predictions_count * credits_per_prediction
        
        return {
            'domain': domain,
            'tier': CreditService.get_domain_tier(domain),
            'credits_per_prediction': credits_per_prediction,
            'predictions_count': predictions_count,
            'credits_needed': credits_needed,
            'credits_available': user.credits_balance,
            'can_proceed': user.credits_balance >= credits_needed,
            'credits_after': max(0, user.credits_balance - credits_needed),
            'max_predictions_possible': user.credits_balance // credits_per_prediction
        }
    
    @staticmethod
    async def get_usage_by_domain(
        db: AsyncSession,
        user: User,
        days: int = 30
    ) -> dict:
        """Get credit usage breakdown by domain"""
        from datetime import timedelta
        
        cutoff = datetime.utcnow() - timedelta(days=days)
        
        result = await db.execute(
            select(CreditTransaction)
            .where(
                CreditTransaction.user_id == user.id,
                CreditTransaction.transaction_type == "usage",
                CreditTransaction.created_at >= cutoff
            )
            .order_by(desc(CreditTransaction.created_at))
        )
        transactions = result.scalars().all()
        
        # Aggregate by domain
        usage_by_domain = {}
        for t in transactions:
            domain = t.domain or "unknown"
            if domain not in usage_by_domain:
                usage_by_domain[domain] = {
                    "domain": domain,
                    "tier": CreditService.get_domain_tier(domain),
                    "credits_used": 0,
                    "prediction_count": 0
                }
            usage_by_domain[domain]["credits_used"] += abs(t.amount)
            usage_by_domain[domain]["prediction_count"] += 1
        
        return {
            "period_days": days,
            "total_credits_used": sum(d["credits_used"] for d in usage_by_domain.values()),
            "total_predictions": sum(d["prediction_count"] for d in usage_by_domain.values()),
            "usage_by_domain": list(usage_by_domain.values())
        }
    
    @staticmethod
    def get_pricing_table() -> List[dict]:
        """Get complete pricing table for all domains"""
        return [
            {
                "domain": domain,
                "tier": info["tier"],
                "credits_per_call": info["credits"],
                "description": info["description"]
            }
            for domain, info in DOMAIN_PRICING.items()
        ]


credit_service = CreditService()
