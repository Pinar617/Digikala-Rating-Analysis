<p align="center">
  <img src="https://capsule-render.vercel.app/api?type=waving&color=0:145A32,33:1E8449,66:27AE60,100:2ECC71&height=160&section=header&v=3" width="100%" />
</p>

<div align="center">

# 📊 Digikala Rating Analysis

<p align="center">
  <a href="https://git.io/typing-svg">
    <img src="https://readme-typing-svg.demolab.com?font=Poppins&weight=700&size=24&duration=3000&pause=1000&color=2ECC71&center=true&vCenter=true&width=700&lines=Investigating+Rating+Inflation+on+Digikala;Displayed+Rating+vs.+True+User+Average;2%2C201+Products+%7C+7+Categories+%7C+Direct+API+Access;Inspired+by+Walt+Hickey's+Fandango+Analysis" alt="Typing SVG" />
  </a>
</p>

</div>

<p align="center">
  <img src="https://img.shields.io/badge/Python-145A32?style=for-the-badge&logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/Pandas-1E8449?style=for-the-badge&logo=pandas&logoColor=white" />
  <img src="https://img.shields.io/badge/Jupyter-27AE60?style=for-the-badge&logo=jupyter&logoColor=white" />
  <img src="https://img.shields.io/badge/SciPy-2ECC71?style=for-the-badge&logo=scipy&logoColor=white" />
  <img src="https://img.shields.io/badge/Status-Analysis_Complete-58D68D?style=for-the-badge" />
</p>

<p align="center"><b>Authors:</b> Arshia Rezaeianzadeh · Pinar Khavandi</p>

---

<div align="center">

### 🌱 About This Project

Every product on Digikala shows a shiny, prominent **star rating** at the top of its page.
But does that number actually reflect what real users wrote in their reviews —
or is it quietly rounded, weighted, or inflated in the platform's favor?

**This project answers that question with data, not guesswork.**

We connected directly to Digikala's internal API — bypassing HTML entirely — pulled the
**officially displayed rating** for **2,201 real products**, then independently
recomputed the **true average** from every individual user review, and compared the two —
extending the analysis to test whether Digikala's own products get treated differently
from third-party listings.

</div>

<p align="center">
  <img src="https://capsule-render.vercel.app/api?type=rect&color=0:145A32,100:2ECC71&height=3" width="100%" />
</p>

### 🎯 The Core Question

<div align="center">

| | |
|:---:|:---:|
| 📊 **Displayed Rating** | The number Digikala shows on the product page |
| 🧮 **Real Rating** | The true mean of every valid star rating in the comments |
| ⚖️ **Rating_Diff** | `Displayed − Real` — positive means inflated, negative means understated |

**Categories analyzed:** Mobile Phones · Laptops · Smartwatches · Headphones · Power Banks · Bluetooth Speakers · Tablets

</div>

<p align="center">
  <img src="https://capsule-render.vercel.app/api?type=rect&color=0:145A32,100:2ECC71&height=3" width="100%" />
</p>

### 🗂️ Project Structure

```
Digikala-Rating-Analysis/
│
├── 📓 Digikala-Rating-Analysis.ipynb     # Full analysis notebook — scraper, EDA, stats, charts
│
├── 📁 code/
│   ├── digikala_bot.py                   # Production scraper (OOP, resumable, incremental save)
│   ├── estimate_scope.py                 # Pre-flight scanner — projects runtime before a full scrape
│   ├── seller_bot.py                     # Seller-level data enrichment module
│   └── test_seller_bot.py                # Test suite for the seller extraction module
│
├── 📁 excel_files/
│   ├── Digikala_Final_Dataset.xlsx               # Full dataset (2,201 products)
│   ├── Digikala_Final_Dataset_With_Seller.xlsx    # Dataset enriched with seller data (2,144 products)
│   ├── Digikala_Seller_TEST_Sample.xlsx           # Seller module test sample
│   └── Digikala_Test_Dataset.xlsx                 # Small-scale validation dataset
│
├── 📁 images/                            # Chart exports + process logs
│
└── .gitignore
```

