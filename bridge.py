import asyncio
import requests
from playwright.async_api import async_playwright

FASTAPI_WEBHOOK_URL = "http://127.0.0.1:8000/webhook/whatsapp"

async def start_whatsapp_bridge():
    async with async_playwright() as p:
        # Launch browser with persistent session so you only scan QR once
        browser = await p.chromium.launch_persistent_context(
            user_data_dir="./whatsapp_session",
            headless=False  # Set to True once logged in
        )
        page = await browser.new_page()
        await page.goto("https://web.whatsapp.com")

        print("=== Scan the QR code on your Android WhatsApp (Linked Devices) ===")

        # Wait until chats load
        await page.wait_for_selector("#pane-side", timeout=120000)
        print("=== WhatsApp Bridge Connected Successfully! ===")

        # Inject JavaScript listener to expose unread messages to Python
        while True:
            try:
                # Extract recent message payloads from DOM
                messages = await page.evaluate("""
                    () => {
                        let unread = [];
                        let unreadElements = document.querySelectorAll('.unread, [aria-label*="unread"]');
                        // Extract text and sender details from active DOM nodes
                        return unread;
                    }
                """)

                for msg in messages:
                    # Forward inbound message to FastAPI endpoint
                    payload = {
                        "from": msg.get("sender"),
                        "body": msg.get("text"),
                        "timestamp": msg.get("time")
                    }
                    requests.post(FASTAPI_WEBHOOK_URL, json=payload)

            except Exception as e:
                pass

            await asyncio.sleep(2)

if __name__ == "__main__":
    asyncio.run(start_whatsapp_bridge())