# 2. Data Cleaning

## Data Quality Issues Found

### Issue 1 — Priority Name Variants
- **Problem:** 3 raw priority variants including Vietnamese 'Khan Cap' for Critical, 'Very High' for High
- **Fix:** Mapped all variants to standard: Critical, High, Medium, Low
- **Impact:** Priority-based SLA analysis would be split incorrectly

### Issue 2 — Contact Channel Variants
- **Problem:** 2 variants including Vietnamese 'Dien Thoai' for Phone, 'Email/Phone' classified separately
- **Fix:** Normalized to 8 standard channel names
- **Impact:** Channel performance comparison broken without normalization

### Issue 3 — Negative Resolution Times
- **Problem:** 9 records with negative Resolution_Time_hrs
- **Likely cause:** Closed_Date recorded before Created_Date (system error)
- **Fix:** Applied `clip(lower=0)`, flagged for audit
- **Impact:** Average resolution time calculations would be distorted

### Issue 4 — CSAT Score Out of Range
- **Problem:** 17 tickets have CSAT > 5 (max should be 5.0)
- **Likely cause:** Some agents may have used a 10-point scale
- **Fix:** Clipped to maximum of 5.0
- **Impact:** Average CSAT would be inflated

### Issue 5 — Missing Closed Date
- **Problem:** 131 tickets (26.2%) have no Closed_Date
- **Likely cause:** Open tickets or incomplete data entry
- **Fix:** Flagged; excluded from resolution time calculations

### Issue 6 — Missing Satisfaction Data
- **Problem:** 62 missing CSAT scores (12.4%), 63 missing NPS scores (12.6%)
- **Fix:** Excluded from satisfaction averages; flagged as data quality issue

## Cleaning Summary

| Issue | Records | Action |
|-------|---------|--------|
| Priority variants | ~30 | Normalized to 4 priorities |
| Channel variants | ~20 | Normalized to 8 channels |
| Negative resolution time | 9 | Clipped, flagged |
| CSAT > 5.0 | 17 | Clipped to 5.0 |
| Missing Closed_Date | 131 | Flagged, excluded from timing |
| Missing CSAT/NPS | 62/63 | Excluded from averages |
