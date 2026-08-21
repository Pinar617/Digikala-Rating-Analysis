"""
digikala_bot.py
================
Core scraping engine for the Digikala Rating Inflation project.

PROJECT LOGIC (the part that actually matters for the analysis):
  1. For every product, fetch the RATING DISPLAYED on its page (e.g. 4.7 stars).
  2. Read through ALL of that product's user comments and compute the REAL
     average rating from the individual star ratings users actually gave.
  3. Save both numbers side by side in a table (Excel file) so they can be
     compared later, product by product, category by category.

Everything else in this file (headers, sleep timers, resume/save logic) is
reliability engineering around that core loop -- it exists so a multi-hour
scrape doesn't fall over, not because it's part of the analysis itself.
"""

# =====================================================================
# SECTION 1 - Imports & small helper
# =====================================================================
import os
import time
import requests as req
import pandas as pd


def format_duration(seconds):

    """
    Cosmetic helper only -- turns a raw second count (e.g. 3725) into a
    human-readable string (e.g. "1h 2m 5s") for progress logs.
    Not part of the scraping/analysis logic.
    """

    seconds = int(seconds)
    h, remainder = divmod(seconds, 3600)
    m, s = divmod(remainder, 60)
    if h > 0:
        return f"{h}h {m}m {s}s"
    elif m > 0:
        return f"{m}m {s}s"
    else:
        return f"{s}s"

