#!/usr/bin/env python3
"""Simple Amazon search result scraper.

Usage:
    python amazon_scraper.py --keyword "wireless mouse" --pages 2 --format json --output products.json
"""

from __future__ import annotations

import argparse
import csv
import json
import random
import time
from dataclasses import asdict, dataclass
from typing import List, Optional
from urllib.parse import quote_plus

import requests
from bs4 import BeautifulSoup


USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36",
]


@dataclass
class Product:
    title: str
    asin: str
    price: Optional[str]
    rating: Optional[str]
    review_count: Optional[str]
    product_url: str


class AmazonScraper:
    def __init__(self, keyword: str, pages: int, delay: float = 1.5):
        self.keyword = keyword
        self.pages = pages
        self.delay = delay
        self.session = requests.Session()

    def _build_search_url(self, page: int) -> str:
        keyword = quote_plus(self.keyword)
        return f"https://www.amazon.com/s?k={keyword}&page={page}"

    def _request(self, url: str) -> str:
        headers = {
            "User-Agent": random.choice(USER_AGENTS),
            "Accept-Language": "en-US,en;q=0.9",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Connection": "keep-alive",
        }
        response = self.session.get(url, headers=headers, timeout=20)
        response.raise_for_status()
        return response.text

    @staticmethod
    def _extract_text(node, selector: str) -> Optional[str]:
        target = node.select_one(selector)
        if not target:
            return None
        return target.get_text(strip=True)

    def _parse_products(self, html: str) -> List[Product]:
        soup = BeautifulSoup(html, "html.parser")
        items = soup.select('div[data-component-type="s-search-result"]')
        products: List[Product] = []

        for item in items:
            asin = item.get("data-asin", "").strip()
            if not asin:
                continue

            title = self._extract_text(item, "h2 span")
            if not title:
                continue

            whole = self._extract_text(item, ".a-price .a-price-whole")
            fraction = self._extract_text(item, ".a-price .a-price-fraction")
            price = None
            if whole:
                whole = whole.replace(",", "")
                price = f"${whole}{fraction or ''}"

            rating = self._extract_text(item, ".a-icon-alt")
            review_count = self._extract_text(item, ".a-size-base.s-underline-text")

            relative_url = item.select_one("h2 a")
            href = relative_url.get("href", "") if relative_url else ""
            product_url = f"https://www.amazon.com{href}" if href.startswith("/") else href

            products.append(
                Product(
                    title=title,
                    asin=asin,
                    price=price,
                    rating=rating,
                    review_count=review_count,
                    product_url=product_url,
                )
            )

        return products

    def scrape(self) -> List[Product]:
        all_products: List[Product] = []
        for page in range(1, self.pages + 1):
            url = self._build_search_url(page)
            print(f"[INFO] Fetching page {page}: {url}")
            try:
                html = self._request(url)
                products = self._parse_products(html)
                print(f"[INFO] Parsed {len(products)} products from page {page}")
                all_products.extend(products)
            except requests.RequestException as exc:
                print(f"[WARN] Request failed on page {page}: {exc}")
            except Exception as exc:
                print(f"[WARN] Parse failed on page {page}: {exc}")

            if page < self.pages:
                time.sleep(self.delay + random.uniform(0.2, 1.0))

        return all_products


def save_json(products: List[Product], output: str) -> None:
    payload = [asdict(product) for product in products]
    with open(output, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)


def save_csv(products: List[Product], output: str) -> None:
    with open(output, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["title", "asin", "price", "rating", "review_count", "product_url"],
        )
        writer.writeheader()
        for product in products:
            writer.writerow(asdict(product))


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Scrape Amazon search result data.")
    parser.add_argument("--keyword", required=True, help="Keyword to search on Amazon")
    parser.add_argument("--pages", type=int, default=1, help="How many pages to scrape")
    parser.add_argument(
        "--format",
        choices=["json", "csv"],
        default="json",
        help="Output format",
    )
    parser.add_argument("--output", default="products.json", help="Output filename")
    parser.add_argument("--delay", type=float, default=1.5, help="Delay between pages")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    scraper = AmazonScraper(keyword=args.keyword, pages=args.pages, delay=args.delay)
    products = scraper.scrape()

    if args.format == "json":
        save_json(products, args.output)
    else:
        save_csv(products, args.output)

    print(f"[DONE] Saved {len(products)} products to {args.output}")


if __name__ == "__main__":
    main()