<p align="center">
  <img src="https://capsule-render.vercel.app/api?type=rect&color=0:145A32,100:2ECC71&height=3" width="100%" />
</p>

### 🔬 Methodology

<div align="center">
<table>
<tr>
<td align="center" width="25%"><b>1️⃣ Collect</b><br/><sub>Direct API access across 7 electronics categories — no HTML scraping</sub></td>
<td align="center" width="25%"><b>2️⃣ Filter</b><br/><sub>Keep only comments with a genuine star rating (rate > 0)</sub></td>
<td align="center" width="25%"><b>3️⃣ Compute</b><br/><sub>Average every valid user rating into a true, unbiased score</sub></td>
<td align="center" width="25%"><b>4️⃣ Compare</b><br/><sub>Statistically test displayed vs. real, by category and by seller</sub></td>
</tr>
</table>
</div>

<p align="center">
  <img src="https://capsule-render.vercel.app/api?type=rect&color=0:145A32,100:2ECC71&height=3" width="100%" />
</p>

### 📈 Data Collection — Real Numbers from Production Run

<div align="center">

| Category | Products Found | Official Reviews | Est. Scrape Time |
|:---:|:---:|:---:|:---:|
| 📱 Mobile Phone | 279 | 162,462 | 2h 15m |
| 💻 Laptop | 1,909 | 670,134 | 9h 18m |
| ⌚ Smart Watch | 826 | 114,638 | 1h 42m |
| 🎧 Headphone | 1,830 | 820,393 | 11h 18m |
| 🔋 Power Bank | 1,163 | 74,253 | 1h 12m |
| 📱 Tablet | 94 | 14,782 | 15m |

**✅ Final dataset: 2,201 products scraped** &nbsp;|&nbsp; **⏱ 5h 32m 33s**
**✅ Seller data enriched: 2,144 / 2,201 products** &nbsp;|&nbsp; **⏱ 57m 41s**

</div>

<p align="center">
  <img src="https://capsule-render.vercel.app/api?type=rect&color=0:145A32,100:2ECC71&height=3" width="100%" />
</p>

## 📊 Data Analysis & Results

<div align="center">

#### Displayed vs. Real Rating — The Overall Pattern
<img src="images/scatter_displayed_vs_real.png" width="85%"/>

<i>Every product plotted by its real rating (from comments) against its displayed rating.
The dashed red line is a perfect match — points scattered around it show ratings track
each other closely, with the widest spread among low-review products.</i>

<br/><br/>

#### Distribution of the Rating Difference
<img src="images/hist_rating_diff.png" width="85%"/>

<i>Most products cluster tightly around zero difference. The distribution's longer tail
toward negative values — reaching as far as −4 — shows a handful of products are rated
<b>lower</b> than their real average, which runs counter to a simple "always inflate" story.</i>

<br/><br/>

#### Rating Inflation by Category
<img src="images/boxplot_diff_by_category.png" width="85%"/>

<i><b>power-bank</b> stands out with the widest spread and highest median difference of
the four categories. <b>smart-watch</b> shows the most extreme single outlier (−4 points).
No category shows a systematically negative median — where bias exists, it leans toward
inflation rather than understatement.</i>

<br/><br/>

#### Does Review Count Affect Rating Accuracy?
<img src="images/scatter_reviewcount_vs_absdiff.png" width="85%"/>

<i>One of the strongest patterns in the whole analysis: a classic funnel shape. Products
with only 1–10 reviews swing wildly (up to ±4 stars), while products with 100+ reviews
converge tightly toward zero difference — classic law-of-large-numbers behavior.</i>

<br/><br/>

#### How Much of the Official Review Count Is Actually Retrievable?
<img src="images/hist_review_count_ratio.png" width="85%"/>

<i>On average, only ~70% of a product's officially stated review count could be
independently verified. The most extreme case: a tablet showing 1 official review but
22 retrievable ratings — a mismatch worth flagging on its own.</i>

