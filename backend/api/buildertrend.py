"""
NoblePort Buildertrend Integration API

Endpoints for managing the Buildertrend connection,
testing connectivity, and handling webhook callbacks.
"""

import hashlib
import hmac
import logging
import json
from typing import Any

from fastapi import APIRouter, Header, HTTPException, Request

from backend.config.settings import settings
from backend.integrations.buildertrend_client import (
    BuildertrendAuthError,
    BuildertrendClient,
)

logger = logging.getLogger(__name__)
router = APIRouter()
webhook_router = APIRouter()


@router.get("/status")
async def buildertrend_status():
    """Check Buildertrend integration configuration status."""
    return {
        "configured": settings.buildertrend_api_key is not None
        or settings.buildertrend_username is not None,
        "base_url": settings.buildertrend_base_url,
        "company_id": settings.buildertrend_company_id,
        "sync_mode": settings.buildertrend_sync_mode.value,
        "sync_interval_minutes": settings.buildertrend_sync_interval_minutes,
        "rate_limit_rpm": settings.buildertrend_rate_limit_rpm,
    }


@router.post("/test-connection")
async def test_buildertrend_connection():
    """Test connectivity to Buildertrend API."""
    client = BuildertrendClient()
    try:
        result = await client.test_connection()
        return result
    except BuildertrendAuthError:
        raise HTTPException(
            status_code=401,
            detail="Buildertrend authentication failed",
        )
    finally:
        await client.close()


@webhook_router.post("/webhook")
async def buildertrend_webhook(
    request: Request,
    x_bt_signature: str | None = Header(None, alias="X-BT-Signature"),
):
    """
    Receive webhook callbacks from Buildertrend.
    Validates signature and queues sync operations for changed entities.
    """
    body = await request.body()

    secret = settings.buildertrend_webhook_secret
    if not secret or not secret.strip():
        raise HTTPException(503, "Webhook verification is not configured")
    expected = hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()
    if not x_bt_signature or not x_bt_signature.isascii() or not hmac.compare_digest(expected, x_bt_signature):
        raise HTTPException(401, "Invalid webhook signature")

    try:
        payload: dict[str, Any] = json.loads(body)
    except (ValueError, UnicodeDecodeError):
        raise HTTPException(400, "Invalid payload") from None
    if not isinstance(payload, dict):
        raise HTTPException(400, "Invalid payload")
    event_type = payload.get("event", "unknown")
    entity_type = payload.get("entityType", "unknown")
    entity_id = payload.get("entityId")

    logger.info(
        f"Buildertrend webhook received: {event_type} for {entity_type} ({entity_id})"
    )

    # In a production system, this would queue a targeted sync job
    # via Celery or similar task queue. For now, log and acknowledge.
    return {
        "status": "received",
        "event": event_type,
        "entity_type": entity_type,
        "entity_id": entity_id,
    }