# =====================================================================
# SECTION 2 - DigikalaScraper: talks to the Digikala API
# =====================================================================
# This class knows nothing about files, resuming, or datasets. Its only
# job is: given a product_id or a category slug, go fetch raw data from
# api.digikala.com and hand it back in a clean Python/pandas shape.
# =====================================================================
class DigikalaScraper:
    def __init__(self):
        # [INFRASTRUCTURE] Pretend to be a normal Chrome browser request
        # (some APIs reject requests that don't look like they came from
        # a browser) and make sure no system-wide proxy interferes.
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36"
        }
        self.proxies = {
            'http': None,
            'https': None
        }

    def get_product_info(self, product_id):
        """
        [CORE LOGIC - Step 1: the "Displayed Rating"]
        Calls the product detail endpoint and extracts:
          - the star rating shown on the product page (Displayed_Rating)
          - the current selling price
        Digikala's API returns the rating on a 0-100 scale, so we convert
        it to the familiar 0-5 star scale: (rate_100 * 5) / 100.
        """

        url = f"https://api.digikala.com/v2/product/{product_id}/"
        try:
            response = req.get(url, headers=self.headers, proxies=self.proxies, timeout=10)
            if response.status_code == 200:
                data = response.json()
                product = data.get('data', {}).get('product', {})

                rating_info = product.get('rating', {})
                rate_100 = rating_info.get('rate')
                # Convert 0-100 scale -> 0-5 star scale
                displayed_rating = round((rate_100 * 5) / 100, 1) if rate_100 is not None else None

                price = product.get('default_variant', {}).get('price', {}).get('selling_price', 0)

                return displayed_rating, price
        except Exception as e:
            # [INFRASTRUCTURE] Network hiccup / unexpected response shape ->
            # log it and let the caller treat this product as "no data".
            print(f"Error fetching product info: {e}")
        return None, 0

    def get_real_ratings(self, product_id):
       """
        [CORE LOGIC - Step 2: the "Real Rating"]
        Paginates through every page of this product's comments and keeps
        only the numeric star rating (`rate`) of each comment, discarding
        comments with no star rating (rate == 0 / missing) since those
        can't be averaged into a "real rating".

        Returns a DataFrame with one column, Real_User_Rating -- one row
        per valid comment. The caller averages this column to get the
        product's true user rating.
        """
        extracted_data = []
        page_number = 1

        while True:
            url = f"https://api.digikala.com/v1/product/{product_id}/comments/?page={page_number}"
            try:
                response = req.get(url, headers=self.headers, proxies=self.proxies)
                if response.status_code == 200:
                    data = response.json()
                    comments_list = data.get('data', {}).get('comments', [])
                    # [CORE LOGIC] Empty page = no more comments = pagination done.
                    if not comments_list:
                        break

                    for comment in comments_list:
                        rate = comment.get('rate')
                        # [CORE LOGIC] Only keep comments that actually carry a
                        # star rating -- a text-only comment with rate=0/None
                        # would distort the "real average" if included.
                        if rate is not None and rate > 0:
                            extracted_data.append({'Real_User_Rating': rate})

                    page_number += 1
                    # [INFRASTRUCTURE] Be polite to the server between requests.
                    time.sleep(1)
                else:
                    break
            except Exception as e:
                print(f"Error fetching comments: {e}")
                break

        df = pd.DataFrame(extracted_data)
        return df

    def get_category_product_ids(self, category_slug, max_pages=0):
         """
        [CORE LOGIC - discovery step, feeds Steps 1 & 2 above]
        Walks the paginated product-listing pages of one category
        (e.g. "mobile-phone") and collects the product IDs worth scraping.

        A product is only kept if:
          - status == 'marketable'  -> it's actually for sale (not removed/
            discontinued), so its rating is still meaningful today.
          - review_count > 0        -> it has at least one review, otherwise
            there's nothing to compare against the displayed rating.

        max_pages=0 means "no limit, walk every listing page"; a positive
        number caps how many pages are scanned (used for quick tests).
        """
        products_data = []
        page = 1

        print(f"[*] Scanning category: {category_slug}...")

        while True:
            if max_pages != 0 and page > max_pages:
                break

            url = f'https://api.digikala.com/v1/categories/{category_slug}/search/?page={page}'
            try:
                response = req.get(
                    url, headers=self.headers, proxies=self.proxies, timeout=10
                )
                if response.status_code == 200:
                    data = response.json()
                    products = data.get('data', {}).get('products', [])

                    # No more products on this page -> end of category listing.
                    if not products:
                        break

                    for product in products:
                        p_id = product.get('id')
                        status = product.get('status')
                        review_count = product.get('rating', {}).get('count', 0)

                        if p_id and status == 'marketable' and review_count > 0:
                            products_data.append({
                                'id': p_id,
                                'review_count': review_count
                            })

                    page += 1
                    # [INFRASTRUCTURE] Rate-limit ourselves between listing pages.
                    time.sleep(1)
                else:
                    break
            except Exception as e:
                print(f"[!] Error: {e}")
                break
        
        # [INFRASTRUCTURE] De-duplicate in case the same product ID showed up
        # on more than one listing page (pagination overlap, resorting, etc).
        unique_map = {item['id']: item['review_count'] for item in products_data}
        unique_products = [{'id': pid, 'review_count': rc} for pid, rc in unique_map.items()]

        print(f"[+] Found {len(unique_products)} valid products.")
        return unique_products

