# app/services/govt_api.py
import requests
from datetime import datetime

BASE_URL = "https://api.data.gov.in/resource/35985678-0d79-46b4-9ed6-6f13308a1d24"

def fetch_govt_price(commodity, state, district, api_key, target_date=None):
    """
    Fetch govt price for a commodity in a state/district.
    If target_date is given, fetch the closest price before or on that date.
    """
    params = {
        "api-key": api_key,
        "format": "json",
        "filters[Commodity]": commodity,
        "filters[State]": state,
        "filters[District]": district,
        "limit": 100,  # fetch last 100 records to find nearest date
        "sort[Arrival_Date]": "desc"
    }

    try:
        response = requests.get(BASE_URL, params=params, timeout=10)
        if response.status_code != 200 or not response.text.strip():
            return None
        data = response.json()
    except Exception as e:
        print("Govt API exception:", e)
        return None

    records = data.get("records", [])
    if not records:
        return None

    if target_date:
        # Convert target_date string to datetime
        if isinstance(target_date, str):
            target_date_dt = datetime.strptime(target_date, "%Y-%m-%d")
        else:
            target_date_dt = target_date

        # Find record with date <= target_date, closest
        closest_record = None
        min_diff = None
        for r in records:
            try:
                r_date = datetime.strptime(r.get("Arrival_Date"), "%Y-%m-%d")
                if r_date <= target_date_dt:
                    diff = (target_date_dt - r_date).days
                    if min_diff is None or diff < min_diff:
                        closest_record = r
                        min_diff = diff
            except:
                continue
        record = closest_record
    else:
        record = records[0]

    if not record:
        return None

    try:
        return {
            "arrival_date": record.get("Arrival_Date"),
            "modal_price": float(record.get("Modal_Price")),
            "variety": record.get("Variety"),
            "grade": record.get("Grade")
        }
    except:
        return None
