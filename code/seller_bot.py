"""
seller_bot.py
=============
Production script that adds a `Seller` column to the existing dataset,
labeling each product as sold by Digikala itself ('digikala') or by a
third-party vendor ('others').

PROJECT LOGIC (the part that matters for the analysis):
  1. For every product already in Digikala_Final_Dataset.xlsx, look up who
     actually sells it (the seller shown in the product's default variant).
  2. Label it 'digikala' if the seller name is Digikala itself, 'others'
     if it's a third-party seller, or 'unclear' if no seller title could
     be read from the API.
  3. Save the original dataset with this new Seller column added, as
     Digikala_Final_Dataset_With_Seller.xlsx -- this is what lets us test
     whether Digikala-sold products show more rating inflation than
     third-party ones.

Everything else (resume support, incremental save) is the same reliability
engineering pattern as digikala_bot.py, reused here rather than rebuilt.
"""

import os
import time
import requests as req
import pandas as pd

from digikala_bot import DigikalaScraper, format_duration


# =====================================================================
# SECTION 1 - File paths
# =====================================================================
SOURCE_FILE = "Digikala_Final_Dataset.xlsx"
OUTPUT_FILE = "Digikala_Final_Dataset_With_Seller.xlsx"


# =====================================================================
# SECTION 2 - Core lookup: who sells this product?
# =====================================================================
def get_seller_type(scraper, product_id):
    """
    [CORE LOGIC]
    Calls the same v2 product endpoint used for ratings/price
    (see DigikalaScraper.get_product_info in digikala_bot.py), but reads
    the seller's title from `default_variant.seller` instead.

    Returns a tuple: (label, raw_title)
      - label: 'digikala' if the seller name matches Digikala itself,
        'others' for any third-party seller, or 'unclear' if the API
        returned no seller title at all.
      - raw_title: the seller name exactly as returned by the API, kept
        for manual spot-checking (see test_seller_bot.py).
    """
    url = f"https://api.digikala.com/v2/product/{product_id}/"
    label, raw_title = None, None
    try:
        response = req.get(url, headers=scraper.headers, proxies=scraper.proxies, timeout=10)
        if response.status_code == 200:
            data = response.json()
            product = data.get('data', {}).get('product', {})
            seller_info = product.get('default_variant', {}).get('seller') or {}
            seller_title = (seller_info.get('title') or '').strip()

            if not seller_title:
                # [INFRASTRUCTURE] No seller title at all -- flag it rather
                # than silently guessing.
                label, raw_title = 'unclear', seller_title
            elif 'دیجی‌کالا' in seller_title or 'دیجی کالا' in seller_title:
                # [CORE LOGIC] Both the half-space and plain-space spellings
                # of "Digikala" in Persian are checked, since the API isn't
                # consistent about which one it returns.
                label, raw_title = 'digikala', seller_title
            else:
                label, raw_title = 'others', seller_title
        else:
            print(f"    [!] Status {response.status_code} for DKP {product_id}")
    except Exception as e:
        # [INFRASTRUCTURE] Network hiccup -> treat as "no data" for this product.
        print(f"    [!] Error checking seller for {product_id}: {e}")

    # [INFRASTRUCTURE] Be polite to the server between requests.
    time.sleep(1)
    return label, raw_title


# =====================================================================
# SECTION 3 - SellerCheckerBot: orchestrates the full run
# =====================================================================
# Same resume/incremental-save pattern as DigikalaBot in digikala_bot.py,
# applied here to the seller-labeling pass instead of the initial scrape.
# =====================================================================
class SellerCheckerBot:

    def __init__(self, scraper_instance, source_file=SOURCE_FILE, output_file=OUTPUT_FILE):
        self.scraper = scraper_instance
        self.source_file = source_file
        self.output_file = output_file
        self.dataset = []
        self.done_ids = set()
        self.unclear_count = 0
        self._load_source()
        self._load_previous_progress()

    def _load_source(self):
        """[CORE LOGIC] Load the existing rating dataset we're adding Seller to."""
        self.source_df = pd.read_excel(self.source_file)
        print(f"[*] Loaded {len(self.source_df)} products from {self.source_file}")

    def _load_previous_progress(self):
        """[INFRASTRUCTURE - resume support] Same idea as DigikalaBot.load_previous_data:
        pick up where a previous run left off instead of re-checking sellers
        for products we've already labeled."""
        if os.path.exists(self.output_file):
            try:
                df_existing = pd.read_excel(self.output_file)
                self.dataset = df_existing.to_dict('records')
                self.done_ids = set(df_existing['Product_ID'].tolist())
                print(f"[!] Resuming session. {len(self.done_ids)} products already "
                      f"have a Seller value in {self.output_file}.")
            except Exception as e:
                print(f"[!] Error reading existing output file: {e}")

    def save_data(self):
        """[INFRASTRUCTURE] Write the in-memory dataset out to Excel."""
        df = pd.DataFrame(self.dataset)
        df.to_excel(self.output_file, index=False, engine='openpyxl')

    def run(self, save_every=15):
        """
        [CORE LOGIC]
        For every product in the source dataset, look up its seller type
        and append the original row plus the new Seller label. Skips
        products already labeled (resume-safety) and saves progress
        incrementally, same as DigikalaBot.run in digikala_bot.py.
        """
        start_time = time.time()
        processed_since_save = 0

        rows = self.source_df.to_dict('records')
        total = len(rows)

        for i, row in enumerate(rows, 1):
            p_id = row['Product_ID']
            if p_id in self.done_ids:
                continue

            elapsed = time.time() - start_time
            print(f"[*] ({i}/{total}) Checking seller for DKP: {p_id} | Elapsed: {format_duration(elapsed)}")

            label, raw_title = get_seller_type(self.scraper, p_id)

            if label is None:
                # [INFRASTRUCTURE] Request failed entirely (e.g. bad status
                # code / network error) -- skip this product rather than
                # writing a bad row; it can be retried on a future run.
                continue

            if label == 'unclear':
                self.unclear_count += 1

            new_row = dict(row)
            new_row['Seller'] = label

            self.dataset.append(new_row)
            self.done_ids.add(p_id)
            processed_since_save += 1

            if processed_since_save >= save_every:
                self.save_data()
                processed_since_save = 0

        # Final safety save once every product has been processed.
        self.save_data()
        total_elapsed = time.time() - start_time
        print(f"\n[+] Done! File saved: {self.output_file}")
        print(f"[+] Total products with Seller info: {len(self.dataset)} / {total}")
        if self.unclear_count:
            print(f"[!] {self.unclear_count} product(s) got an 'unclear' label -- the API "
                  f"returned no seller title for them. Worth a manual look.")
        print(f"[+] Total time elapsed: {format_duration(total_elapsed)}")


# =====================================================================
# SECTION 4 - Entry point (only runs when this file is executed directly)
# =====================================================================
if __name__ == "__main__":
    scraper_engine = DigikalaScraper()
    bot = SellerCheckerBot(scraper_engine, source_file=SOURCE_FILE, output_file=OUTPUT_FILE)

    print("=== Starting Full Seller-Check Run ===")
    bot.run(save_every=15)
