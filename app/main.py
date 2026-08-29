from fastapi import FastAPI, Request, HTTPException, Response
from pydantic import BaseModel
from typing import Optional

from app.models import VendorYard, InsurancePartner
from app.integrations.whatsapp import WhatsAppClient
from app.services.epc_resolver import EPCResolver
from app.services.broadcast import BroadcastEngine
from app.tasks import process_whatsapp_message
from app.nlp_parser import calculate_marketplace_commission

app = FastAPI(title="Auto Parts Marketplace API")

wa_client = WhatsAppClient()
epc = EPCResolver()
broadcaster = BroadcastEngine()


# ------------------------------------------------------------------
# 1. Webhook Verification Handshake
# ------------------------------------------------------------------
@app.get("/webhook/whatsapp")
async def verify_whatsapp_webhook(request: Request):
    params = request.query_params
    mode = params.get("hub.mode")
    token = params.get("hub.verify_token")
    challenge = params.get("hub.challenge")

    if mode == "subscribe" and token == "YOUR_VERIFY_TOKEN":
        return Response(content=challenge, media_type="text/plain")

    raise HTTPException(status_code=403, detail="Verification failed")


# ------------------------------------------------------------------
# 2. WhatsApp Ingestion Endpoint
# ------------------------------------------------------------------
@app.post("/webhook/whatsapp")
async def receive_whatsapp_webhook(request: Request):
    data = await request.json()

    sender = data.get("from") or data.get("sender")
    message_text = data.get("body") or data.get("text")
    media_url = data.get("media_url") or data.get("audio_url")
    media_type = data.get("media_type")

    # Fallback for nested Meta Cloud API structures
    if not sender and "entry" in data:
        try:
            msg_obj = data["entry"][0]["changes"][0]["value"]["messages"][0]
            sender = msg_obj.get("from")
            if msg_obj.get("type") == "text":
                message_text = msg_obj["text"].get("body")
            elif msg_obj.get("type") in ["audio", "image"]:
                media_type = msg_obj.get("type")
                media_url = msg_obj[media_type].get("id")
        except (KeyError, IndexError):
            pass

    if sender:
        process_whatsapp_message.delay(
            sender=sender,
            message_text=message_text,
            media_url=media_url,
            media_type=media_type
        )
        return {"status": "accepted", "detail": f"Queued for {sender}"}

    return {"status": "ignored", "detail": "No valid sender found"}


# ------------------------------------------------------------------
# 3. PWA & Web API Schemas and Endpoints
# ------------------------------------------------------------------
class AcceptBidSchema(BaseModel):
    order_id: str
    vendor_id: str
    vendor_bid_amount: float
    is_vat_inclusive: bool


class PartRequestSchema(BaseModel):
    buyer_id: str
    chassis_number: str
    part_description: str
    drivetrain: Optional[str] = None  # 2WD, 4WD, AWD
    engine_rating: Optional[str] = None  # e.g., 1.5L, 1NZ-FE
    category: Optional[str] = "GENERAL"


@app.post("/api/v1/requests")
async def create_part_request(payload: PartRequestSchema):
    oem_data = epc.resolve_chassis(
        chassis=payload.chassis_number,
        part_desc=payload.part_description
    )

    req_dict = payload.model_dump() if hasattr(payload, 'model_dump') else payload.dict()
    broadcaster.broadcast_rfq(
        category=payload.category,
        oem_part_number=oem_data.get("oem_part_number"),
        details=req_dict
    )

    return {
        "status": "RFQ_CREATED",
        "chassis": payload.chassis_number,
        "drivetrain": payload.drivetrain,
        "engine_rating": payload.engine_rating,
        "oem_part_number": oem_data.get("oem_part_number")
    }


@app.post("/api/v1/bids/accept")
async def accept_bid(payload: AcceptBidSchema):
    """
    Computes the 5% platform commission and produces payment breakdown.
    """
    pricing = calculate_marketplace_commission(payload.vendor_bid_amount, commission_rate=0.05)
    vat_label = "VAT Inclusive" if payload.is_vat_inclusive else "VAT Exclusive (+16%)"

    return {
        "status": "BID_ACCEPTED",
        "order_id": payload.order_id,
        "pricing_breakdown": {
            "vendor_net": pricing["vendor_price"],
            "platform_commission_5pct": pricing["commission_amount"],
            "total_payable_by_buyer": pricing["final_price_to_buyer"],
            "vat_status": vat_label
        },
        "payment_instructions": f"Initiate M-Pesa escrow payment for KES {pricing['final_price_to_buyer']}"
    }