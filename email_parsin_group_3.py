# ------------------------------------------------------------
# Project: Parsing Deliveroo Emails for Extracting Data
# Members: Hadiqa Javaid, Nicholas Dollet, Nayé Kanoute, Yu‑Teng Cheng
#
# Goal:
#   From Deliveroo email receipts, extract structured information:
#   - Order information
#   - Restaurant information
#   - Customer information
#   - Ordered items
#   - Delivery fee and total
#
# Output:
#   A JSON file containing all extracted data.
# ------------------------------------------------------------

import os
import re
import json
from bs4 import BeautifulSoup
from datetime import datetime

# CLEANING TEXT
# This function normalizes messy text extracted from HTML.
# It ensures:
#   - None becomes an empty string
#   - Non‑breaking spaces (\xa0) become normal spaces
#   - Multiple spaces/tabs/newlines collapse into a single space
#   - Leading/trailing spaces are removed
def clean(s: str) -> str:
    return " ".join((s or "").replace("\xa0", " ").split()).strip()

# PARSING PRICES
# This function extracts a numeric price from text.
# Steps:
#   - Clean the text
#   - Return None if empty
#   - Convert "free" → 0.0
#   - Remove € and convert comma decimals to dot decimals
#   - Remove all characters except digits, dot, and minus
#   - Convert to float
def parse_price(txt: str):
    t = clean(txt)
    if not t:
        return None
    if t.lower() == "free":
        return 0.0
    t = t.replace("€", "").replace(",", ".")
    t = re.sub(r"[^0-9.\-]", "", t)
    try:
        return float(t)
    except:
        return None

# PARSING DATE AND TIME FROM FILENAME
# Deliveroo filenames contain timestamps like:
#   Tue_28_Jan_2020_12_45_01_.html
#
# This function:
#   - Uses regex to extract weekday, day, month, year, hour, minute, second
#   - Converts month abbreviation to number
#   - Builds a datetime object
#   - Returns an ISO‑8601 timestamp
def parse_filename_datetime(filename: str):
    m = re.match(
        r'^(Mon|Tue|Wed|Thu|Fri|Sat|Sun)_(\d{1,2})_([A-Za-z]{3})_(\d{4})_(\d{2})_(\d{2})_(\d{2})_',
        filename
    )
    if not m:
        return None

    _, day, mon, year, hh, mm, ss = m.groups()

    mon_map = {
        "Jan": 1, "Feb": 2, "Mar": 3, "Apr": 4,
        "May": 5, "Jun": 6, "Jul": 7, "Aug": 8,
        "Sep": 9, "Oct": 10, "Nov": 11, "Dec": 12
    }

    dt = datetime(int(year), mon_map[mon], int(day), int(hh), int(mm), int(ss))
    return dt.isoformat()

# EXTRACT ORDER NUMBER
# Looks for "Commande n°" inside <h2> or <p> tags.
# Uses regex to extract the numeric order ID.
def extract_order_number(soup):
    for tag in soup.find_all(["h2", "p"]):
        txt = clean(tag.get_text())
        if "Commande n°" in txt:
            m = re.search(r"Commande\s*n[°o]\s*([0-9]+)", txt)
            if m:
                return m.group(1)
    return None

# EXTRACT RESTAURANT INFORMATION
# Restaurant info appears in <p> tags with bold styling.
# The next <p> tags contain:
#   - address
#   - city
#   - postcode
#   - phone number
def extract_restaurant_info(soup):
    for p in soup.find_all("p"):
        style = (p.get("style") or "").replace(" ", "")
        if "font-weight:bolder" in style:
            nxt = p.find_next("p")
            if nxt and any(k in clean(nxt.get_text()).lower()
                           for k in ["rue", "avenue", "boulevard", "street"]):
                return {
                    "name": clean(p.get_text()),
                    "address": clean(nxt.get_text()),
                    "city": clean(nxt.find_next("p").get_text()),
                    "postcode": clean(nxt.find_next("p").find_next("p").get_text()),
                    "phone_number": clean(
                        nxt.find_next("p").find_next("p").find_next("p").get_text()
                    ),
                }
    return {}


