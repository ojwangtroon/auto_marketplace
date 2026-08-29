from typing import List, Dict


class TrustEngine:
    """
    Service 3: Tracks vendor performance metrics including response rates,
    defect/return rates, delivery speeds, and overall rating.
    """

    async def get_ranked_vendors(
        self, part_category: str, location_zone: str = None
    ) -> List[Dict]:
        """
        Retrieves and ranks eligible spare parts yards based on performance score.
        """
        # Mock database query yielding vendor metrics
        mock_yards = [
            {
                "yard_id": "YARD_NAIROBI_01",
                "phone_number": "254712345678",
                "response_rate_pct": 98.5,
                "defect_rate_pct": 0.8,
                "avg_response_mins": 4.2,
                "trust_score": 96.4,
            },
            {
                "yard_id": "YARD_KAMPALA_02",
                "phone_number": "254787654321",
                "response_rate_pct": 91.0,
                "defect_rate_pct": 2.1,
                "avg_response_mins": 8.5,
                "trust_score": 88.0,
            },
        ]

        # Sort yards by trust score descending
        ranked_yards = sorted(
            mock_yards, key=lambda x: x["trust_score"], reverse=True
        )
        return ranked_yards

    async def update_vendor_score(
        self, yard_id: str, was_responsive: bool, was_defective: bool
    ):
        """
        Updates vendor score after an order completion or return/dispute.
        """
        # Logic to recalculate Trust Score based on fresh order data
        print(
            f"Updated trust score metrics for {yard_id}. Defective: {was_defective}"
        )