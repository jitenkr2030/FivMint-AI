"""
FivMint AI - Webhook Service
"""
import hmac
import hashlib
import json
import asyncio
from typing import Optional, List
from datetime import datetime
import httpx
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models import Webhook, Prediction, User
from app.schemas import PredictionDomain


class WebhookService:
    """Service for managing and triggering webhooks"""
    
    def __init__(self):
        self.client = httpx.AsyncClient(timeout=10.0)
    
    def _generate_signature(self, payload: str, secret: str) -> str:
        """Generate HMAC signature for webhook payload"""
        return hmac.new(
            secret.encode(),
            payload.encode(),
            hashlib.sha256
        ).hexdigest()
    
    async def trigger_webhooks(
        self,
        db: AsyncSession,
        user: User,
        prediction: dict,
        domain: PredictionDomain
    ):
        """Trigger relevant webhooks for a prediction"""
        # Find matching webhooks
        result = await db.execute(
            select(Webhook)
            .where(Webhook.user_id == user.id)
            .where(Webhook.is_active == True)
            .where(
                (Webhook.domain == domain) | (Webhook.domain == None)
            )
        )
        webhooks = result.scalars().all()
        
        # Filter by probability threshold
        triggered_webhooks = [
            wh for wh in webhooks 
            if prediction['probability'] >= wh.probability_threshold
        ]
        
        # Send webhooks asynchronously
        tasks = [
            self._send_webhook(db, wh, prediction)
            for wh in triggered_webhooks
        ]
        
        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)
    
    async def _send_webhook(
        self,
        db: AsyncSession,
        webhook: Webhook,
        prediction: dict
    ):
        """Send a single webhook"""
        payload = {
            'event': 'prediction.completed',
            'timestamp': datetime.utcnow().isoformat(),
            'data': {
                'prediction_id': prediction['prediction_id'],
                'domain': prediction['domain'].value if hasattr(prediction['domain'], 'value') else prediction['domain'],
                'intent': prediction['intent'],
                'probability': prediction['probability'],
                'confidence': prediction['confidence'],
                'recommended_action': prediction['recommended_action'],
                'threshold_triggered': webhook.probability_threshold
            }
        }
        
        payload_str = json.dumps(payload)
        headers = {
            'Content-Type': 'application/json',
            'X-FivMint-Event': 'prediction.completed',
            'X-FivMint-Timestamp': datetime.utcnow().isoformat()
        }
        
        # Add signature if secret is set
        if webhook.secret:
            signature = self._generate_signature(payload_str, webhook.secret)
            headers['X-FivMint-Signature'] = f"sha256={signature}"
        
        try:
            response = await self.client.post(
                webhook.url,
                content=payload_str,
                headers=headers
            )
            
            # Update webhook stats
            webhook.total_calls += 1
            webhook.last_called_at = datetime.utcnow()
            webhook.last_status_code = response.status_code
            
            if response.is_success:
                webhook.successful_calls += 1
            
            await db.commit()
            
        except Exception as e:
            # Update webhook with error
            webhook.total_calls += 1
            webhook.last_called_at = datetime.utcnow()
            webhook.last_status_code = 0  # Connection error
            await db.commit()
    
    async def test_webhook(
        self,
        db: AsyncSession,
        webhook: Webhook
    ) -> dict:
        """Send a test webhook"""
        test_payload = {
            'event': 'webhook.test',
            'timestamp': datetime.utcnow().isoformat(),
            'data': {
                'message': 'This is a test webhook from FivMint AI',
                'webhook_id': webhook.id
            }
        }
        
        payload_str = json.dumps(test_payload)
        headers = {
            'Content-Type': 'application/json',
            'X-FivMint-Event': 'webhook.test'
        }
        
        if webhook.secret:
            signature = self._generate_signature(payload_str, webhook.secret)
            headers['X-FivMint-Signature'] = f"sha256={signature}"
        
        try:
            response = await self.client.post(
                webhook.url,
                content=payload_str,
                headers=headers
            )
            
            return {
                'success': response.is_success,
                'status_code': response.status_code,
                'response_time_ms': int(response.elapsed.total_seconds() * 1000)
            }
            
        except httpx.TimeoutException:
            return {
                'success': False,
                'error': 'Connection timeout'
            }
        except httpx.ConnectError:
            return {
                'success': False,
                'error': 'Connection failed'
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    async def close(self):
        """Close the HTTP client"""
        await self.client.aclose()


webhook_service = WebhookService()