# EXTRACT CUSTOMER INFORMATION
# Customer info appears in <p class="alignleft"> tags.
# The first bold one is the name, followed by:
#   - address
#   - city
#   - postcode
#   - phone number
def extract_customer_info(soup):
    cust_p = None

    # Find bold customer name
    for p in soup.find_all("p", class_="alignleft"):
        style = (p.get("style") or "").replace(" ", "")
        if "font-weight:bolder" in style:
            cust_p = p
            break

    # Fallback: first alignleft <p>
    if cust_p is None:
        cust_p = soup.find("p", class_="alignleft")

    if cust_p:
        p1 = cust_p
        p2 = p1.find_next("p", class_="alignleft")
        p3 = p2.find_next("p", class_="alignleft") if p2 else None
        p4 = p3.find_next("p", class_="alignleft") if p3 else None
        p5 = p4.find_next("p", class_="alignleft") if p4 else None

        return {
            "name": clean(p1.get_text()),
            "address": clean(p2.get_text()) if p2 else None,
            "city": clean(p3.get_text()) if p3 else None,
            "postcode": clean(p4.get_text()) if p4 else None,
            "phone_number": clean(p5.get_text()) if p5 else None,
        }

    return {}


# EXTRACT ORDERED ITEMS
# Each item appears in a <tr> containing exactly 3 <p> tags:
#   1. quantity (e.g., "2x")
#   2. item name
#   3. price
def extract_order_items(soup):
    items = []

    for tr in soup.find_all("tr"):
        ps = tr.find_all("p")

        if len(ps) == 3:
            qtxt = clean(ps[0].get_text()).replace(" ", "")

            # Quantity must match pattern like "2x"
            if re.match(r"^\d+x$", qtxt):
                qty = int(re.findall(r"\d+", qtxt)[0])
                name = clean(ps[1].get_text())
                price = parse_price(ps[2].get_text())

                if name and price is not None:
                    items.append({
                        "name": name,
                        "quantity": qty,
                        "price": price
                    })

    return items

# EXTRACT DELIVERY FEE AND TOTAL
# Looks for rows where:
#   left column = "frais de livraison" → delivery fee
#   left column = "Total" → total amount
def extract_delivery_and_total(soup):
    delivery_fee, total = None, None

    for tr in soup.find_all("tr"):
        ps = tr.find_all("p")

        if len(ps) >= 2:
            left = clean(ps[0].get_text()).lower()
            right = clean(ps[-1].get_text())

            if left == "frais de livraison":
                delivery_fee = parse_price(right)

            if clean(ps[0].get_text()) == "Total":
                total = parse_price(right)

    return delivery_fee, total


# MAIN EXTRACTION FUNCTION
# Reads an HTML file, parses it with BeautifulSoup,
# and extracts all structured information.
def extract_order(html_path: str):
    with open(html_path, "r", encoding="utf-8", errors="ignore") as f:
        soup = BeautifulSoup(f.read(), "html.parser")

    order_number = extract_order_number(soup)
    restaurant = extract_restaurant_info(soup)
    customer = extract_customer_info(soup)
    order_items = extract_order_items(soup)
    delivery_fee, total = extract_delivery_and_total(soup)
    order_dt = parse_filename_datetime(os.path.basename(html_path))

    return {
        "order": {
            "order_datetime": order_dt,
            "order_number": order_number,
            "delivery_fee": delivery_fee,
            "order_total_paid": total
        },
        "restaurant": restaurant,
        "customer": customer,
        "order_items": order_items
    }


