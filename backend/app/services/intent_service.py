import re

def extract_intent(english_text: str):
    text = english_text.lower()

    intent = "UNKNOWN"
    commodity = None
    time_range = None

    if "price" in text or "rate" in text:
        intent = "GET_PRICE"

    crops = ["cabbage", "tomato", "onion", "potato"]
    for crop in crops:
        if crop in text:
            commodity = crop.capitalize()

    if "last month" in text:
        time_range = "LAST_MONTH"
    elif "today" in text:
        time_range = "TODAY"

    return {
        "intent": intent,
        "commodity": commodity,
        "time_range": time_range
    }
