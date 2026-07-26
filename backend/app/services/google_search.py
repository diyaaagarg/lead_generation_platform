from googlesearch import search
def find_official_website(name):
    query = f"{name} official website"

    try:
        for url in search(query, num_results=5):

            url = url.lower()

            if any(x in url for x in [
                "tripadvisor",
                "zomato",
                "swiggy",
                "magicpin",
                "facebook",
                "instagram",
                "justdial",
                "cardyz",
                "petpooja"
            ]):
                continue

            return url

    except Exception as e:
        print(e)

    return ""