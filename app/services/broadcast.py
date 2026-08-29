# app/services/broadcast.py
from typing import Dict, Any, List
from app.integrations.whatsapp import WhatsAppClient


class BroadcastEngine:
    """
    Handles broadcasting Request for Quotes (RFQs) to registered scrap yards,
    auto parts vendors, and yards based on category filtering.
    """

    def __init__(self):
        self.wa_client = WhatsAppClient()

    def get_registered_vendors(self, category: str = "GENERAL") -> List[Dict[str, str]]:
        """
        Mock database query to fetch vendors subscribed to a specific part category.
        Replace this with actual database queries (e.g., SQLAlchemy/Tortoise ORM).
        """
        # Example registered vendor phone numbers
        return [
            {"id": "yard_001", "name": "Kirinyaga Auto Spares", "phone": "254700000001"},
            {"id": "yard_002", "name": "Industrial Area Breakers", "phone": "254700000002"},
        ]

    def broadcast_rfq(self, category: str, oem_part_number: str, details: Dict[str, Any]) -> int:
        """
        Formats the buyer's request and broadcasts it via WhatsApp to matching vendors.
        """
        vendors = self.get_registered_vendors(category)

        part_desc = details.get("part_description", "Kipuri")
        chassis = details.get("chassis_number", "UNKNOWN")
        drivetrain = details.get("drivetrain", "N/A")
        engine = details.get("engine_rating", "N/A")

        # Build WhatsApp message payload for vendors
        message = (
            f"📢 *NEW RFQ REQUEST*\n"
            f"----------------------\n"
            f"🔧 *Part:* {part_desc}\n"
            f"🚘 *Chassis/VIN:* {chassis}\n"
            f"⚙️ *Drivetrain:* {drivetrain}\n"
            f"🛞 *Engine Rating:* {engine}\n"
            f"🔢 *OEM Ref:* {oem_part_number or 'N/A'}\n\n"
            f"Reply with: `BID <ORDER_ID> <PRICE_IN_KES> VAT INCLUSIVE/EXCLUSIVE`"
        )

        broadcast_count = 0
        for vendor in vendors:
            try:
                self.wa_client.send_message(to=vendor["phone"], message=message)
                broadcast_count += 1
            except Exception as e:
                print(f"Failed to send broadcast to {vendor['name']}: {e}")

        return broadcast_count