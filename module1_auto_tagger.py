import json
import logging
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field, ValidationError

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Constants for product categorization
PRIMARY_CATEGORIES = {
    "Packaging", "Tableware", "Bags", "Straws", "Cutlery",
    "Food Containers", "Cleaning", "Personal Care", "Others"
}

SUSTAINABILITY_FILTERS = {
    "plastic-free", "compostable", "vegan", "recycled",
    "biodegradable", "reusable", "eco-friendly", "zero-waste",
    "fsc-certified", "non-toxic"
}

# Gemini configuration
GEMINI_TEMPERATURE = 0.3
GEMINI_MODEL = "gemini-2.5-flash"
MIN_SEO_TAGS = 5
MAX_SEO_TAGS = 10
MAX_TOKENS = 2048  # Increased to avoid truncation

class ProductTaggingOutput(BaseModel):
    """Pydantic model for product tagging output validation."""
    primary_category: str = Field(
        ...,
        description=f"One from: {', '.join(PRIMARY_CATEGORIES)}"
    )
    sub_category: str = Field(..., description="More specific sub-category")
    seo_tags: List[str] = Field(
        ...,
        description="SEO friendly tags",
        min_items=MIN_SEO_TAGS,
        max_items=MAX_SEO_TAGS
    )
    sustainability_filters: List[str] = Field(
        ...,
        description=f"From: {', '.join(SUSTAINABILITY_FILTERS)}"
    )

def validate_product_input(product_name: str, description: Optional[str] = None) -> None:
    if not isinstance(product_name, str) or not product_name.strip():
        raise ValueError("Product name must be a non-empty string")
    
    if description is not None and not isinstance(description, str):
        raise ValueError("Description must be a string or None")

def generate_tagging(product_name: str, description: str = "") -> Dict[str, Any]:
    validate_product_input(product_name, description)
    
    logger.info(f"Generating tags for product: {product_name}")
    
    prompt = f"""You are an expert in sustainable B2B product cataloging.

Product name: {product_name}
Description: {description if description else "No extra description provided"}

Tasks:
1. Choose **exactly one** primary category from this list only:
   {', '.join(PRIMARY_CATEGORIES)}

2. Suggest a good sub-category (short and descriptive)

3. Generate exactly {MIN_SEO_TAGS} to {MAX_SEO_TAGS} SEO-friendly tags (relevant keywords/phrases)

4. Select all applicable sustainability filters from this exact list:
   {', '.join(SUSTAINABILITY_FILTERS)}

Return **ONLY** the raw JSON object - nothing else. 
- Do NOT add markdown, code blocks, ```json
- Do NOT add backticks, quotes around the whole thing, or any prefix/suffix.
- The response MUST start with {{ and end with }} exactly.
- Make sure all strings are properly escaped and closed.
- Output valid JSON only.

Example structure (do not copy this text):
{{
  "primary_category": "Food Containers",
  "sub_category": "Compostable Trays",
  "seo_tags": ["sugarcane tray", "eco food tray", "biodegradable compartment"],
  "sustainability_filters": ["compostable", "biodegradable", "eco-friendly"]
}}
"""

    try:
        from utils.gemini_client import generate_content
        
        # Call with higher max tokens to prevent truncation
        raw = generate_content(
            prompt,
            model=GEMINI_MODEL,
            temperature=GEMINI_TEMPERATURE,
            max_output_tokens=MAX_TOKENS  # <-- added
        )
        
        # Debug: log raw before any cleaning
        logger.debug(f"Raw Gemini response:\n{raw}")
        
        # Clean common Gemini artifacts
        raw = raw.strip()
        if raw.startswith("```json"):
            raw = raw[7:].strip()
        if raw.endswith("```"):
            raw = raw[:-3].strip()
        raw = raw.removeprefix("```").removesuffix("```").strip()
        
        # Try to fix common unterminated issues (basic)
        if not raw.endswith("}"):
            logger.warning("Response seems truncated - attempting basic fix")
            raw += '"}'  # crude but sometimes helps debug
        
        data = json.loads(raw)
        
        # Validate
        validated = ProductTaggingOutput(**data)
        result = validated.model_dump()
        
        logger.info(f"Tags generated successfully. Category: {result.get('primary_category')}")
        return result
        
    except json.JSONDecodeError as e:
        logger.error(f"JSON parse error: {e}")
        logger.error(f"Raw (cleaned) response was: {raw}")
        return {"error": f"Failed to parse JSON: {str(e)}", "raw": raw}
    except ValidationError as e:
        logger.error(f"Validation error: {e}")
        return {"error": f"Invalid structure: {str(e)}", "raw": raw}
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        return {"error": f"Unexpected: {str(e)}"}


# Test entry point
if __name__ == "__main__":
    logger.info("Running auto-tagger test...")
    
    try:
        result = generate_tagging(
            product_name="Bamboo Fiber Plates Set of 10",
            description="10 inch round plates made from bamboo fiber and cornstarch, microwave safe, durable."
        )
        print("\n" + "="*60)
        print("PRODUCT TAGGING RESULT")
        print("="*60)
        print(json.dumps(result, indent=2))
    except Exception as e:
        logger.error(f"Test failed: {e}")
        print(f"Error: {e}")