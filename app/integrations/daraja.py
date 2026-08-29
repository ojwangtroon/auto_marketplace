import os
import httpx
import base64
from datetime import datetime


class DarajaPayEngine:
    def __init__(self):
        self.consumer_key = os.getenv("DARAJA_CONSUMER_KEY")
        self.consumer_secret = os.getenv("DARAJA_CONSUMER_SECRET")
        self.business_shortcode = os.getenv("DARAJA_SHORTCODE")
        self.passkey = os.getenv("DARAJA_PASSKEY")

    async def get_access_token(self) -> str:
        url = "https://api.safaricom.co.ke/oauth/v1/generate?grant_type=client_credentials"
        async with httpx.AsyncClient() as client:
            res = await client.get(url, auth=(self.consumer_key, self.consumer_secret))
            return res.json()["access_token"]

    async def initiate_stk_push(self, phone: str, amount: float, order_id: str):
        """Triggers STK Push to Lock Buyer Funds into Escrow"""
        token = await self.get_access_token()
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        password = base64.b64encode(f"{self.business_shortcode}{self.passkey}{timestamp}".encode()).decode("utf-8")

        headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
        payload = {
            "BusinessShortCode": self.business_shortcode,
            "Password": password,
            "Timestamp": timestamp,
            "TransactionType": "CustomerPayBillOnline",
            "Amount": int(amount),
            "PartyA": phone,
            "PartyB": self.business_shortcode,
            "PhoneNumber": phone,
            "CallBackURL": f"https://api.yourdomain.com/webhook/daraja/stk-callback",
            "AccountReference": f"ESCROW_{order_id}",
            "TransactionDesc": f"Payment for Order #{order_id}"
        }

        async with httpx.AsyncClient() as client:
            res = await client.post("https://api.safaricom.co.ke/mpesa/stkpush/v1/processrequest", headers=headers,
                                    json=payload)
            return res.json()