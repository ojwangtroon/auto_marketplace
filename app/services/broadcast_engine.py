import uuid
from typing import List, Dict
from app.services.trust_engine import TrustEngine
from app.integrations.whatsapp import WhatsAppClient


class BroadcastEngine:
    """
    Service 2: Manages targeted broadcast requests and bidding dispatch
    to qualified spare parts yards based on Trust Engine ratings.
    """

    def __init__(self):
        self.trust_engine = TrustEngine()
        self.whatsapp_client = WhatsAppClient()

    async def get_eligible_yards(
        self, part_category: str, oem_part_number: str
    ) -> List[Dict]:
        """
        Queries Service 3 (Trust Engine) to retrieve qualified vendors
        matching the component category.
        """
        ranked_vendors = await self.trust_engine.get_ranked_vendors(
            part_category=part_category
        )
        # Filter yards with high trust score (e.g. >= 80)
        eligible_yards = [
            yard for yard in ranked_vendors if yard.get("trust_score", 0) >= 80.0
        ]
        return eligible_yards

    async def dispatch_bids(
        self, target_yards: List[Dict], oem_data: Dict
    ) -> str:
        """
        Generates a unique broadcast session ID and alerts candidate yards via WhatsApp.
        """
        broadcast_id = f"BC-{uuid.uuid4().hex[:8].upper()}"
        part_name = oem_data.get("part_name", "Auto Part")
        oem_no = oem_data.get("oem_part_number", "N/A")

        # Compose WhatsApp bid request message template for yard clerks
        message_body = (
            f"🚘 *NEW BID REQUEST [{broadcast_id}]*\n\n"
            f"Part: {part_name}\n"
            f"OEM No: {oem_no}\n"
            f"Vehicle: {oem_data.get('chassis', 'JDM Unit')}\n\n"
            f"Reply with:\n"
            f"1️⃣ Price (KSh)\n"
            f"2️⃣ Condition (New/Used/Refurbished)\n"
            f"3️⃣ Photo attachment"
        )

        # Dispatch WhatsApp alerts to all target yards
        for yard in target_yards:
            yard_phone = yard.get("phone_number")
            if yard_phone:
                await self.whatsapp_client.send_text_message(
                    recipient_phone=yard_phone, message_body=message_body
                )

        return broadcast_id