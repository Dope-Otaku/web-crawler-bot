import requests
from bs4 import BeautifulSoup
import re
import json
from urllib.parse import urljoin
from urllib.robotparser import RobotFileParser
import urllib


BASE_URL = 'https://books.toscrape.com'
HEADERS = {"User-Agent": "Mozilla/5.0 (web-crawler-bot)"}
RATINGS = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}
_parsers = {} #cache : one site at a time


def fetch_url(url, timeout=10):
    response = requests.get(url, headers=HEADERS, timeout=timeout)
    response.raise_for_status()
    response.encoding = 'utf-8'
    return response.text

def allowed(url, user_agent="*"):
    """Check robots.txt to avoid getting IP banned."""
    root = urljoin(url, '/')
    if root not in _parsers:
        rp = RobotFileParser()
        rp.set_url(urljoin(root, "robots.txt"))
        rp.read()
        _parsers[root] = rp
    final_rp = _parsers[root].can_fetch(user_agent, url)
    print(final_rp)
    return final_rp

    # robots_url = url.rstrip('/') + "/robots.txt"
    # rp = RobotFileParser()
    # rp.set_url(robots_url)
    # some = rp.read()
    # print(f"Robots.txt parsed from {robots_url} : {some}")
    # return rp
    #     response = requests.get(robots_url, headers=HEADERS, timeout=timeout)
    #     response.raise_for_status()
    #     response.encoding = 'utf-8'
    #     print(f"robots,txt file available {response.text}")
    
            

def parse_listing(html, base_url):
    soup = BeautifulSoup(html, "html.parser")
    books = []
    for rec in soup.select("article.product_pod"):
        link = rec.select_one("h3 a")
        price_text = rec.select_one("p.price_color").get_text(strip=True)
        rating_word = rec.select_one("p.star-rating")["class"][1] 
        availability = rec.select_one("p.availability").get_text(strip=True) 

        books.append({
            "title":link["title"],
            "price": float(re.sub(r"[^\d.]", "", price_text)),
            "rating": RATINGS[rating_word],
            "In Stock": "In Stock" in availability,
            "url":urljoin(base_url, link["href"])
        })
    return books

if __name__ == "__main__":
    print(allowed(BASE_URL))
    # html = fetch_url(BASE_URL)
    # books = parse_listing(html, BASE_URL)
    # print(len(books)) 
    # with open("books.json", "w", encoding="utf-8") as f:
    #     json.dump(books, f, indent=4, ensure_ascii=False)