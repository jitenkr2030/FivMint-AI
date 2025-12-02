"""
FivMint AI - Prediction Router
"""
from typing import List, Optional
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, status, Query, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, func

from app.database import get_db
from app.models import User, Prediction, PredictionStatus
from app.schemas import (
    PredictionRequest, PredictionResponse, PredictionDomain,
    BatchPredictionRequest, BatchPredictionResponse,
    PredictionSimulateRequest, PredictionSimulateResponse,
    FeatureExplanation
)
from app.services.auth import get_current_active_user
from app.services.prediction import prediction_engine
from app.services.credits import credit_service
from app.services.webhooks import webhook_service
from app.services.billing import billing_service
from app.config import settings


router = APIRouter(prefix="/v1", tags=["Predictions"])


@router.post("/predict", response_model=PredictionResponse)
async def create_prediction(
    request: PredictionRequest,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Make a prediction for the specified domain and intent.
    
    - **domain**: The prediction domain (security, logistics, finance, etc.)
    - **intent**: The specific prediction intent
    - **window_minutes**: Prediction window (1-60 minutes)
    - **payload**: Domain-specific input data
    
    Credits consumed depend on domain tier:
    - Standard (1 credit): retail, agriculture, hr
    - Professional (2 credits): manufacturing, logistics, telecom
    - Specialty (3 credits): sports
    - Premium (5 credits): healthcare, finance, insurance
    - Critical (10 credits): security, energy, automotive
    """
    domain_str = request.domain.value
    
    # Check plan limits and domain access
    limit_check = await billing_service.check_plan_limits(db, current_user, domain_str)
    if not limit_check.get("allowed"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={
                "error": "plan_limit_exceeded",
                "message": limit_check.get("reason"),
                "upgrade_to": limit_check.get("upgrade_to")
            }
        )
    
    # Get domain-specific credit cost
    credits_needed = credit_service.get_credit_cost(domain_str)
    
    # Check credits
    if current_user.credits_balance < credits_needed:
        raise HTTPException(
            status_code=status.HTTP_402_PAYMENT_REQUIRED,
            detail={
                "error": "insufficient_credits",
                "balance": current_user.credits_balance,
                "required": credits_needed,
                "domain": domain_str,
                "tier": credit_service.get_domain_tier(domain_str)
            }
        )
    
    # Make prediction
    try:
        result = await prediction_engine.predict(
            domain=request.domain,
            intent=request.intent,
            payload=request.payload,
            window_minutes=request.window_minutes
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Prediction failed: {str(e)}"
        )
    
    # Consume credits with domain tracking
    await credit_service.consume_credits(
        db=db,
        user=current_user,
        domain=domain_str,
        prediction_id=result['prediction_id'],
        description=f"{domain_str}/{request.intent} prediction"
    )
    
    # Track usage for billing
    await billing_service.record_usage(db, current_user, domain_str, credits_needed)
    
    # Save prediction to database
    prediction = Prediction(
        prediction_id=result['prediction_id'],
        user_id=current_user.id,
        domain=domain_str,
        intent=request.intent,
        window_minutes=request.window_minutes,
        payload=request.payload,
        probability=result['probability'],
        confidence=result['confidence'],
        recommended_action=result['recommended_action'],
        explain=result['explain'],
        status=PredictionStatus.COMPLETED,
        credits_consumed=credits_needed,
        latency_ms=result['latency_ms'],
        model_version=result['model_version']
    )
    db.add(prediction)
    await db.commit()
    
    # Trigger webhooks in background
    background_tasks.add_task(
        webhook_service.trigger_webhooks,
        db, current_user, result, request.domain
    )
    
    return PredictionResponse(
        prediction_id=result['prediction_id'],
        domain=request.domain,
        intent=request.intent,
        window_minutes=request.window_minutes,
        probability=result['probability'],
        confidence=result['confidence'],
        recommended_action=result['recommended_action'],
        explain=[FeatureExplanation(**e) for e in result['explain']],
        credits_consumed=credits_needed,
        latency_ms=result['latency_ms'],
        timestamp_utc=result['timestamp_utc']
    )


@router.post("/predict/batch", response_model=BatchPredictionResponse)
async def create_batch_predictions(
    request: BatchPredictionRequest,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Make multiple predictions in a single request (max 100).
    
    Note: Batch API is available on Growth plan and above.
    Credits are calculated per domain tier.
    """
    # Check if user has batch API access
    subscription = await billing_service.get_subscription(db, current_user)
    plan_id = subscription.plan_id if subscription else "free"
    
    if plan_id in ["free", "starter"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={
                "error": "feature_not_available",
                "message": "Batch API requires Growth plan or higher",
                "upgrade_to": "growth"
            }
        )
    
    if len(request.predictions) > settings.MAX_BATCH_SIZE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Batch size exceeds maximum of {settings.MAX_BATCH_SIZE}"
        )
    
    # Calculate total credits needed with domain-based pricing
    total_credits = sum(
        credit_service.get_credit_cost(p.domain.value) 
        for p in request.predictions
    )
    
    if current_user.credits_balance < total_credits:
        raise HTTPException(
            status_code=status.HTTP_402_PAYMENT_REQUIRED,
            detail={
                "error": "insufficient_credits",
                "need": total_credits,
                "have": current_user.credits_balance
            }
        )
    
    results = []
    total_latency = 0
    total_credits_consumed = 0
    
    for pred_request in request.predictions:
        domain_str = pred_request.domain.value
        credits_for_this = credit_service.get_credit_cost(domain_str)
        
        try:
            result = await prediction_engine.predict(
                domain=pred_request.domain,
                intent=pred_request.intent,
                payload=pred_request.payload,
                window_minutes=pred_request.window_minutes
            )
            
            # Consume credits for this prediction
            await credit_service.consume_credits(
                db=db,
                user=current_user,
                domain=domain_str,
                prediction_id=result['prediction_id'],
                description=f"Batch: {domain_str}/{pred_request.intent}"
            )
            
            # Save to database
            prediction = Prediction(
                prediction_id=result['prediction_id'],
                user_id=current_user.id,
                domain=domain_str,
                intent=pred_request.intent,
                window_minutes=pred_request.window_minutes,
                payload=pred_request.payload,
                probability=result['probability'],
                confidence=result['confidence'],
                recommended_action=result['recommended_action'],
                explain=result['explain'],
                status=PredictionStatus.COMPLETED,
                credits_consumed=credits_for_this,
                latency_ms=result['latency_ms'],
                model_version=result['model_version']
            )
            db.add(prediction)
            
            total_latency += result['latency_ms']
            total_credits_consumed += credits_for_this
            
            results.append(PredictionResponse(
                prediction_id=result['prediction_id'],
                domain=pred_request.domain,
                intent=pred_request.intent,
                window_minutes=pred_request.window_minutes,
                probability=result['probability'],
                confidence=result['confidence'],
                recommended_action=result['recommended_action'],
                explain=[FeatureExplanation(**e) for e in result['explain']],
                credits_consumed=credits_for_this,
                latency_ms=result['latency_ms'],
                timestamp_utc=result['timestamp_utc']
            ))
            
        except Exception as e:
            # Log error but continue with other predictions
            continue
    
    await db.commit()
    
    return BatchPredictionResponse(
        results=results,
        total_credits_consumed=total_credits_consumed,
        total_latency_ms=total_latency
    )


