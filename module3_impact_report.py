import json
import logging
from typing import TypedDict, Optional, List
from utils.gemini_client import generate_content

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Constants for sustainability calculations
PLASTIC_WEIGHT_PER_100_UNITS_MIN = 0.8  # kg
PLASTIC_WEIGHT_PER_100_UNITS_MAX = 1.2  # kg
CARBON_PER_KG_PLASTIC_MIN = 2.0  # kg CO₂e
CARBON_PER_KG_PLASTIC_MAX = 4.0  # kg CO₂e
GEMINI_TEMPERATURE = 0.5
GEMINI_MODEL = "gemini-2.5-flash"
MAX_OUTPUT_TOKENS = 2048  # Increased to prevent truncation

class OrderItem(TypedDict):
    """Structure for order items."""
    name: str
    quantity: int
    plastic_alternative: Optional[bool]

class ImpactReport(TypedDict):
    """Structure for impact report response."""
    plastic_saved_kg: float
    carbon_avoided_kg: float
    local_sourcing_impact: str
    impact_statement: str

def validate_order_items(order_items: List[OrderItem]) -> None:
    if not order_items:
        raise ValueError("Order items list cannot be empty")
    
    for idx, item in enumerate(order_items):
        if not isinstance(item, dict):
            raise ValueError(f"Item {idx} must be a dictionary")
        if "name" not in item or "quantity" not in item:
            raise ValueError(f"Item {idx} missing 'name' or 'quantity' field")
        if not isinstance(item["quantity"], int) or item["quantity"] <= 0:
            raise ValueError(f"Item {idx} quantity must be a positive integer")

def generate_impact_report(order_items: List[OrderItem], order_total_qty: Optional[int] = None) -> dict:
    validate_order_items(order_items)
    
    items_str = "\n".join([f"- {item['quantity']} × {item['name']}" for item in order_items])

    prompt = f"""You are an expert in sustainability impact calculation for eco-friendly products.

Order summary:
{items_str}

Total approximate quantity: {order_total_qty or 'not specified'}

Generate realistic estimated impact numbers using common industry logic:
- Plastic saved (kg): assume most alternatives replace ~{PLASTIC_WEIGHT_PER_100_UNITS_MIN}–{PLASTIC_WEIGHT_PER_100_UNITS_MAX} kg plastic per 100 units depending on product
- Carbon avoided (kg CO₂e): ~{CARBON_PER_KG_PLASTIC_MIN}–{CARBON_PER_KG_PLASTIC_MAX} kg per kg plastic saved
- Local sourcing impact: short positive summary if many items sound local/natural (bamboo, bagasse, etc.)

Return **ONLY** the raw JSON object - nothing else.
- NO markdown, NO code blocks like ```json
- Do NOT add any prefix like "Here is the JSON" or backticks.
- The response MUST start with {{ and end with }} exactly.
- All strings must be properly escaped and closed.
- Output valid, complete JSON only.

Example structure (do NOT include this text in output):
{{
  "plastic_saved_kg": 12.5,
  "carbon_avoided_kg": 37.8,
  "local_sourcing_impact": "Supports local farmers by using agricultural waste.",
  "impact_statement": "Your order has prevented significant plastic pollution and reduced carbon emissions. Thank you for choosing sustainable alternatives!"
}}
"""

    try:
        raw = generate_content(
            prompt,
            model=GEMINI_MODEL,
            temperature=GEMINI_TEMPERATURE,
            max_output_tokens=MAX_OUTPUT_TOKENS   # <-- prevents truncation
        )
        
        # Debug: show original raw
        logger.debug(f"Raw Gemini response (before cleaning):\n{raw}")
        
        # Clean typical Gemini artifacts
        raw_clean = raw.strip()
        if raw_clean.startswith("```json"):
            raw_clean = raw_clean[7:].strip()
        if raw_clean.endswith("```"):
            raw_clean = raw_clean[:-3].strip()
        raw_clean = raw_clean.removeprefix("```").removesuffix("```").strip()
        
        # If seems truncated (missing closing brace), log warning
        if not raw_clean.endswith("}"):
            logger.warning("Response appears truncated - no closing }. Attempting basic fix for debug.")
            raw_clean += '"}'  # crude fix just to see if parseable
        
        logger.debug(f"Cleaned response:\n{raw_clean}")
        
        data = json.loads(raw_clean)
        
        # Validate required fields
        required_fields = {"plastic_saved_kg", "carbon_avoided_kg", "local_sourcing_impact", "impact_statement"}
        if not all(field in data for field in required_fields):
            missing = required_fields - set(data.keys())
            raise ValueError(f"Missing fields in response: {missing}")
        
        logger.info(f"Impact report generated successfully. Plastic saved: {data['plastic_saved_kg']} kg")
        return data
        
    except json.JSONDecodeError as e:
        logger.error(f"JSON parse error: {e}")
        logger.error(f"Raw (original): {raw}")
        logger.error(f"Cleaned attempt: {raw_clean if 'raw_clean' in locals() else 'N/A'}")
        return {"error": f"Failed to parse JSON: {str(e)}", "raw": raw}
    except ValueError as e:
        logger.error(f"Validation error: {e}")
        return {"error": str(e)}
    except Exception as e:
        logger.error(f"Unexpected error generating impact report: {e}")
        return {"error": f"Unexpected error: {str(e)}"}


# Entry point for testing
if __name__ == "__main__":
    logger.info("Running impact report test...")
    
    sample_order: List[OrderItem] = [
        {"name": "Bamboo Plates", "quantity": 300},
        {"name": "Compostable Garbage Bags (10L)", "quantity": 400},
        {"name": "Areca Leaf Plates", "quantity": 150},
    ]
    
    try:
        result = generate_impact_report(sample_order, order_total_qty=850)
        print("\n" + "="*60)
        print("IMPACT REPORT")
        print("="*60)
        print(json.dumps(result, indent=2))
    except ValueError as e:
        logger.error(f"Invalid input: {e}")
        print(f"Error: {e}")