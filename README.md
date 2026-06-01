# 🎧 Customer Service & Support Analytics

This repository contains a comprehensive analysis of customer support ticket data extracted from `10_Customer_Service_Support.xlsx`. The analysis covers 500 support tickets across 6 departments, 8 contact channels, and 10 root cause categories.

---

## 📁 Repository Structure

| Folder | Contents |
|--------|----------|
| `1. Data Preparation/` | Dataset overview, field descriptions |
| `2. Data Cleaning/` | Priority and channel normalization |
| `3. Data Analysis/` | 20 SQL queries + 7 Python EDA charts |
| `4. Report Creation/` | Interactive HTML dashboard |

---

## 🔑 Key Findings

- **SLA breach rate: 55.4%** — systemic failure across all 6 departments
- **Low Priority paradox:** "Low" tickets have the *highest* breach rate (60.5%) and longest resolution (44 days avg)
- **Zalo channel: 65.5% breach rate** — worst performing contact channel
- **24.4% of issues are preventable** — Data Corruption (37.5%) and Network Issues (36.6%)
- **59 unresolved tickets** remain open with no resolution path
- **17 CSAT scores > 5** on a 5-point scale — data entry error

---

## 🛠️ Tools Used
- **Python** — pandas, matplotlib
- **SQL** — DuckDB/PostgreSQL compatible
- **HTML/JS/Chart.js** — Interactive dashboard
