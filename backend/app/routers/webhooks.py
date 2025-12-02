"""
FivMint AI - Webhooks Router
"""
from typing import List
import secrets

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.models import User, Webhook
from app.schemas import WebhookCreate, WebhookResponse, WebhookUpdate
from app.services.auth import get_current_active_user
from app.services.webhooks import webhook_service


router = APIRouter(prefix="/v1/webhooks", tags=["Webhooks"])


@router.post("/", response_model=WebhookResponse)
async def create_webhook(
    request: WebhookCreate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Create a new webhook for prediction alerts.
    
    Webhooks are triggered when predictions exceed the probability threshold.
    """
    # Generate webhook secret
    secret = secrets.token_urlsafe(32)
    
    webhook = Webhook(
        user_id=current_user.id,
        url=request.url,
        domain=request.domain,
        probability_threshold=request.probability_threshold,
        secret=secret,
        is_active=True
    )
    
    db.add(webhook)
    await db.commit()
    await db.refresh(webhook)
    
    return WebhookResponse.model_validate(webhook)


@router.get("/", response_model=List[WebhookResponse])
async def list_webhooks(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """
    List all webhooks for current user.
    """
    result = await db.execute(
        select(Webhook).where(Webhook.user_id == current_user.id)
    )
    webhooks = result.scalars().all()
    
    return [WebhookResponse.model_validate(w) for w in webhooks]


@router.get("/{webhook_id}", response_model=WebhookResponse)
async def get_webhook(
    webhook_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get a specific webhook by ID.
    """
    result = await db.execute(
        select(Webhook)
        .where(Webhook.id == webhook_id)
        .where(Webhook.user_id == current_user.id)
    )
    webhook = result.scalar_one_or_none()
    
    if not webhook:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Webhook not found"
        )
    
    return WebhookResponse.model_validate(webhook)


@router.patch("/{webhook_id}", response_model=WebhookResponse)
async def update_webhook(
    webhook_id: int,
    request: WebhookUpdate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Update a webhook's settings.
    """
    result = await db.execute(
        select(Webhook)
        .where(Webhook.id == webhook_id)
        .where(Webhook.user_id == current_user.id)
    )
    webhook = result.scalar_one_or_none()
    
    if not webhook:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Webhook not found"
        )
    
    if request.url is not None:
        webhook.url = request.url
    if request.probability_threshold is not None:
        webhook.probability_threshold = request.probability_threshold
    if request.is_active is not None:
        webhook.is_active = request.is_active
    
    await db.commit()
    await db.refresh(webhook)
    
    return WebhookResponse.model_validate(webhook)


@router.delete("/{webhook_id}")
async def delete_webhook(
    webhook_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Delete a webhook.
    """
    result = await db.execute(
        select(Webhook)
        .where(Webhook.id == webhook_id)
        .where(Webhook.user_id == current_user.id)
    )
    webhook = result.scalar_one_or_none()
    
    if not webhook:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Webhook not found"
        )
    
    await db.delete(webhook)
    await db.commit()
    
    return {"message": "Webhook deleted successfully"}


@router.post("/{webhook_id}/test")
async def test_webhook(
    webhook_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Send a test request to the webhook URL.
    """
    result = await db.execute(
        select(Webhook)
        .where(Webhook.id == webhook_id)
        .where(Webhook.user_id == current_user.id)
    )
    webhook = result.scalar_one_or_none()
    
    if not webhook:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Webhook not found"
        )
    
    test_result = await webhook_service.test_webhook(db, webhook)
    
    return {
        "webhook_id": webhook_id,
        "url": webhook.url,
        **test_result
    }


@router.get("/{webhook_id}/secret")
async def get_webhook_secret(
    webhook_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get the webhook secret for signature verification.
    """
    result = await db.execute(
        select(Webhook)
        .where(Webhook.id == webhook_id)
        .where(Webhook.user_id == current_user.id)
    )
    webhook = result.scalar_one_or_none()
    
    if not webhook:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Webhook not found"
        )
    
    return {
        "webhook_id": webhook_id,
        "secret": webhook.secret
    }


@router.post("/{webhook_id}/rotate-secret")
async def rotate_webhook_secret(
    webhook_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Rotate the webhook secret.
    """
    result = await db.execute(
        select(Webhook)
        .where(Webhook.id == webhook_id)
        .where(Webhook.user_id == current_user.id)
    )
    webhook = result.scalar_one_or_none()
    
    if not webhook:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Webhook not found"
        )
    
    new_secret = secrets.token_urlsafe(32)
    webhook.secret = new_secret
    await db.commit()
    
    return {
        "webhook_id": webhook_id,
        "new_secret": new_secret,
        "message": "Secret rotated successfully"
    }
