import os
import httpx


class InsuranceAPIClient:
    """
    Client for interacting with Third-Party Micro-Insurance Providers
    to issue automated Goods-in-Transit (GIT) cover.
    """

    def __init__(self):
        self.api_url = os.getenv(
            "INSURANCE_API_URL", "https://api.insurancepartner.com/v1"
        )
        self.api_key = os.getenv("INSURANCE_API_KEY", "")

    async def issue_git_policy(
        self, order_id: str, item_value: float, category: str
    ) -> dict:
        """
        Issues an instant Goods-in-Transit (GIT) micro-insurance policy
        for fragile or high-value spare parts during delivery.
        """
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        payload = {
            "order_reference": order_id,
            "declared_value": item_value,
            "item_category": category,
            "coverage_type": "GIT_FULL_COVER",
        }

        async with httpx.AsyncClient() as client:
            try:
                # Mock call when API Key is missing for local dev
                if not self.api_key:
                    return {
                        "status": "ISSUED",
                        "policy_number": f"POL-GIT-{order_id}",
                        "premium": item_value * 0.01,
                        "coverage": item_value,
                    }

                response = await client.post(
                    f"{self.api_url}/policies/git",
                    headers=headers,
                    json=payload,
                )
                response.raise_for_status()
                return response.json()
            except httpx.HTTPError as e:
                print(f"Error binding insurance policy: {e}")
                return {"status": "FAILED", "reason": str(e)}