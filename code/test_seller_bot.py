"""
test_seller_bot.py
===================
Small-scale test of the seller-labeling logic (see seller_bot.py) on the
first 10 products of the existing dataset, before committing to the full
2,201-product run.

PROJECT LOGIC:
  1. Take the first 10 rows of Digikala_Final_Dataset.xlsx.
  2. Look up each product's real seller info via get_seller_type
     (imported from seller_bot.py).
  3. Save the result, including both the clean label ('digikala' /
     'others' / 'unclear') and the raw seller title from the API, so it
     can be manually spot-checked against the real product pages before
     trusting the label on the full dataset.
"""

import pandas as pd

from digikala_bot import DigikalaScraper
from seller_bot import get_seller_type


# =====================================================================
# SECTION 1 - Configuration
# =====================================================================
SOURCE_FILE = "Digikala_Final_Dataset.xlsx"
TEST_OUTPUT_FILE = "Digikala_Seller_TEST_Sample.xlsx"
SAMPLE_SIZE = 10


# =====================================================================
# SECTION 2 - Test run
# =====================================================================
def main():
    # [CORE LOGIC] Take just the first 10 products -- enough to sanity-check
    # the labeling logic without waiting through a multi-hour full run.
    df_source = pd.read_excel(SOURCE_FILE)
    sample = df_source.head(SAMPLE_SIZE).copy()

    scraper = DigikalaScraper()

    seller_labels = []
    raw_titles = []

    print(f"=== Testing seller check on the first {len(sample)} products ===\n")

    for _, row in sample.iterrows():
        p_id = row['Product_ID']
        label, raw_title = get_seller_type(scraper, p_id)

        print(f"DKP {p_id:>10} | Seller label: {str(label):8s} | Raw seller title from API: '{raw_title}'")

        seller_labels.append(label)
        raw_titles.append(raw_title)

    sample['Seller'] = seller_labels
    # [CORE LOGIC] Keep the raw, un-labeled seller title alongside the
    # clean label -- this is what lets a human manually verify the
    # labeling logic is correct before running it on the full dataset.
    sample['Seller_Raw_Title'] = raw_titles

    sample.to_excel(TEST_OUTPUT_FILE, index=False, engine='openpyxl')

    print("\n" + "-" * 60)
    print("Label counts:")
    print(sample['Seller'].value_counts(dropna=False))
    print("-" * 60)
    print(f"\n[+] Saved test results to: {TEST_OUTPUT_FILE}")
    print("[!] Please double-check a couple of these against the real product")
    print("    pages on digikala.com before running the full seller_bot.py.")


if __name__ == "__main__":
    main()
