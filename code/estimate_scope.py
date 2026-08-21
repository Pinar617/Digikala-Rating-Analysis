"""
estimate_scope.py
==================
Pre-flight time estimator for the full 7-category Digikala scrape.

PURPOSE:
Running digikala_bot.py on all 7 target categories (mobile-phone, laptop,
smart-watch, headphone, power-bank, bluetooth-speaker, tablet) means reading
every comment page of every product -- that's the expensive part and can
take hours. This script answers "how many hours, roughly?" BEFORE committing
to the full run, by:
  1. Actually hitting the API for each category's listing pages only
     (cheap: just counts products + how many official reviews each has).
  2. NEVER reading the actual comment pages (the expensive part) -- instead
     estimating that time using calibration constants measured from one
     manual test product (iPhone 17).

This is how the decision to drop laptop / headphone / bluetooth-speaker
from the real scrape (see digikala_bot.py) was made -- this script showed
those categories would take too long.
"""

import time
from digikala_bot import DigikalaScraper, format_duration

# =====================================================================
# SECTION 1 - Calibration constants
# =====================================================================
# [INFRASTRUCTURE / CALIBRATION] These are empirical numbers, hand-measured
# once on a single reference product (iPhone 17) -- NOT theoretical values.
# They're the assumptions the whole time estimate below is built on.
REVIEWS_PER_COMMENT_PAGE = 29    # avg. number of comments returned per comments-API page
SECONDS_PER_COMMENT_PAGE = 1.4   # avg. time (incl. the 1s sleep) to fetch one comments page
SECONDS_PER_PRODUCT_INFO_CALL = 0.5   # avg. time to fetch one product's displayed rating/price
SECONDS_PER_LISTING_PAGE = 1.3     # avg. time per category-listing page (currently unused below,
                                    # since listing time is measured directly instead -- kept as
                                      # a documented reference value)

# =====================================================================
# SECTION 2 - Full category list (all 7 targets, unlike digikala_bot.py's
# production run which only covers 4 of these -- see note in that file)
# =====================================================================
categories = [
    'mobile-phone',
    'laptop',
    'smart-watch',
    'headphone',
    'power-bank',
    'bluetooth-speaker',
    'tablet'
]

scraper = DigikalaScraper()

grand_total_products = 0
grand_total_reviews = 0
grand_total_seconds = 0.0

print("=== Scanning category sizes (listing pages only -- no comments read) ===\n")
# =====================================================================
# SECTION 3 - Main loop: measure real listing-page cost, estimate the
# rest (comment pages) using the calibration constants above
# =====================================================================
for cat in categories:
    # [CORE LOGIC] This is a REAL network call -- actually scans every
    # listing page of the category to count products and their official
    # review counts. This part is not estimated, it's measured directly.
    t0 = time.time()
    products = scraper.get_category_product_ids(cat, max_pages=0)
    listing_time = time.time() - t0

    n_products = len(products)
    total_reviews = sum(p['review_count'] for p in products)

    # [CORE LOGIC - the actual estimate]
    # We never fetch comment pages here. Instead: total official reviews
    # / reviews-per-page tells us how many comment-page requests the full
    # scrape WOULD need, and we multiply by the calibrated per-page time.
    est_comment_pages = total_reviews / REVIEWS_PER_COMMENT_PAGE
    est_seconds = (
        est_comment_pages * SECONDS_PER_COMMENT_PAGE
        + n_products * SECONDS_PER_PRODUCT_INFO_CALL
        + listing_time
    )

    grand_total_products += n_products
    grand_total_reviews += total_reviews
    grand_total_seconds += est_seconds

    print(f"{cat:20s} | products: {n_products:5d} | total official reviews: {total_reviews:9d} | est. time: {format_duration(est_seconds)}\n")

# =====================================================================
# SECTION 4 - Grand summary across all 7 categories
# =====================================================================
print("=" * 70)
print(f"TOTAL products across all categories : {grand_total_products}")
print(f"TOTAL official reviews to paginate    : {grand_total_reviews}")
print(f"ESTIMATED total run time (all 7 cats) : {format_duration(grand_total_seconds)}")
print("=" * 70)
print("\nNote: this uses ONE calibration point (iPhone 17). Real comment")
print("density per page varies, so treat this as a ballpark, not an exact ETA.")