<br/><br/>

#### Does Price Relate to Rating Inflation?
<img src="images/scatter_price_vs_diff.png" width="85%"/>

<i>Correlation between price and rating difference is essentially zero (r = 0.004).
Expensive and cheap products show similar spread — price does not drive inflation.</i>

<br/><br/>

#### Correlation Heatmap
<img src="images/heatmap_correlation.png" width="85%"/>

<i>Displayed and Real ratings are strongly correlated (0.88), as expected. The most
notable signal is Real_Rating vs. Rating_Diff (−0.44) — largely a structural ceiling
effect: products near a perfect 5.0 have almost no room left to be displayed higher.
Price and review counts show near-zero correlation with the rating gap.</i>

<br/><br/>

#### Rating Difference Distribution, by Category (KDE)
<img src="images/kde_by_category.png" width="85%"/>

<i>All four categories share a sharp peak at zero — extreme differences are the
exception everywhere. mobile-phone is the tightest distribution; smart-watch has the
widest negative tail, consistent with its outlier seen above.</i>

<br/><br/>

#### Digikala vs. Third-Party Sellers — Distribution Shape
<img src="images/kde_seller_comparison.png" width="85%"/>

<i>Both curves peak sharply near zero, but third-party ("Others") products show
visibly longer tails in both directions. Digikala's own listings are tighter and more
consistent — a difference in <b>consistency</b>, not obviously in direction of bias.</i>

<br/><br/>

#### Digikala vs. Third-Party Sellers — Boxplot
<img src="images/boxplot_by_seller.png" width="85%"/>

<i>Third-party products show a longer whisker and more outliers in both directions,
confirming the KDE comparison — more extreme cases, but not a clear one-sided skew.</i>

</div>

<p align="center">
  <img src="https://capsule-render.vercel.app/api?type=rect&color=0:145A32,100:2ECC71&height=3" width="100%" />
</p>

## 🏁 Final Conclusion — Does Digikala Inflate Ratings?

<div align="center">

### **Short answer: not through large-scale manipulation — but yes, through a small, statistically real, specific pattern.**

</div>

**1. At the platform level, the gap is small but statistically real.**
Average `Rating_Diff` is just **+0.026 stars** — a one-sample t-test confirms this is
statistically significant (**p = 0.0033**), but an effect this small isn't, on its own,
evidence of large-scale manipulation. It's also partly a structural ceiling effect: products
near a perfect 5.0 simply have less room to be displayed even higher.

**2. Review count — not price — drives extreme discrepancies.**
Price showed essentially zero correlation with rating gaps (**r = 0.004**). The dominant
pattern was the funnel effect: 1–10 review products swing wildly; 100+ review products
converge tightly to zero. Only **1.5%** of all products exceed a 1.5-star difference.

**3. A genuine red flag: `power-bank` inflation is concentrated and one-directional.**
**8 of the top 10** most-inflated products were power banks — nearly all sharing a
`Real_Rating` of exactly 1.0 (a single negative review) displayed instead as 3.0–4.0 stars.

**4. Demanding a large, stable, high-stakes discrepancy left almost nothing.**
Filtering for a difference > 0.3, review count > 100, and price > 50M Toman left only
**2 products** — neither a smoking gun, and both sold by **third-party vendors**.

**5. Digikala's own products lean toward inflation more *often* — not by more.**
The seller comparison is the most precise finding: Digikala-sold products (n=123) and
third-party products (n=2,021) show nearly identical *average* inflation (**p = 0.83**,
no significant difference). But **56.9%** of Digikala-sold products are inflated vs.
**43.7%** of third-party products — a statistically significant gap (**p = 0.011**) in
*direction*, not magnitude.

<div align="center">

#### How this compares to Fandango

Walt Hickey's Fandango study found a **clear, systematic, platform-wide** rounding bias.
Digikala's pattern is smaller and more layered — largely explainable by low-review-count
noise, with price playing no role, and the only real, significant signal being a subtle
directional tilt in Digikala's own listings, not a blanket bias.

