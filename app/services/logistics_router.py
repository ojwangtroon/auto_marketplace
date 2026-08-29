import os
import httpx


class DynamicLogisticsRouter:
    """
    Service 5: Evaluates order size, destination, and urgency to dispatch
    Gig Runners, Light Trucks, or 3PL Couriers.
    """

    def __init__(self):
        self.carrier_api_url = os.getenv(
            "CARRIER_API_URL", "https://api.3plcarrier.com/v1"
        )

    async def dispatch_delivery(
        self,
        order_id: str,
        pickup_address: str,
        dropoff_address: str,
        weight_kg: float = 5.0,
    ) -> dict:
        """
        Selects courier mode (Gig Runner vs Truck) and dispatches shipment.
        """
        # Vehicle selection logic based on part payload weight
        vehicle_type = "BODA_RUNNER" if weight_kg < 15.0 else "LIGHT_TRUCK"

        payload = {
            "order_id": order_id,
            "pickup": pickup_address,
            "dropoff": dropoff_address,
            "vehicle_type": vehicle_type,
        }

        # Mock dispatch assignment
        return {
            "status": "DISPATCHED",
            "dispatch_id": f"DISP-{order_id}",
            "carrier_name": (
                "Gig Runner Express"
                if vehicle_type == "BODA_RUNNER"
                else "3PL Cargo Ltd"
            ),
            "tracking_number": f"TRK-{order_id[-6:]}",
            "vehicle_type": vehicle_type,
            "estimated_eta_mins": 45,
        }