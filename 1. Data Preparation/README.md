# 1. Data Preparation

## Dataset Overview

The dataset `10_Customer_Service_Support.xlsx` contains **500 support ticket records** across **6 support departments**, **8 contact channels**, and **10 root cause categories**.

## Data Fields

| Field | Type | Description |
|-------|------|-------------|
| `Ticket_ID` | String | Unique ticket identifier |
| `Customer_ID` | String | Customer identifier |
| `Agent_Name` | String | Handling support agent |
| `Department_Assigned` | String | Assigned support department |
| `Ticket_Type` | String | Category of issue (Technical, Billing, etc.) |
| `Priority` | String | Ticket urgency (Critical, High, Medium, Low) |
| `Contact_Channel` | String | How customer contacted support |
| `Root_Cause_Category` | String | Root cause classification |
| `Resolution_Type` | String | How ticket was resolved |
| `Ticket_Status` | String | Current status (Closed, In Progress, Escalated, etc.) |
| `Created_Date` | Date | Ticket creation date |
| `Closed_Date` | Date | Ticket resolution date |
| `First_Response_Time_hrs` | Float | Hours until first agent response |
| `Resolution_Time_hrs` | Float | Total hours to resolve |
| `SLA_Breached` | Boolean | Whether SLA was violated |
| `Escalated` | Boolean | Whether ticket was escalated |
| `Repeat_Contact` | Boolean | Customer contacted again for same issue |
| `CSAT_Score` | Float | Customer satisfaction score (1–5) |
| `NPS_Score` | Integer | Net Promoter Score (-100 to +100) |
| `Cost_VND` | Float | Cost to resolve the ticket |
| `Preventable` | Boolean | Whether the issue could have been prevented |
| `Handle_Time_hrs` | Float | Active agent handling time |

## Dataset Size

- **Rows:** 500 tickets
- **Departments:** 6
- **Contact Channels:** 8
- **Total Resolution Cost:** 193.8M VND
- **Period:** Full year
