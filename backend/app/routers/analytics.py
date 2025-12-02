"""
FivMint AI - Analytics Router
"""
from datetime import datetime, timedelta
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_

from app.database import get_db
from app.models import User, Prediction, PredictionStatus
from app.schemas import (
    PredictionDomain, AnalyticsResponse, UsageStats, 
    DomainAccuracy, PredictionResponse, FeatureExplanation
)
from app.services.auth import get_current_active_user


router = APIRouter(prefix="/v1/analytics", tags=["Analytics"])


@router.get("/usage", response_model=UsageStats)
async def get_usage_stats(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get usage statistics for the current user.
    """
    now = datetime.utcnow()
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    week_start = today_start - timedelta(days=now.weekday())
    month_start = today_start.replace(day=1)
    
    # Total predictions
    total_result = await db.execute(
        select(func.count(Prediction.id))
        .where(Prediction.user_id == current_user.id)
    )
    total_predictions = total_result.scalar() or 0
    
    # Today's predictions
    today_result = await db.execute(
        select(func.count(Prediction.id))
        .where(and_(
            Prediction.user_id == current_user.id,
            Prediction.created_at >= today_start
        ))
    )
    predictions_today = today_result.scalar() or 0
    
    # This week's predictions
    week_result = await db.execute(
        select(func.count(Prediction.id))
        .where(and_(
            Prediction.user_id == current_user.id,
            Prediction.created_at >= week_start
        ))
    )
    predictions_this_week = week_result.scalar() or 0
    
    # This month's predictions
    month_result = await db.execute(
        select(func.count(Prediction.id))
        .where(and_(
            Prediction.user_id == current_user.id,
            Prediction.created_at >= month_start
        ))
    )
    predictions_this_month = month_result.scalar() or 0
    
    # Credits used calculations
    credits_today_result = await db.execute(
        select(func.sum(Prediction.credits_consumed))
        .where(and_(
            Prediction.user_id == current_user.id,
            Prediction.created_at >= today_start
        ))
    )
    credits_used_today = credits_today_result.scalar() or 0
    
    credits_week_result = await db.execute(
        select(func.sum(Prediction.credits_consumed))
        .where(and_(
            Prediction.user_id == current_user.id,
            Prediction.created_at >= week_start
        ))
    )
    credits_used_this_week = credits_week_result.scalar() or 0
    
    credits_month_result = await db.execute(
        select(func.sum(Prediction.credits_consumed))
        .where(and_(
            Prediction.user_id == current_user.id,
            Prediction.created_at >= month_start
        ))
    )
    credits_used_this_month = credits_month_result.scalar() or 0
    
    # Average probability
    avg_prob_result = await db.execute(
        select(func.avg(Prediction.probability))
        .where(Prediction.user_id == current_user.id)
    )
    avg_probability = avg_prob_result.scalar() or 0.5
    
    # Average latency
    avg_latency_result = await db.execute(
        select(func.avg(Prediction.latency_ms))
        .where(Prediction.user_id == current_user.id)
    )
    avg_latency_ms = avg_latency_result.scalar() or 0
    
    return UsageStats(
        total_predictions=total_predictions,
        predictions_today=predictions_today,
        predictions_this_week=predictions_this_week,
        predictions_this_month=predictions_this_month,
        credits_used_today=credits_used_today,
        credits_used_this_week=credits_used_this_week,
        credits_used_this_month=credits_used_this_month,
        avg_probability=round(float(avg_probability), 4),
        avg_latency_ms=round(float(avg_latency_ms), 2)
    )


@router.get("/accuracy")
async def get_accuracy_stats(
    domain: Optional[PredictionDomain] = None,
    days: int = Query(default=30, le=365),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get accuracy statistics for verified predictions.
    """
    start_date = datetime.utcnow() - timedelta(days=days)
    
    results = []
    domains = [domain] if domain else list(PredictionDomain)
    
    for d in domains:
        # Total predictions
        total_result = await db.execute(
            select(func.count(Prediction.id))
            .where(and_(
                Prediction.user_id == current_user.id,
                Prediction.domain == d,
                Prediction.created_at >= start_date
            ))
        )
        total = total_result.scalar() or 0
        
        # Verified predictions
        verified_result = await db.execute(
            select(func.count(Prediction.id))
            .where(and_(
                Prediction.user_id == current_user.id,
                Prediction.domain == d,
                Prediction.status == PredictionStatus.VERIFIED,
                Prediction.created_at >= start_date
            ))
        )
        verified = verified_result.scalar() or 0
        
        # Correct predictions (probability > 0.5 and outcome True, or < 0.5 and False)
        correct_high = await db.execute(
            select(func.count(Prediction.id))
            .where(and_(
                Prediction.user_id == current_user.id,
                Prediction.domain == d,
                Prediction.status == PredictionStatus.VERIFIED,
                Prediction.probability >= 0.5,
                Prediction.actual_outcome == True,
                Prediction.created_at >= start_date
            ))
        )
        correct_low = await db.execute(
            select(func.count(Prediction.id))
            .where(and_(
                Prediction.user_id == current_user.id,
                Prediction.domain == d,
                Prediction.status == PredictionStatus.VERIFIED,
                Prediction.probability < 0.5,
                Prediction.actual_outcome == False,
                Prediction.created_at >= start_date
            ))
        )
        correct = (correct_high.scalar() or 0) + (correct_low.scalar() or 0)
        
        accuracy = correct / verified if verified > 0 else 0.0
        
        results.append(DomainAccuracy(
            domain=d,
            total_predictions=total,
            verified_predictions=verified,
            correct_predictions=correct,
            accuracy=round(accuracy, 4),
            brier_score=None  # Would need more complex calculation
        ))
    
    return results


@router.get("/predictions/distribution")
async def get_prediction_distribution(
    domain: Optional[PredictionDomain] = None,
    days: int = Query(default=7, le=90),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get prediction distribution over time.
    """
    start_date = datetime.utcnow() - timedelta(days=days)
    
    query = select(
        func.date(Prediction.created_at).label('date'),
        Prediction.domain,
        func.count(Prediction.id).label('count'),
        func.avg(Prediction.probability).label('avg_probability'),
        func.avg(Prediction.latency_ms).label('avg_latency')
    ).where(and_(
        Prediction.user_id == current_user.id,
        Prediction.created_at >= start_date
    ))
    
    if domain:
        query = query.where(Prediction.domain == domain)
    
    query = query.group_by(
        func.date(Prediction.created_at),
        Prediction.domain
    ).order_by(func.date(Prediction.created_at))
    
    result = await db.execute(query)
    rows = result.all()
    
    distribution = []
    for row in rows:
        distribution.append({
            'date': str(row.date),
            'domain': row.domain.value if row.domain else None,
            'count': row.count,
            'avg_probability': round(float(row.avg_probability or 0), 4),
            'avg_latency_ms': round(float(row.avg_latency or 0), 2)
        })
    
    return distribution


@router.get("/latency")
async def get_latency_stats(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get latency percentiles.
    """
    # Get all latencies
    result = await db.execute(
        select(Prediction.latency_ms)
        .where(Prediction.user_id == current_user.id)
        .where(Prediction.latency_ms.isnot(None))
        .order_by(Prediction.latency_ms)
    )
    latencies = [r[0] for r in result.all()]
    
    if not latencies:
        return {
            'p50': 0,
            'p95': 0,
            'p99': 0,
            'avg': 0,
            'min': 0,
            'max': 0
        }
    
    import numpy as np
    latency_array = np.array(latencies)
    
    return {
        'p50': float(np.percentile(latency_array, 50)),
        'p95': float(np.percentile(latency_array, 95)),
        'p99': float(np.percentile(latency_array, 99)),
        'avg': float(np.mean(latency_array)),
        'min': float(np.min(latency_array)),
        'max': float(np.max(latency_array))
    }


@router.get("/summary", response_model=AnalyticsResponse)
async def get_analytics_summary(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get comprehensive analytics summary.
    """
    # Get usage stats
    usage = await get_usage_stats(current_user, db)
    
    # Get accuracy by domain
    accuracy_by_domain = await get_accuracy_stats(None, 30, current_user, db)
    
    # Get recent predictions
    recent_result = await db.execute(
        select(Prediction)
        .where(Prediction.user_id == current_user.id)
        .order_by(Prediction.created_at.desc())
        .limit(10)
    )
    recent_predictions = recent_result.scalars().all()
    
    recent_responses = [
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
        for p in recent_predictions
    ]
    
    return AnalyticsResponse(
        usage=usage,
        accuracy_by_domain=accuracy_by_domain,
        recent_predictions=recent_responses
    )