# SCRAPE A FOLDER OF HTML FILES
# Reads all .html files in a folder,
# extracts their data,
# and saves everything into a JSON file.
def scrape_folder(folder_path: str, output_json="results.json"):
    results = []

    for filename in os.listdir(folder_path):
        if filename.lower().endswith(".html"):
            full_path = os.path.join(folder_path, filename)
            results.append(extract_order(full_path))

    with open(output_json, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

    print(f"OK: {len(results)} files extracted → {output_json}")

# RUN SCRIPT
if __name__ == "__main__":
    scrape_folder(
        r"D:\Design + Courses\Introduction to Data Science Course\Head of Data\deliveroo emails"
    )


# ------------------------------------------------------------
# Project: Parsing Deliveroo Emails for Extracting Data
# Members: Hadiqa Javaid, Nicholas Dollet, Nayé Kanoute, Yu‑Teng Cheng
#
# Goal:
#   From Deliveroo email receipts, extract structured information:
#   - Order information
#   - Restaurant information
#   - Customer information
#   - Ordered items
#   - Delivery fee and total
#
# Output:
#   A JSON file containing all extracted data.
# ------------------------------------------------------------

import os
import re
import json
from bs4 import BeautifulSoup
from datetime import datetime

# CLEANING TEXT
# This function normalizes messy text extracted from HTML.
# It ensures:
#   - None becomes an empty string
#   - Non‑breaking spaces (\xa0) become normal spaces
#   - Multiple spaces/tabs/newlines collapse into a single space
#   - Leading/trailing spaces are removed
def clean(s: str) -> str:
    return " ".join((s or "").replace("\xa0", " ").split()).strip()

# PARSING PRICES
# This function extracts a numeric price from text.
# Steps:
#   - Clean the text
#   - Return None if empty
#   - Convert "free" → 0.0
#   - Remove € and convert comma decimals to dot decimals
#   - Remove all characters except digits, dot, and minus
#   - Convert to float
def parse_price(txt: str):
    t = clean(txt)
    if not t:
        return None
    if t.lower() == "free":
        return 0.0
    t = t.replace("€", "").replace(",", ".")
    t = re.sub(r"[^0-9.\-]", "", t)
    try:
        return float(t)
    except:
        return None

# PARSING DATE AND TIME FROM FILENAME
# Deliveroo filenames contain timestamps like:
#   Tue_28_Jan_2020_12_45_01_.html
#
# This function:
#   - Uses regex to extract weekday, day, month, year, hour, minute, second
#   - Converts month abbreviation to number
#   - Builds a datetime object
#   - Returns an ISO‑8601 timestamp
def parse_filename_datetime(filename: str):
    m = re.match(
        r'^(Mon|Tue|Wed|Thu|Fri|Sat|Sun)_(\d{1,2})_([A-Za-z]{3})_(\d{4})_(\d{2})_(\d{2})_(\d{2})_',
        filename
    )
    if not m:
        return None

    _, day, mon, year, hh, mm, ss = m.groups()

    mon_map = {
        "Jan": 1, "Feb": 2, "Mar": 3, "Apr": 4,
        "May": 5, "Jun": 6, "Jul": 7, "Aug": 8,
        "Sep": 9, "Oct": 10, "Nov": 11, "Dec": 12
    }

    dt = datetime(int(year), mon_map[mon], int(day), int(hh), int(mm), int(ss))
    return dt.isoformat()

# EXTRACT ORDER NUMBER
# Looks for "Commande n°" inside <h2> or <p> tags.
# Uses regex to extract the numeric order ID.
def extract_order_number(soup):
    for tag in soup.find_all(["h2", "p"]):
        txt = clean(tag.get_text())
        if "Commande n°" in txt:
            m = re.search(r"Commande\s*n[°o]\s*([0-9]+)", txt)
            if m:
                return m.group(1)
    return None

# EXTRACT RESTAURANT INFORMATION
# Restaurant info appears in <p> tags with bold styling.
# The next <p> tags contain:
#   - address
#   - city
#   - postcode
#   - phone number
def extract_restaurant_info(soup):
    for p in soup.find_all("p"):
        style = (p.get("style") or "").replace(" ", "")
        if "font-weight:bolder" in style:
            nxt = p.find_next("p")
            if nxt and any(k in clean(nxt.get_text()).lower()
                           for k in ["rue", "avenue", "boulevard", "street"]):
                return {
                    "name": clean(p.get_text()),
                    "address": clean(nxt.get_text()),
                    "city": clean(nxt.find_next("p").get_text()),
                    "postcode": clean(nxt.find_next("p").find_next("p").get_text()),
                    "phone_number": clean(
                        nxt.find_next("p").find_next("p").find_next("p").get_text()
                    ),
                }
    return {}


# EXTRACT CUSTOMER INFORMATION
# Customer info appears in <p class="alignleft"> tags.
# The first bold one is the name, followed by:
#   - address
#   - city
#   - postcode
#   - phone number
def extract_customer_info(soup):
    cust_p = None

    # Find bold customer name
    for p in soup.find_all("p", class_="alignleft"):
        style = (p.get("style") or "").replace(" ", "")
        if "font-weight:bolder" in style:
            cust_p = p
            break

    # Fallback: first alignleft <p>
    if cust_p is None:
        cust_p = soup.find("p", class_="alignleft")

    if cust_p:
        p1 = cust_p
        p2 = p1.find_next("p", class_="alignleft")
        p3 = p2.find_next("p", class_="alignleft") if p2 else None
        p4 = p3.find_next("p", class_="alignleft") if p3 else None
        p5 = p4.find_next("p", class_="alignleft") if p4 else None

        return {
            "name": clean(p1.get_text()),
            "address": clean(p2.get_text()) if p2 else None,
            "city": clean(p3.get_text()) if p3 else None,
            "postcode": clean(p4.get_text()) if p4 else None,
            "phone_number": clean(p5.get_text()) if p5 else None,
        }

    return {}


# EXTRACT ORDERED ITEMS
# Each item appears in a <tr> containing exactly 3 <p> tags:
#   1. quantity (e.g., "2x")
#   2. item name
#   3. price
def extract_order_items(soup):
    items = []

    for tr in soup.find_all("tr"):
        ps = tr.find_all("p")

        if len(ps) == 3:
            qtxt = clean(ps[0].get_text()).replace(" ", "")

            # Quantity must match pattern like "2x"
            if re.match(r"^\d+x$", qtxt):
                qty = int(re.findall(r"\d+", qtxt)[0])
                name = clean(ps[1].get_text())
                price = parse_price(ps[2].get_text())

                if name and price is not None:
                    items.append({
                        "name": name,
                        "quantity": qty,
                        "price": price
                    })

    return items

# EXTRACT DELIVERY FEE AND TOTAL
# Looks for rows where:
#   left column = "frais de livraison" → delivery fee
#   left column = "Total" → total amount
def extract_delivery_and_total(soup):
    delivery_fee, total = None, None

    for tr in soup.find_all("tr"):
        ps = tr.find_all("p")

        if len(ps) >= 2:
            left = clean(ps[0].get_text()).lower()
            right = clean(ps[-1].get_text())

            if left == "frais de livraison":
                delivery_fee = parse_price(right)

            if clean(ps[0].get_text()) == "Total":
                total = parse_price(right)

    return delivery_fee, total


# MAIN EXTRACTION FUNCTION
# Reads an HTML file, parses it with BeautifulSoup,
# and extracts all structured information.
def extract_order(html_path: str):
    with open(html_path, "r", encoding="utf-8", errors="ignore") as f:
        soup = BeautifulSoup(f.read(), "html.parser")

    order_number = extract_order_number(soup)
    restaurant = extract_restaurant_info(soup)
    customer = extract_customer_info(soup)
    order_items = extract_order_items(soup)
    delivery_fee, total = extract_delivery_and_total(soup)
    order_dt = parse_filename_datetime(os.path.basename(html_path))

    return {
        "order": {
            "order_datetime": order_dt,
            "order_number": order_number,
            "delivery_fee": delivery_fee,
            "order_total_paid": total
        },
        "restaurant": restaurant,
        "customer": customer,
        "order_items": order_items
    }


# SCRAPE A FOLDER OF HTML FILES
# Reads all .html files in a folder,
# extracts their data,
# and saves everything into a JSON file.
def scrape_folder(folder_path: str, output_json="results.json"):
    results = []

    for filename in os.listdir(folder_path):
        if filename.lower().endswith(".html"):
            full_path = os.path.join(folder_path, filename)
            results.append(extract_order(full_path))

    with open(output_json, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

    print(f"OK: {len(results)} files extracted → {output_json}")

# RUN SCRIPT
if __name__ == "__main__":
    scrape_folder(
        r"D:\Design + Courses\Introduction to Data Science Course\Head of Data\deliveroo emails"
    )

