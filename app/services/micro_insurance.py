from app.integrations.insurance_api import InsuranceAPIClient


class MicroInsuranceEngine:
    """
    Service 6: Evaluates component fragility, price, and category to bind
    automatic Goods-in-Transit (GIT) micro-insurance policies.
    """

    def __init__(self):
        self.insurance_client = InsuranceAPIClient()

    async def evaluate_and_bind_policy(
        self, order_id: str, declared_value: float, category: str
    ) -> dict:
        """
        Binds GIT policy if order value exceeds threshold or category is high-risk (e.g. ECU, Engine Blocks).
        """
        high_risk_categories = ["ELECTRONICS", "ENGINE", "TRANSMISSION"]
        high_value_threshold = 20000.0  # KSh 20,000 threshold

        # Check if item qualifies for micro-insurance policy
        needs_insurance = (
            declared_value >= high_value_threshold
            or category.upper() in high_risk_categories
        )

        if not needs_insurance:
            return {
                "policy_required": False,
                "status": "SKIPPED",
                "reason": "Order below value threshold and non-fragile category",
            }

        # Issue policy via Integration Client
        policy_result = await self.insurance_client.issue_git_policy(
            order_id=order_id, item_value=declared_value, category=category
        )

        return {"policy_required": True, "policy_details": policy_result}