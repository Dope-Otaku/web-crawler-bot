import requests, json, re, time
from bs4 import BeautifulSoup
from urllib.parse import urljoin
from urllib.robotparser import RobotFileParser
from collections import deque


BASE_URL = 'https://books.toscrape.com'
BAD_URL = 'http://localhost:9999'
HEADERS = {"User-Agent": "Mozilla/5.0 (web-crawler-bot)"}
RATINGS = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}
_parsers = {} #cache : one site at a time


def fetch_url(url, timeout=10):
    response = requests.get(url, headers=HEADERS, timeout=timeout)
    response.raise_for_status()
    response.encoding = 'utf-8'
    return response.text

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

def allowed(url, user_agent="*"):
    """Check robots.txt to avoid getting IP banned."""
    root = urljoin(url, '/')
    if root not in _parsers:
        rp = RobotFileParser()
        rp.set_url(urljoin(root, "robots.txt"))
        rp.read()
        _parsers[root] = rp
    final_rp = _parsers[root].can_fetch(user_agent, url)
    # print(final_rp)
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
    
def fetch_with_retry(url, retries=3):
    for i in range(retries):
        try: 
            return fetch_url(url)
        except requests.RequestException as e:
            status = e.response.status_code if e.response is not None else None
            print(f"[attempt {i + 1}/{retries}] {url} failed: {e}")

            # no retries in this case
            if status in (401, 403, 404):
                return None

            # last attempt
            if i == retries: # you can do retries -1 as well in this case but then the last attempt would not have run successfully
                return None
            
            time.sleep(2**i) #basicaly exponentially increasing the waiting time for retries

def get_next_url(html, current_url):
        soup = BeautifulSoup(html, "html.parser")
        next_url = soup.select_one("li.next a")
        if next_url is None:
            return None
        absolute_next_url = urljoin(current_url, next_url["href"])
        return absolute_next_url

    # soup = BeautifulSoup(html, "html.parser")
    # for rec in soup.select_one("li.next a"):
    #     if rec is None:
    #        return None 
    #     absolute_next_url = urljoin(current_url, "href")
    # return absolute_next_url

    # try:
    #     soup = BeautifulSoup(html, "html.parser")
    #     next_url = soup.select_one("li.next a")
    #     if next_url:
    #         absolute_next_url = urljoin(current_url, "href")
    #     else:
    #         return None
    # except requests.RequestException as e:
    #     return e
    # return absolute_next_url


def crawl(start_url, max_pages=None):
    ''' this is the main event which will run the crawl and scraping happens '''
    queue = deque([start_url])
    visited = set()
    all_books = []

    while queue:
        if max_pages and len(visited) >= max_pages:
            break
        url = queue.popleft()
        if url in visited:
            continue
        visited.add(url)

        if not allowed(url):
            print(f"Scraping on this website is not allowed, URL{url}")
            continue

        html = fetch_with_retry(url)
        if html is None:
            continue

        all_books.extend(parse_listing(html=html, base_url=url))
        next_url = get_next_url(html=html, current_url=url)

        if next_url:
            queue.append(next_url)

        print(f"Crawled page {len(visited)}, total books so far: {len(all_books)}")
        time.sleep(1)

    
    return all_books

if __name__ == "__main__":
    start_time = time.perf_counter()
    book_rec = "books.json"
    books = crawl(BASE_URL) #you can set up limit oon pages to scrape from here
    print(f"Total Books: {len(books)}")

    urls = [b["url"] for b in books]
    print(f"Unique URLs: {len(set(urls))}")

    with open(book_rec, "w", encoding='utf-8') as f:
        json.dump(books, f,indent=2, ensure_ascii=False)
    end_time = time.perf_counter()
    elapsed = end_time - start_time
    print(f"All data has been stored into {book_rec} and total time taken is {elapsed:.2f} sec")
    
    # print(allowed(BASE_URL))
    # print(fetch_with_retry(BAD_URL))
    # html = fetch_url(BASE_URL)
    # books = parse_listing(html, BASE_URL)
    # print(len(books)) 
    # with open("books.json", "w", encoding="utf-8") as f:
    #     json.dump(books, f, indent=4, ensure_ascii=False)