import requests

#Omitting strings
def convert_txt(text):
    persian_num = "۰۱۲۳۴۵۶۷۸۹"
    english_num = "0123456789"
    for p, e in zip(persian_num, english_num):
        text = text.replace(p, e)
    text = text.replace("تومان", "").replace(",", "").strip()

    if not text.isdigit():
        return None

    return int(text)

#Scrap
def divar_search(city, category, query):
    url = "https://api.divar.ir/v8/postlist/w/search"

    headers = {
        "content-type": "application/json",
        "Origin": "https://divar.ir",
        "Referer": "https://divar.ir/",
        "User-Agent": "Mozilla/5.0"
    }

    payload = {
        "city_ids": [str(city)],
        "disable_recommendations": False,
        "map_state": {"camera_info": {"bbox": {}}},
        "search_data": {
            "form_data": {
                "data": {
                    "category": {
                        "str": {"value": category}
                    },
                    "query": {
                        "str": {"value": query}
                    }
                }
            }
        },
        "source_view": "CATEGORY"
    }

    response = requests.post(url, headers=headers, json=payload)
    if response.status_code != 200:
        print("Request failed", "/", response.status_code, "/", response.text)

    data = response.json()
    prices = []

    for x in data.get('list_widgets', []):
        if x.get("widget_type") == "POST_ROW":
            price = x.get('data', {}).get('middle_description_text', "")
            if not price:
                continue

            converted = convert_txt(price)
            if converted:
                prices.append(converted)
                if len(prices) > 10:
                    break

    if not prices:
        return None
    average = sum(prices) // len(prices)
    return average