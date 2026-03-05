"""
Sustainable AI Models - Main Application Entry Point

This application demonstrates two key sustainability analysis modules:
1. Auto Product Tagger: Automatically categorizes eco-friendly products
2. Impact Report Generator: Calculates environmental impact metrics

Usage:
    python main.py
"""

import json
import logging
import sys
from typing import Dict, Any, Optional

from module1_auto_tagger import generate_tagging
from module3_impact_report import generate_impact_report

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Sample test data
SAMPLE_PRODUCT = {
    "name": "Sugarcane Bagasse Food Tray 5 Compartment",
    "description": "Biodegradable, compostable, microwave safe, made from agricultural waste."
}

SAMPLE_ORDER = [
    {"name": "Sugarcane Tray", "quantity": 1200},
    {"name": "Bamboo Straws", "quantity": 5000},
]


def run_auto_tagger() -> Optional[Dict[str, Any]]:
    """
    Run the product auto-tagging module.
    
    Demonstrates automatic category, tag, and sustainability filter generation
    for an eco-friendly product.
    
    Returns:
        Dict with tagging results containing primary_category, sub_category,
        seo_tags, and sustainability_filters. Returns None if operation fails.
    """
    logger.info("=" * 60)
    logger.info("MODULE 1 - PRODUCT AUTO TAGGER")
    logger.info("=" * 60)
    
    try:
        logger.info(f"Processing product: {SAMPLE_PRODUCT['name']}")
        result = generate_tagging(
            product_name=SAMPLE_PRODUCT["name"],
            description=SAMPLE_PRODUCT["description"]
        )
        
        if "error" in result:
            logger.error(f"Tagging failed: {result.get('error')}")
            return None
        
        logger.info("Tagging completed successfully")
        return result
        
    except Exception as e:
        logger.error(f"Unexpected error in auto tagger: {e}", exc_info=True)
        return None


def run_impact_reporter() -> Optional[Dict[str, Any]]:
    """
    Run the impact report generation module.
    
    Demonstrates environmental impact calculation for an eco-friendly order,
    including plastic saved, carbon avoided, and impact messaging.
    
    Returns:
        Dict with impact metrics containing plastic_saved_kg, carbon_avoided_kg,
        local_sourcing_impact, and impact_statement. Returns None if operation fails.
    """
    logger.info("=" * 60)
    logger.info("MODULE 3 - IMPACT REPORT GENERATOR")
    logger.info("=" * 60)
    
    try:
        logger.info(f"Processing order with {len(SAMPLE_ORDER)} items")
        total_qty = sum(item["quantity"] for item in SAMPLE_ORDER)
        
        result = generate_impact_report(
            order_items=SAMPLE_ORDER,
            order_total_qty=total_qty
        )
        
        if "error" in result:
            logger.error(f"Impact report failed: {result.get('error')}")
            return None
        
        logger.info("Impact report generated successfully")
        return result
        
    except Exception as e:
        logger.error(f"Unexpected error in impact reporter: {e}", exc_info=True)
        return None


def display_results(tag_result: Optional[Dict[str, Any]], impact_result: Optional[Dict[str, Any]]) -> None:
    """
    Display results from both modules in a formatted way.
    
    Args:
        tag_result: Results from auto tagger module
        impact_result: Results from impact report module
    """
    print("\n" + "=" * 60)
    print("ANALYSIS RESULTS")
    print("=" * 60)
    
    if tag_result:
        print("\n📦 PRODUCT TAGGING")
        print("-" * 60)
        print(json.dumps(tag_result, indent=2))
    else:
        print("\n❌ Product tagging failed")
    
    if impact_result:
        print("\n🌍 IMPACT ASSESSMENT")
        print("-" * 60)
        print(json.dumps(impact_result, indent=2))
    else:
        print("\n❌ Impact report generation failed")
    
    print("\n" + "=" * 60)


def main() -> int:
    """
    Main application entry point.
    
    Runs both sustainability analysis modules and displays results.
    
    Returns:
        Exit code: 0 for success, 1 for failure
    """
    logger.info("Starting Sustainable AI Models Application...")
    
    try:
        # Run both modules
        tag_result = run_auto_tagger()
        impact_result = run_impact_reporter()
        
        # Display results
        display_results(tag_result, impact_result)
        
        # Determine exit status
        if tag_result is None or impact_result is None:
            logger.warning("Some modules failed to complete")
            return 1
        
        logger.info("Application completed successfully")
        return 0
        
    except Exception as e:
        logger.error(f"Critical error in main application: {e}", exc_info=True)
        print(f"\n❌ Fatal error: {e}")
        return 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)