@router.post("/predict/simulate", response_model=PredictionSimulateResponse)
async def simulate_prediction(
    request: PredictionSimulateRequest,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Simulate a prediction to estimate credits and latency without consuming credits.
    Returns domain-specific credit cost.
    """
    domain_str = request.domain.value
    
    # Get domain-specific credit cost
    estimated_credits = credit_service.get_credit_cost(domain_str)
    domain_tier = credit_service.get_domain_tier(domain_str)
    
    # Estimate latency based on domain tier
    latency_estimates = {
        "standard": 30,
        "professional": 35,
        "specialty": 40,
        "premium": 45,
        "critical": 50
    }
    estimated_latency = latency_estimates.get(domain_tier, 40)
    
    # Check plan limits
    limit_check = await billing_service.check_plan_limits(db, current_user, domain_str)
    
    return PredictionSimulateResponse(
        estimated_credits=estimated_credits,
        estimated_latency_ms=estimated_latency,
        available_credits=current_user.credits_balance,
        can_proceed=current_user.credits_balance >= estimated_credits and limit_check.get("allowed", True)
    )


@router.get("/predict/pricing")
async def get_prediction_pricing():
    """
    Get pricing information for all domains.
    """
    return {
        "pricing_tiers": {
            "standard": {
                "credits": 1,
                "domains": ["retail", "agriculture", "hr"],
                "description": "High volume, moderate value"
            },
            "professional": {
                "credits": 2,
                "domains": ["manufacturing", "logistics", "telecom"],
                "description": "Operational efficiency"
            },
            "specialty": {
                "credits": 3,
                "domains": ["sports"],
                "description": "Entertainment & gaming"
            },
            "premium": {
                "credits": 5,
                "domains": ["healthcare", "finance", "insurance"],
                "description": "Regulatory, high-stakes"
            },
            "critical": {
                "credits": 10,
                "domains": ["security", "energy", "automotive"],
                "description": "Safety-critical, real-time"
            }
        },
        "domains": credit_service.get_pricing_table()
    }


@router.get("/predictions", response_model=List[PredictionResponse])
async def list_predictions(
    domain: Optional[str] = None,
    limit: int = Query(default=50, le=100),
    offset: int = Query(default=0, ge=0),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """
    List user's predictions with optional domain filter.
    """
    query = select(Prediction).where(Prediction.user_id == current_user.id)
    
    if domain:
        query = query.where(Prediction.domain == domain)
    
    query = query.order_by(desc(Prediction.created_at)).offset(offset).limit(limit)
    
    result = await db.execute(query)
    predictions = result.scalars().all()
    
    return [
        PredictionResponse(
            prediction_id=p.prediction_id,
            domain=p.domain,
            intent=p.intent,
            window_minutes=p.window_minutes,
            probability=p.probability,
            confidence=p.confidence,
            recommended_action=p.recommended_action,
            explain=[FeatureExplanation(**e) for e in (p.explain or [])],
            credits_consumed=p.credits_consumed,
            latency_ms=p.latency_ms,
            timestamp_utc=p.created_at
        )
        for p in predictions
    ]


@router.get("/predictions/{prediction_id}", response_model=PredictionResponse)
async def get_prediction(
    prediction_id: str,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get a specific prediction by ID.
    """
    result = await db.execute(
        select(Prediction)
        .where(Prediction.prediction_id == prediction_id)
        .where(Prediction.user_id == current_user.id)
    )
    prediction = result.scalar_one_or_none()
    
    if not prediction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Prediction not found"
        )
    
    return PredictionResponse(
        prediction_id=prediction.prediction_id,
        domain=prediction.domain,
        intent=prediction.intent,
        window_minutes=prediction.window_minutes,
        probability=prediction.probability,
        confidence=prediction.confidence,
        recommended_action=prediction.recommended_action,
        explain=[FeatureExplanation(**e) for e in (prediction.explain or [])],
        credits_consumed=prediction.credits_consumed,
        latency_ms=prediction.latency_ms,
        timestamp_utc=prediction.created_at
    )


@router.post("/predictions/{prediction_id}/verify")
async def verify_prediction(
    prediction_id: str,
    outcome: bool,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Verify a prediction outcome for accuracy tracking.
    """
    result = await db.execute(
        select(Prediction)
        .where(Prediction.prediction_id == prediction_id)
        .where(Prediction.user_id == current_user.id)
    )
    prediction = result.scalar_one_or_none()
    
    if not prediction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Prediction not found"
        )
    
    prediction.actual_outcome = outcome
    prediction.verified_at = datetime.utcnow()
    prediction.status = PredictionStatus.VERIFIED
    
    await db.commit()
    
    return {
        "message": "Prediction verified successfully",
        "prediction_id": prediction_id,
        "predicted_probability": prediction.probability,
        "actual_outcome": outcome
    }