# =====================================================================
# SECTION 3 - DigikalaBot: orchestrates the full run
# =====================================================================
# This class does NOT talk to the API directly -- it uses a DigikalaScraper
# instance for that. Its own job is process management: which products
# have already been done, when to save progress, and building the final
# dataset row by row.
# =====================================================================
class DigikalaBot:
    def __init__(self, scraper_instance, categories, excel_filename="Digikala_Final_Dataset.xlsx"):
        self.scraper = scraper_instance
        self.categories = categories
        self.filename = excel_filename
        self.scraped_ids = set()
        self.dataset = []
        # [INFRASTRUCTURE] Immediately try to pick up where a previous run
        # left off (see load_previous_data below).
        self.load_previous_data()

    def load_previous_data(self):
        """
        [INFRASTRUCTURE - resume support]
        If an output Excel file already exists (e.g. from a run that got
        interrupted), load it back into memory so we don't re-scrape
        products we already have, and don't lose that data.
        """
        if os.path.exists(self.filename):
            try:
                df_existing = pd.read_excel(self.filename)
                self.dataset = df_existing.to_dict('records')
                self.scraped_ids = set(df_existing['Product_ID'].tolist())
                print(f"[!] Resuming session. Found {len(self.scraped_ids)} products already in {self.filename}.")
            except Exception as e:
                print(f"[!] Error loading existing Excel file: {e}")

    def save_data(self):
        """[INFRASTRUCTURE] Write the in-memory dataset out to Excel."""
        df = pd.DataFrame(self.dataset)
        df.to_excel(self.filename, index=False, engine='openpyxl')

    def run(self, max_pages_per_category=0, save_every=10):
        """
        [CORE LOGIC - Step 3: build the comparison table]
        For every category -> for every product in that category:
        - skip it if already scraped (resume-safety)
        - fetch Displayed_Rating + price (Step 1)
        - fetch every real user rating and average them -> Real_Rating (Step 2)
        - append one row combining both, plus review counts, to the dataset

        [INFRASTRUCTURE] Every `save_every` products, flush progress to disk
        (incremental save) so an interruption only costs the last few
        products, not the whole multi-hour run.
        """
        start_time = time.time()
        processed_since_save = 0

        for category in self.categories:
            products_info = self.scraper.get_category_product_ids(category, max_pages_per_category)

            for item in products_info:
                p_id = item['id']
                official_review_count = item['review_count']
                # [INFRASTRUCTURE] Resume-safety: don't redo work.
                if p_id in self.scraped_ids:
                    continue

                elapsed = time.time() - start_time
                print(f"[*] Extracting DKP: {p_id} ({category}) | Elapsed: {format_duration(elapsed)}")

                displayed_rating, price = self.scraper.get_product_info(p_id)
                df_reviews = self.scraper.get_real_ratings(p_id)

                if not df_reviews.empty and displayed_rating is not None:
                    # [CORE LOGIC] This is the actual number the whole project
                    # is built around: the true average of user star ratings.
                    real_rating = round(df_reviews['Real_User_Rating'].mean(), 2)
                    extracted_reviews_count = len(df_reviews)

                    new_row = {
                        'Product_ID': p_id,
                        'Category': category,
                        'Price': price,
                        'Displayed_Rating': displayed_rating,
                        'Real_Rating': real_rating,
                        'Official_Reviews_Count': official_review_count,
                        'Extracted_Reviews_Count': extracted_reviews_count
                    }

                    self.dataset.append(new_row)
                    self.scraped_ids.add(p_id)
                    processed_since_save += 1

                    if processed_since_save >= save_every:
                        self.save_data()
                        processed_since_save = 0
        # Final safety save once every category/product has been processed.
        self.save_data()
        total_elapsed = time.time() - start_time
        print(f"\n[+] Scraping completed! File updated: {self.filename}")
        print(f"[+] Total products in dataset: {len(self.dataset)}")
        print(f"[+] Total time elapsed: {format_duration(total_elapsed)}")

# =====================================================================
# SECTION 4 - Entry point (only runs when this file is executed directly,
# e.g. `python digikala_bot.py` -- NOT when it's imported, such as by
# estimate_scope.py which imports DigikalaScraper without triggering this)
# =====================================================================
if __name__ == "__main__":
    # Note: only 4 of the project's 7 target categories are listed here.
    # laptop / headphone / bluetooth-speaker were left out of the full run
    # because their catalogs are large enough to make the scrape take too long.
    categories = [
        'mobile-phone',
        'smart-watch',
        'power-bank',
        'tablet'
    ]

    scraper_engine = DigikalaScraper()

    bot = DigikalaBot(
        scraper_instance=scraper_engine,
        categories=categories,
        excel_filename="Digikala_Final_Dataset.xlsx"
    )

    print("=== Starting Full Scraping Run ===")
    bot.run(max_pages_per_category=0, save_every=15)
