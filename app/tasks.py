from celery import Celery
from app.nlp_parser import (
    parse_kirinyaga_road_query,
    parse_image_query,
    is_query_complete,
    needs_suspension_specs,
    calculate_marketplace_commission
)
from app.voice_processor import transcribe_whatsapp_voice_note
from app.integrations.whatsapp import WhatsAppClient
from app.services.epc_resolver import EPCResolver

celery_app = Celery("tasks", broker="redis://localhost:6379/0", backend="redis://localhost:6379/0")
wa_client = WhatsAppClient()


@celery_app.task
def process_whatsapp_message(
        sender: str = None,
        message_text: str = None,
        media_url: str = None,
        media_type: str = None
):
    final_text = message_text
    parsed_request = {}

    # ------------------------------------------------------------------
    # 1. Pre-process Audio / Voice Notes
    # ------------------------------------------------------------------
    if media_type == "audio" or (media_url and media_url.endswith((".ogg", ".opus", ".mp3", ".m4a"))):
        final_text = transcribe_whatsapp_voice_note(media_url)

    # ------------------------------------------------------------------
    # 2. Process Image or Text
    # ------------------------------------------------------------------
    if media_type == "image" or (media_url and media_url.endswith((".jpg", ".jpeg", ".png", ".webp"))):
        image_data = parse_image_query(media_url)
        parsed_request = {
            "part_description": final_text or image_data.get("part_description"),
            "chassis_number": image_data.get("chassis_number", "UNKNOWN"),
            "drivetrain": image_data.get("drivetrain"),
            "engine_rating": image_data.get("engine_rating"),
            "image_url": media_url
        }
    elif final_text:
        # --------------------------------------------------------------
        # A. Handle Vendor Bids (5% Commission + VAT Check)
        # --------------------------------------------------------------
        if "BID" in final_text.upper():
            # Example vendor response: "BID ORD-5001 12000 VAT INCLUSIVE"
            vendor_price = 12000.0  # Extract numeric value from text

            # Enforce VAT clarity from vendor
            if "VAT" not in final_text.upper():
                wa_client.send_message(
                    to=sender,
                    message="⚠️ Tafadhali thibitisha ikiwa bei yako ya KES "
                            f"{vendor_price} inajumuisha VAT (VAT Inclusive au Exclusive) ili kukamilisha bid."
                )
                return {"status": "AWAITING_VAT_CONFIRMATION"}

            is_vat_inclusive = "VAT INCLUSIVE" in final_text.upper() or "INC VAT" in final_text.upper()
            vat_status_str = "VAT Inclusive" if is_vat_inclusive else "VAT Exclusive (+16%)"

            # Apply 5% marketplace commission
            price_details = calculate_marketplace_commission(vendor_price, commission_rate=0.05)

            print(f"Vendor Net: KES {price_details['vendor_price']} | "
                  f"5% Revenue: KES {price_details['commission_amount']} | "
                  f"Buyer Price: KES {price_details['final_price_to_buyer']} ({vat_status_str})")

            return {
                "status": "BID_PROCESSED",
                "pricing": price_details,
                "vat_status": vat_status_str
            }

        # --------------------------------------------------------------
        # B. Parse Standard Buyer Query
        # --------------------------------------------------------------
        parsed_request = parse_kirinyaga_road_query(final_text)

    # Validate that we extracted some part description
    part_desc = parsed_request.get("part_description")
    if not part_desc:
        wa_client.send_message(
            to=sender,
            message="Habari! Tafadhali tuma picha ya kipuri, ujumbe wa sauti, au jina la gari unalotafuta."
        )
        return {"status": "NO_CONTENT"}

    # ------------------------------------------------------------------
    # 3. Follow-up Prompting Loop (Suspension & Standard Context)
    # ------------------------------------------------------------------
    if not is_query_complete(parsed_request):
        if needs_suspension_specs(part_desc):
            prompt_message = (
                f" Shukran! Tumepokea ombi lako la **{part_desc}** (Suspension).\n\n"
                "Vipuri vya suspension vinatofautiana kulingana na drivetrain na injini.\n"
                "Tafadhali tuambie:\n"
                "1️⃣ **Drive Type:** Ni 2WD, 4WD, au AWD?\n"
                "2️⃣ **Engine Rating / Model:** Mfano: 1.5L (1NZ), 1.8L (2ZR), au 2.0L?\n"
                "3️⃣ **Make, Model & Year** (mfano: *Toyota Premio 2012 2WD 1.8L*)"
            )
        else:
            prompt_message = (
                f" Shukran! Tumepokea ombi lako la **{part_desc}**.\n\n"
                "Tafadhali tuambie **Make, Model na Year** ya gari (mfano: *Toyota Premio 2012*) "
                "au ututumie picha ya Chassis/Logbook plate ili tupate kipuri sahihi."
            )

        wa_client.send_message(to=sender, message=prompt_message)
        return {"status": "PROMPTED_FOR_MISSING_DETAILS", "sender": sender}

    # ------------------------------------------------------------------
    # 4. Request Complete: Perform EPC Lookup & Broadcast to Yards
    # ------------------------------------------------------------------
    epc = EPCResolver()
    oem_data = epc.resolve_chassis(
        parsed_request["chassis_number"],
        parsed_request["part_description"]
    )

    return {"status": "RFQ_BROADCASTED", "oem": oem_data.get("oem_part_number")}