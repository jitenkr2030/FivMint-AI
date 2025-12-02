"""
FivMint AI - Credits Router
"""
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models import User
from app.schemas import (
    CreditPackage, CreditPurchaseRequest, CreditTransactionResponse,
    CreditBalanceResponse
)
from app.services.auth import get_current_active_user
from app.services.credits import credit_service


router = APIRouter(prefix="/v1/credits", tags=["Credits"])


@router.get("/balance", response_model=CreditBalanceResponse)
async def get_credit_balance(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get current credit balance and recent transactions.
    """
    balance_info = await credit_service.get_balance(db, current_user)
    return CreditBalanceResponse(**balance_info)


@router.get("/packages")
async def list_credit_packages():
    """
    List available credit packages for purchase.
    
    Packages:
    - 10K Credits: $50 ($0.005/credit)
    - 50K Credits: $200 ($0.004/credit)
    - 100K Credits: $350 ($0.0035/credit)
    - 500K Credits: $1,500 ($0.003/credit)
    - 1M Credits: $2,500 ($0.0025/credit)
    """
    return credit_service.get_available_packages()


@router.post("/purchase", response_model=CreditTransactionResponse)
async def purchase_credits(
    request: CreditPurchaseRequest,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Purchase a credit package.
    
    In production, this would integrate with Stripe/payment gateway.
    For demo purposes, credits are added immediately.
    """
    transaction = await credit_service.purchase_package(
        db=db,
        user=current_user,
        package_id=request.package_id,
        payment_id=request.payment_method_id
    )
    
    return CreditTransactionResponse.model_validate(transaction)


@router.get("/transactions", response_model=List[CreditTransactionResponse])
async def list_transactions(
    limit: int = 50,
    offset: int = 0,
    transaction_type: str = None,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """
    List credit transaction history.
    
    Optionally filter by transaction_type: purchase, usage, refund, bonus, subscription
    """
    transactions = await credit_service.get_transaction_history(
        db=db,
        user=current_user,
        limit=limit,
        offset=offset,
        transaction_type=transaction_type
    )
    
    return [CreditTransactionResponse.model_validate(t) for t in transactions]


@router.get("/pricing")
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
    return {
        "pricing_table": credit_service.get_pricing_table(),
        "tiers": {
            "standard": {
                "credits_per_call": 1,
                "domains": ["retail", "agriculture", "hr"],
                "description": "High volume, moderate value"
            },
            "professional": {
                "credits_per_call": 2,
                "domains": ["manufacturing", "logistics", "telecom"],
                "description": "Operational efficiency"
            },
            "specialty": {
                "credits_per_call": 3,
                "domains": ["sports"],
                "description": "Entertainment, gaming"
            },
            "premium": {
                "credits_per_call": 5,
                "domains": ["healthcare", "finance", "insurance"],
                "description": "Regulatory, high-stakes decisions"
            },
            "critical": {
                "credits_per_call": 10,
                "domains": ["security", "energy", "automotive"],
                "description": "Safety-critical, real-time"
            }
        }
    }


@router.get("/estimate/{domain}")
async def estimate_domain_usage(
    domain: str,
    predictions_count: int = 1,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Estimate credit usage for predictions in a specific domain.
    """
    return await credit_service.estimate_usage(
        db=db,
        user=current_user,
        domain=domain,
        predictions_count=predictions_count
    )


@router.get("/usage")
async def get_usage_breakdown(
    days: int = 30,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get credit usage breakdown by domain for the specified period.
    """
    return await credit_service.get_usage_by_domain(db, current_user, days=days)
