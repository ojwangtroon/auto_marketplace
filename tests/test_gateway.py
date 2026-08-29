import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.config import settings

client = TestClient(app)


def test_whatsapp_webhook_verification_success():
    """Test WhatsApp webhook handshake with valid token."""
    response = client.get(
        f"/webhook/whatsapp?hub.mode=subscribe&hub.verify_token={settings.VERIFY_TOKEN}&hub.challenge=123456"
    )
    assert response.status_code == 200
    assert response.text == "123456"


def test_whatsapp_webhook_verification_failure():
    """Test WhatsApp webhook handshake with invalid token."""
    response = client.get(
        "/webhook/whatsapp?hub.mode=subscribe&hub.verify_token=INVALID_TOKEN&hub.challenge=123456"
    )
    assert response.status_code == 403


def test_create_part_request_endpoint():
    """Test API endpoint for part requests from PWA / Web Dashboard."""
    payload = {
        "buyer_id": "BUYER_99",
        "chassis_number": "KDJ150",
        "part_description": "headlight left",
        "category": "LIGHTING"
    }
    response = client.post("/api/v1/orders/request", json=payload)

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "BROADCAST_SENT"
    assert "oem_part_number" in data
    assert "broadcast_id" in data