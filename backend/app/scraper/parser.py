import re

def parse_business_card(text):

    lines = [
        line.strip()
        for line in text.split("\n")
        if line.strip()
    ]

    name = lines[0] if lines else ""

    rating = ""
    reviews = ""

    match = re.search(r'(\d+\.\d)\(([\d,]+)\)', text)

    if match:
        rating = match.group(1)
        reviews = match.group(2)

    category = ""

    for line in lines:

        if re.search(r"\d+\.\d\(", line):
            continue

        if "·" in line:
            category = line.split("·")[0].strip()
            break

    return {
        "name": name,
        "rating": rating,
        "reviews": reviews,
        "category": category
    }