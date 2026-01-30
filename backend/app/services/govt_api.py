import requests

BASE_URL = "https://api.data.gov.in/resource/35985678-0d79-46b4-9ed6-6f13308a1d24"

def fetch_govt_price(commodity, state, district, api_key):
    params = {
        "api-key": api_key,
        "format": "json",
        "filters[Commodity]": commodity,
        "filters[State]": state,
        "filters[District]": district,
        "limit": 1,
        "sort[Arrival_Date]": "desc"
    }

    try:
        response = requests.get(BASE_URL, params=params, timeout=10)

        # 🔐 Safety checks
        if response.status_code != 200:
            print("Govt API failed:", response.text)
            return None

        if not response.text.strip():
            print("Govt API returned empty response")
            return None

        data = response.json()

    except Exception as e:
        print("Govt API exception:", e)
        return None

    records = data.get("records", [])
    if not records:
        return None

    record = records[0]

    return {
        "arrival_date": record.get("Arrival_Date"),
        "modal_price": record.get("Modal_Price"),
        "variety": record.get("Variety"),
        "grade": record.get("Grade")
    }
