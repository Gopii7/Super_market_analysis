# GOPI ANALYTICS – 2026 Tamil Nadu Dataset Quality Report

**Dataset File:** `data/supermarket_sales_2026.csv`  
**Generation Seed:** `2026`  
**Classification:** `2026 SIMULATED TAMIL NADU BUSINESS DATA`

---

## 1. Dataset Overview

- **Total Transactions:** `55,000`
- **Total Columns:** `22`
- **Unique Customers (`customer_id`):** `6,134` (Repeat Customers: `5,536`)
- **Missing Values:** `0`
- **Duplicate Records:** `0` (Duplicate `transaction_id`: `0`, Duplicate `invoice_id`: `0`)
- **Unique Products (SKUs):** `48` across `12` categories
- **Branches:** `6` across `5` Tamil Nadu cities (`Dindigul, Madurai, Sivakasi, Tirunelveli, Virudhunagar`)
- **Date Coverage:** `2026-01-01` to `2026-12-13` (`347` active days)

---

## 2. Financial Summary (INR)

| Metric | Value |
| --- | ---: |
| **Total Revenue** | ₹1,72,36,447.12 |
| **Total Gross Income** | ₹26,76,497.16 |
| **Total Discounts Granted** | ₹3,60,268.82 |
| **Total GST Collected (5%)** | ₹8,20,782.74 |
| **Total Quantity Sold** | `155,182` |
| **Average Bill Value** | ₹313.39 |
| **Average Customer Rating** | `7.81 / 10` |

---

## 3. Data Validation Results

| # | Check | Failures | Status |
| --- | --- | ---: | --- |
| 1 | Unique Transaction & Invoice IDs | `0` | PASS |
| 2 | Missing Values | `0` | PASS |
| 3 | Valid Dates (`2026-01-01` to `2026-12-13`) | `0` | PASS |
| 4 | Valid INR Unit Prices (`> 0`) | `0` | PASS |
| 5 | Valid Quantities (`> 0`) | `0` | PASS |
| 6 | Valid Payment Methods (`UPI`, `Cash`, `Debit Card`, `Credit Card`) | `0` | PASS |
| 7 | Consistent Tamil Nadu Branch–City Mapping | `0` | PASS |
| 8 | Financial Formula Consistency (`subtotal`, `discount`, `tax`, `total`) | `0` | PASS |
| 9 | Repeat Customer History Present (`> 1` purchase) | `5,536` repeat customers | PASS |
| 10 | UPI Payment Records Present | `25,354` UPI bills | PASS |
| 11 | Outlier Inspection (`total > ₹806.26`) | `3,828` | INFO (Legitimate bulk grocery bills retained) |

---

## 4. Branch & Payment Distribution

| Branch | City | Bills | Revenue | Gross Income |
| --- | --- | ---: | ---: | ---: |
| Dindigul Main Branch | Dindigul | 7,487 | ₹23,34,012.57 | ₹3,61,955.01 |
| Madurai Anna Nagar Branch | Madurai | 9,666 | ₹29,99,308.07 | ₹4,68,927.45 |
| Madurai Main Branch | Madurai | 13,221 | ₹41,18,853.07 | ₹6,39,946.58 |
| Sivakasi Main Branch | Sivakasi | 8,819 | ₹27,54,009.56 | ₹4,26,934.56 |
| Tirunelveli Main Branch | Tirunelveli | 8,267 | ₹26,14,422.29 | ₹4,04,964.63 |
| Virudhunagar Main Branch | Virudhunagar | 7,540 | ₹24,15,841.56 | ₹3,73,768.93 |

| Payment Method | Bills | Share |
| --- | ---: | ---: |
| UPI | 25,354 | 46.10% |
| Cash | 17,045 | 30.99% |
| Debit Card | 7,639 | 13.89% |
| Credit Card | 4,962 | 9.02% |