**Bottom line:** Digikala does not inflate ratings broadly or dramatically like Fandango
did — but the data reveals two specific, worth-investigating patterns: concentrated
inflation in low-review `power-bank` listings, and a modest, statistically significant
tendency for Digikala's own products to lean toward inflation more often.

</div>

<p align="center">
  <img src="https://capsule-render.vercel.app/api?type=rect&color=0:145A32,100:2ECC71&height=3" width="100%" />
</p>

### ⚙️ Tech Stack

<p align="center">
  <img src="https://img.shields.io/badge/requests-HTTP_Client-145A32?style=flat-square" />
  <img src="https://img.shields.io/badge/pandas-Data_Wrangling-1E8449?style=flat-square" />
  <img src="https://img.shields.io/badge/matplotlib%2Fseaborn-Visualization-27AE60?style=flat-square" />
  <img src="https://img.shields.io/badge/scipy.stats-Hypothesis_Testing-2ECC71?style=flat-square" />
  <img src="https://img.shields.io/badge/openpyxl-Excel_I%2FO-58D68D?style=flat-square" />
</p>

<p align="center">
  <img src="https://capsule-render.vercel.app/api?type=rect&color=0:145A32,100:2ECC71&height=3" width="100%" />
</p>

### 🚀 How to Run

```bash
# 1. Clone the repository
git clone https://github.com/arshiarezaeiyanzadeh/Digikala-Rating-Analysis.git
cd Digikala-Rating-Analysis

# 2. Install dependencies
pip install requests pandas openpyxl matplotlib seaborn scipy

# 3. Run a quick scope estimate before committing to a full scrape
python code/estimate_scope.py

# 4. Run the full scraper
python code/digikala_bot.py

# 5. Open the analysis notebook
jupyter notebook Digikala-Rating-Analysis.ipynb
```

<p align="center">
  <img src="https://capsule-render.vercel.app/api?type=rect&color=0:145A32,100:2ECC71&height=3" width="100%" />
</p>

### 🛣️ Roadmap

<div align="center">

- [x] Proof-of-concept on a single benchmark product
- [x] OOP scraper with resume support & incremental saving
- [x] Pre-flight scope estimator
- [x] Full production scrape (2,201 products)
- [x] Seller-level data enrichment module
- [x] Full statistical analysis & visualizations
- [x] Final findings & conclusion
- [ ] Extend scrape to remaining categories (laptop, headphone, bluetooth-speaker)

</div>

<p align="center">
  <img src="https://capsule-render.vercel.app/api?type=rect&color=0:145A32,100:2ECC71&height=3" width="100%" />
</p>

<div align="center">

### 👤 Authors

**Arshia Rezaeianzadeh** · **Pinar Khavandi**

<i>Independent data research project exploring rating transparency in e-commerce.</i>

<p align="center">
  <a href="mailto:arshia.rezaianzadeh@gmail.com">
    <img src="https://img.shields.io/badge/Gmail-145A32?style=for-the-badge&logo=gmail&logoColor=white" />
  </a>
  <a href="https://www.linkedin.com/in/arshia-rezaian-7a77aa181">
    <img src="https://img.shields.io/badge/LinkedIn-1E8449?style=for-the-badge&logo=linkedin&logoColor=white" />
  </a>
  <a href="mailto:pinar2007khvnd@gmail.com">
    <img src="https://img.shields.io/badge/Gmail-27AE60?style=for-the-badge&logo=gmail&logoColor=white" />
  </a>
  <a href="https://www.instagram.com/pinar_khvnd">
    <img src="https://img.shields.io/badge/Instagram-2ECC71?style=for-the-badge&logo=instagram&logoColor=white" />
  </a>
</p>

</div>

<p align="center">
  <img src="https://capsule-render.vercel.app/api?type=waving&color=0:2ECC71,33:27AE60,66:1E8449,100:145A32&height=160&section=footer&v=3" width="100%" />
</p>
