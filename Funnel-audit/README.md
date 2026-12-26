# Multi-Channel Conversion & Funnel Leak Audit

![Multi-Channel Conversion & Funnel Leak Audit Dashboard](Output/outputs.png)

## Executive Summary
An end-to-end data quality audit and funnel analysis built with **Python (Pandas, SQLite), SQL, and Tableau** to separate real conversion leaks from tracking bugs before recommending spend or product changes.

- **Primary Leak:** Mobile checkout-to-purchase converts at **20.2%** (42/208) vs. **65.5%** (93/142) on desktop.
- **Data Quality Audit:** Detected and removed rapid duplicate mobile `begin_checkout` retries (≤5s) and backfilled missing `utm_source` tags on redirect-loss `purchase` events using session context.
- **Conservative Upside:** Closing **25%** of the mobile checkout-to-purchase gap yields **+23.6 additional orders** (**~€1,745.83** estimated revenue lift at **€74.11** mobile AOV).

---

## Key Metrics (Cleaned Funnel)

| Device | Views | Carts | Checkouts | Purchases | Revenue (€) | Checkout → Buy | AOV (€) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Desktop** | 560 | 256 | 142 | 93 | €6,811.86 | 65.5% | €73.25 |
| **Mobile** | 940 | 420 | 208 | 42 | €3,112.74 | 20.2% | €74.11 |

---

## Attribution Audit Snapshot
In raw purchase logs, `utm_source` contained **7 `Null` purchases** (payment-gateway redirect loss) alongside `direct` (28), `email` (36), `organic_search` (43), and `paid_social` (21). Backfilling from each session's first known touchpoint correctly re-attributes those missing `Null` purchases back to **`paid_social`** rather than leaving them unattributed.

---

## Project Structure
```text
funnel-audit/
├── 01_make_data.py         # Generates synthetic event log with planted tracking/UX bugs
├── 02_audit_and_clean.py   # Audits duplicates & null UTMs; outputs events_clean.csv & funnel.db
├── 03_funnel.sql           # Session-level funnel query by device
├── 04_roi_calc.py          # Calculates conversion rates, AOV, and 25% gap-closure lift
├── outputs/
│   └── funnel_audit.png    # 1-page Tableau dashboard export
└── README.md
