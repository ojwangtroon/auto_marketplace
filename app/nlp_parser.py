import json
import requests
from PIL import Image
from io import BytesIO
import google.generativeai as genai

# Keyword registry for suspension components
SUSPENSION_PARTS = [
    "SHOCK ABSORBER", "SHOCK", "CONTROL ARM", "BUSH", "BUSHING",
    "COIL SPRING", "SPRING", "STABILIZER LINK", "SWAY BAR",
    "BALL JOINT", "TIE ROD", "RACK END", "HUB BEARING", "TRAILING ARM"
]


def needs_suspension_specs(part_desc: str) -> bool:
    """
    Checks if the requested part is a suspension component requiring
    drivetrain (2WD/4WD/AWD) and engine displacement/rating details.
    """
    if not part_desc:
        return False
    desc_upper = part_desc.upper()
    return any(p in desc_upper for p in SUSPENSION_PARTS)


def parse_kirinyaga_road_query(text: str) -> dict:
    """
    Parses Swahili/Sheng/English text queries for car parts, chassis codes,
    drivetrain, and engine specifications using Gemini.
    """
    try:
        prompt = f"""
        Extract the structured auto parts request from this buyer message: "{text}"

        Identify:
        - part_description: Standardized part name.
        - chassis_number: Chassis code or VIN if present, else "UNKNOWN".
        - drivetrain: '2WD', '4WD', or 'AWD' if mentioned, else null.
        - engine_rating: Engine capacity/code (e.g. '1.8L', '1NZ-FE') if mentioned, else null.

        Return strictly valid JSON:
        {{
            "part_description": "string or null",
            "chassis_number": "string",
            "drivetrain": "string or null",
            "engine_rating": "string or null"
        }}
        """
        model = genai.GenerativeModel("gemini-1.5-flash")
        response = model.generate_content(prompt)
        return json.loads(response.text.strip())
    except Exception as e:
        print(f"Error parsing text query: {e}")
        return {
            "part_description": text,
            "chassis_number": "UNKNOWN",
            "drivetrain": None,
            "engine_rating": None
        }


def parse_image_query(image_url: str) -> dict:
    """
    Downloads an image sent via WhatsApp and uses Gemini Vision to identify
    the auto part, car model, or text/numbers on a VIN plate or logbook.
    """
    try:
        response = requests.get(image_url, timeout=15)
        response.raise_for_status()
        img = Image.open(BytesIO(response.content))

        prompt = """
        You are an expert mechanic and auto parts classifier in Kenya.
        Analyze this photo (car part, broken component, car exterior, or VIN/chassis plate).
        Extract:
        1. "part_description": Standardized part name.
        2. "chassis_number": Chassis code, model name, or VIN if visible, else "UNKNOWN".
        3. "drivetrain": '2WD', '4WD', or 'AWD' if visible/inferable, else null.
        4. "engine_rating": Engine capacity/code if visible, else null.

        Respond ONLY in valid JSON:
        {
            "part_description": "string or null",
            "chassis_number": "string",
            "drivetrain": "string or null",
            "engine_rating": "string or null"
        }
        """

        model = genai.GenerativeModel("gemini-1.5-flash")
        result = model.generate_content([img, prompt])
        return json.loads(result.text.strip())

    except Exception as e:
        print(f"Error parsing image: {e}")
        return {
            "part_description": None,
            "chassis_number": "UNKNOWN",
            "drivetrain": None,
            "engine_rating": None
        }


def is_query_complete(parsed_data: dict) -> bool:
    """
    Validates if enough vehicle context is available to perform an EPC lookup.
    Requires drivetrain and engine rating if the part is a suspension component.
    """
    chassis = parsed_data.get("chassis_number")
    part = parsed_data.get("part_description")

    if not chassis or chassis == "UNKNOWN" or not part:
        return False

    # Check additional requirement for suspension parts
    if needs_suspension_specs(part):
        drivetrain = parsed_data.get("drivetrain")
        engine = parsed_data.get("engine_rating")
        if not drivetrain or not engine:
            return False

    return True


def calculate_marketplace_commission(vendor_price: float, commission_rate: float = 0.05) -> dict:
    """
    Calculates a 5% platform commission on the vendor's price quote.
    """
    commission = round(vendor_price * commission_rate, 2)
    final_buyer_price = round(vendor_price + commission, 2)
    return {
        "vendor_price": vendor_price,
        "commission_amount": commission,
        "final_price_to_buyer": final_buyer_price
    }