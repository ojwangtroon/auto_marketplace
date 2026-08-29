import os
import httpx

class WhatsAppClient:
    """
    Client for interacting with the Meta WhatsApp Cloud API.
    """
    def __init__(self):
        self.access_token = os.getenv("WHATSAPP_TOKEN")
        self.phone_number_id = os.getenv("WHATSAPP_PHONE_ID")
        self.api_url = f"https://graph.facebook.com/v19.0/{self.phone_number_id}/messages"

    async def send_text_message(self, recipient_phone: str, message_body: str):
        """
        Sends a standard text message to a recipient phone number.
        """
        headers = {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json"
        }
        payload = {
            "messaging_product": "whatsapp",
            "to": recipient_phone,
            "type": "text",
            "text": {"body": message_body}
        }

        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(self.api_url, headers=headers, json=payload)
                response.raise_for_status()
                return response.json()
            except httpx.HTTPError as e:
                print(f"Error sending WhatsApp message: {e}")
                return None