from typing import List, Dict, Optional


def calculate_difference(
    local_price: float,
    govt_price_50kg: Optional[float]
):
    """
    Govt price is stored as 50kg.
    We convert it to 1kg here and compare.
    """

    if govt_price_50kg is None:
        return None, None, None, None

    govt_price_per_kg = round(govt_price_50kg / 50, 2)

    difference = round(local_price - govt_price_per_kg, 2)
    percentage = round((difference / govt_price_per_kg) * 100, 2)

    status = "profit" if difference > 0 else "loss" if difference < 0 else "neutral"

    return govt_price_per_kg, difference, percentage, status


def enrich_price_records(last_5_days: List[Dict]) -> List[Dict]:
    """
    Takes raw data (govt_price in 50kg)
    Returns enriched data (govt_price in 1kg)
    """

    enriched = []

    for record in last_5_days:
        local_price = record["local_price"]
        govt_price_50kg = record.get("govt_price")

        govt_price_per_kg, difference, percentage, status = calculate_difference(
            local_price,
            govt_price_50kg
        )

        enriched.append({
            "date": record["date"],
            "local_price": local_price,
            "govt_price": govt_price_per_kg,  # ✅ NOW PER KG
            "difference": difference,
            "percentage": percentage,
            "status": status
        })

    return enriched
