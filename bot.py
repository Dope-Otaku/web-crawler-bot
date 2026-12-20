import requests
from bs4 import BeautifulSoup


url = 'https://books.toscrape.com'


    # for content in request_dump:
    #     if content == "<article class='product_pod'>":
    #         print("we are inside the data")
    #     else:
    #         print("no dumps found")


def fetch_url(url, timeout=10):
    response = requests.get(url, timeout)
    if response:
        # request_dump = response._content
        headers = response.headers
        status_code = response.status_code
        html_doc = response.text
        b_soup =  BeautifulSoup(html_doc)
        print(b_soup)
    else:
        raise response.raise_for_status()
    return html_doc


# def parse_listing(html, base_url):
#     dump = beautifulsoup4.json(html)
#     return dump

print(fetch_url(url))
# print(beautifulsoup4.json(html=fetch_url(url)))