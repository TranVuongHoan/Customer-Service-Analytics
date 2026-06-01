# 3. Data Analysis

## Analysis Overview

20 SQL queries and 7 Python EDA charts covering SLA performance, resolution time paradoxes, root cause analysis, channel efficiency, and agent performance.

---

## 1. Portfolio Overview

- **Total Tickets:** 500
- **SLA Breach Count:** 277 (55.4%)
- **Escalated:** 70 (14.0%)
- **Repeat Contact:** 72 (14.4%)
- **First Response Miss:** 169 (33.8%)
- **Avg Resolution Time:** 419.5 hours
- **Avg CSAT:** 3.51 / 5
- **Avg NPS:** 21.7
- **Total Cost:** 193.8M VND

---

## 2. SLA Performance by Priority

| Priority | Count | Breach% | Avg Resolution (hrs) | Escalated% | Avg CSAT |
|----------|-------|---------|---------------------|------------|----------|
| Critical | 143 | 55.2% | 24.8 | 25.9% | 3.51 |
| High | 107 | 50.5% | 137.7 | 30.8% | 3.59 |
| Medium | 109 | 56.0% | 472.5 | 0.0% | 3.52 |
| **Low** | **129** | **60.5%** | **1,068.7** | **0.0%** | **3.40** |

**Low Priority Paradox:** Lowest urgency tickets have HIGHEST breach rate and LONGEST resolution — 44 days average.

---

## 3. Department Performance

| Department | Tickets | Breach% | Avg Resolution (hrs) | Avg CSAT |
|------------|---------|---------|---------------------|----------|
| Customer Success | 77 | **63.6%** | 430.2 | 3.70 |
| L3 Engineering | 89 | 59.6% | 355.4 | 3.49 |
| L2 Technical | 82 | 54.9% | 507.8 | 3.44 |
| Billing Team | 81 | 53.1% | 408.4 | 3.58 |
| Field Service | 87 | 52.9% | 416.1 | 3.46 |
| L1 Support | 79 | 51.9% | 404.3 | 3.37 |

---

## 4. Channel Performance

| Channel | Count | Breach% | Avg CSAT |
|---------|-------|---------|----------|
| Phone | 73 | 54.8% | 3.76 |
| Email | 74 | 55.4% | 3.73 |
| Facebook Messenger | 56 | 53.6% | 3.51 |
| Hotline | 50 | 54.0% | 3.56 |
| In-Person | 57 | 52.6% | 3.20 |
| Mobile App | 77 | 53.2% | 3.39 |
| Live Chat | 53 | 60.4% | 3.45 |
| **Zalo** | **55** | **65.5%** | **3.31** |

---

## 5. Root Cause & Preventability

| Root Cause | Count | Preventable% | Avg Cost (K VND) |
|------------|-------|-------------|-----------------|
| Data Corruption | 40 | **37.5%** | 239.1 |
| Network Issue | 41 | **36.6%** | 330.8 |
| Third-Party Dependency | 43 | 23.3% | **475.6** |
| Configuration Error | 52 | 25.0% | 359.3 |
| User Error | 56 | 21.4% | 390.1 |
| Hardware Failure | 57 | 17.5% | 439.6 |

---

## Further Exploration

- **Agent Performance Benchmarking:** Identify top and bottom agents by SLA compliance
- **Escalation Triggers:** What characteristics predict escalation?
- **Repeat Contact Root Causes:** Why are 14.4% of customers calling back?
- **Cost per Ticket Type:** Which ticket types cost the most to resolve?
- **Seasonal Patterns:** Are breach rates higher in certain quarters?
