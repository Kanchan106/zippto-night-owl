# M1 — Data Quality Audit and Cleaning Report

## 1. Objective

The objective of data cleaning was to prepare a reliable dataset for analysing Zippto's day and night operations.

The original dataset contained inconsistent city names, duplicate order records, different timestamp formats, test orders and separate refund transactions.

All cleaning was performed before calculating business metrics.

## 2. Dataset overview

| Metric | Count |
|---|---:|
| Original raw order rows | 340,249 |
| App records | 238,025 |
| Legacy POS records | 102,224 |
| Delivered orders after cleaning | 316,981 |

## 3. Data quality issues and corrections

### A. Duplicate order records

**Issue:** Multiple records existed for the same `order_id`.

- Rows belonging to duplicate IDs: 7,404.
- Extra duplicate rows: 3,702.
- Exact duplicate rows: 1,133.
- Each duplicated order ID appeared twice.
- Duplicate records had consistent status and GMV values.

**Correction:** Records were sorted by `order_id` and source priority. The app record was preferred when both app and legacy POS records existed. One record per order ID was retained.

**Validation:** 3,702 extra rows were removed, and no duplicate order IDs remained.

### B. Inconsistent city names

**Issue:** The dataset contained 13 different city labels for four actual cities.

Examples included `Bombay`, `Mumbai`, `mumbai`, `Bangalore`, `BLR`, `Gurgaon` and `Hyd`.

Two labels also contained trailing spaces:
- `bengaluru ` — 11,624 rows
- `hyderabad ` — 9,041 rows

**Correction:** Leading and trailing spaces were removed using `.str.strip()`. City labels were then mapped to four standard names.

**Final city names:**
- Bengaluru
- Mumbai
- Gurugram
- Hyderabad

**Validation:** All city values were successfully standardised, with no unmapped values remaining.

### C. Inconsistent timestamp formats

**Issue:** The two source systems stored timestamps differently.

- App: 238,025 timestamps without timezone information, interpreted as IST.
- Legacy POS: 102,224 timestamps marked in UTC.

**Correction:**
- App timestamps were localised to `Asia/Kolkata`.
- Legacy POS timestamps were parsed as UTC and converted to `Asia/Kolkata`.

A common timezone-aware column, `created_at_ist`, was created.

**Validation:** Zero missing IST timestamps remained after conversion.

### D. Test orders

**Issue:** Test transactions were present in the original dataset.

- Raw test rows: 917.
- Unique test records after deduplication: 900.

**Correction:** All records marked `is_test = True` were excluded from business analysis.

**Validation:** 900 test records were excluded. The remaining non-test transaction dataset contained 335,647 rows.

### E. Refund records

**Issue:** Refunds were stored as separate transactions with negative GMV values and order IDs ending in `-R`.

**Correction:**
- Refund records were identified using `status = REFUNDED`.
- The `-R` suffix was removed to create `original_order_id`.
- Refunds were retained separately rather than counted as delivered orders.
- Refund amounts were linked to their original orders for financial analysis.

**Validation:**
- 10,005 refund records were retained after deduplication and test exclusion.
- Zero refund records had non-negative GMV.
- Subsequent validation matched all 10,005 refunds to original orders.

### F. Missing values

The initial dataset contained missing values in `promo_code` and `delivered_minutes`.

- Missing promo codes represent orders without a recorded promo code and were not filled with artificial values.
- Missing delivery durations corresponded to non-delivered statuses. These were not replaced with zero.

This avoided introducing misleading information into the analysis.

## 4. Cleaning reconciliation

| Processing stage | Rows |
|---|---:|
| Original raw dataset | 340,249 |
| Duplicate rows removed | −3,702 |
| Rows after deduplication | 336,547 |
| Test records excluded | −900 |
| Non-test transactions | 335,647 |
| Refund transactions retained | 10,005 |
| Delivered orders | 316,981 |

The remaining non-test transactions consist of delivered orders, refunds and cancelled orders.

## 5. Processed datasets created

The cleaning script generated three files in `data/processed/`:

| File | Purpose |
|---|---|
| `cleaned_transactions.csv` | All non-test transactions |
| `delivered_orders.csv` | Delivered orders for operational analysis |
| `refunds.csv` | Separate negative-GMV refund transactions |

Additional time-based columns were created, including `order_date`, `order_hour`, `hour_band` and `week`.

## 6. Final validation

The following checks passed:

- All timestamps were successfully converted to IST.
- All city names were standardised into four cities.
- Duplicate order IDs were eliminated.
- Test records were excluded.
- Refunds remained separate negative-GMV transactions.
- Refund records were linked to their original orders.
- The delivered dataset contained 316,981 records.

## 7. Conclusion

The raw dataset of 340,249 rows was cleaned and transformed into analysis-ready datasets.

Duplicate records and test transactions were excluded, timestamps were standardised to IST, city labels were corrected, and refunds were preserved separately.

The resulting delivered-orders dataset contains 316,981 unique delivered orders and provides the foundation for the contribution-margin, experiment and business-performance analyses.