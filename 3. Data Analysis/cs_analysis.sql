-- ============================================================
-- Customer Service & Support Analytics – SQL Analysis
-- Dataset : 10_Customer_Service_Support.xlsx | Sheet: 2_CLEANED_DATA
-- Engine  : DuckDB / PostgreSQL compatible
-- Table   : support_tickets
-- ============================================================

-- ── NORMALIZATION CTE ─────────────────────────────────────────────────────────
/*
WITH norm AS (
    SELECT *,
        -- Priority name variants
        CASE
            WHEN Priority = 'Khẩn Cấp' THEN 'Critical'
            WHEN Priority = 'Very High' THEN 'High'
            ELSE Priority
        END AS priority_clean,
        -- Contact channel variants
        CASE
            WHEN Contact_Channel = 'Điện Thoại' THEN 'Phone'
            WHEN Contact_Channel = 'Email/Phone' THEN 'Email'
            ELSE Contact_Channel
        END AS channel_clean,
        -- Clip negative resolution time
        GREATEST(Resolution_Time_hrs, 0)   AS res_time_clean,
        -- Clip CSAT outliers (scale is 1–5, not 1–10)
        LEAST(CSAT_Score, 5.0)             AS csat_clean
    FROM support_tickets
)
*/

-- ────────────────────────────────────────────────────────────────────────────
-- QUERY 01 | Overall Support KPIs
-- ────────────────────────────────────────────────────────────────────────────
WITH norm AS (
    SELECT *,
        CASE WHEN Priority = 'Khẩn Cấp' THEN 'Critical'
             WHEN Priority = 'Very High' THEN 'High' ELSE Priority END AS priority_clean,
        GREATEST(Resolution_Time_hrs, 0)    AS res_time_clean,
        LEAST(CSAT_Score, 5.0)              AS csat_clean
    FROM support_tickets
)
SELECT
    COUNT(*)                                                                    AS total_tickets,
    SUM(CASE WHEN SLA_Breach_Flag = 'Yes' THEN 1 ELSE 0 END)                   AS sla_breaches,
    ROUND(AVG(CASE WHEN SLA_Breach_Flag = 'Yes' THEN 1.0 ELSE 0 END)*100, 1)   AS sla_breach_pct,
    SUM(CASE WHEN First_Response_SLA_Met = 'No' THEN 1 ELSE 0 END)             AS first_resp_missed,
    ROUND(AVG(CASE WHEN First_Response_SLA_Met = 'No' THEN 1.0 ELSE 0 END)*100,1) AS first_resp_miss_pct,
    SUM(CASE WHEN Escalated_Flag = 'Yes' THEN 1 ELSE 0 END)                    AS escalated_count,
    SUM(CASE WHEN Repeat_Contact_Flag = 'Yes' THEN 1 ELSE 0 END)               AS repeat_contacts,
    SUM(CASE WHEN Was_Preventable = 'Yes' THEN 1 ELSE 0 END)                   AS preventable_count,
    ROUND(AVG(res_time_clean), 1)                                               AS avg_resolution_hrs,
    ROUND(MEDIAN(res_time_clean), 1)                                            AS median_resolution_hrs,
    ROUND(AVG(csat_clean), 2)                                                   AS avg_csat,
    ROUND(AVG(NPS_Score), 1)                                                    AS avg_nps,
    ROUND(SUM(Resolution_Cost_VND) / 1e6, 1)                                   AS total_cost_M_VND,
    SUM(CASE WHEN Ticket_Status IN ('Open','In Progress','Pending Customer','Escalated')
        THEN 1 ELSE 0 END)                                                      AS open_active_tickets
FROM norm;


-- ────────────────────────────────────────────────────────────────────────────
-- QUERY 02 | SLA Breach by Priority
-- ────────────────────────────────────────────────────────────────────────────
WITH norm AS (
    SELECT *,
        CASE WHEN Priority = 'Khẩn Cấp' THEN 'Critical'
             WHEN Priority = 'Very High' THEN 'High' ELSE Priority END AS priority_clean,
        GREATEST(Resolution_Time_hrs, 0) AS res_time_clean,
        LEAST(CSAT_Score, 5.0) AS csat_clean
    FROM support_tickets
)
SELECT
    priority_clean,
    COUNT(*) AS total,
    SUM(CASE WHEN SLA_Breach_Flag = 'Yes' THEN 1 ELSE 0 END) AS breached,
    ROUND(AVG(CASE WHEN SLA_Breach_Flag = 'Yes' THEN 1.0 ELSE 0 END)*100, 1) AS breach_pct,
    SUM(CASE WHEN Escalated_Flag = 'Yes' THEN 1 ELSE 0 END) AS escalated,
    ROUND(AVG(CASE WHEN Escalated_Flag = 'Yes' THEN 1.0 ELSE 0 END)*100, 1) AS escalation_pct,
    ROUND(AVG(res_time_clean), 1) AS avg_resolution_hrs,
    ROUND(AVG(csat_clean), 2) AS avg_csat,
    ROUND(AVG(First_Response_Time_hrs), 1) AS avg_first_resp_hrs
FROM norm
GROUP BY priority_clean
ORDER BY CASE priority_clean WHEN 'Critical' THEN 1 WHEN 'High' THEN 2 WHEN 'Medium' THEN 3 WHEN 'Low' THEN 4 END;


-- ────────────────────────────────────────────────────────────────────────────
-- QUERY 03 | Department Performance
-- ────────────────────────────────────────────────────────────────────────────
WITH norm AS (
    SELECT *, GREATEST(Resolution_Time_hrs, 0) AS res_time_clean,
              LEAST(CSAT_Score, 5.0) AS csat_clean
    FROM support_tickets
)
SELECT
    Department_Assigned,
    COUNT(*) AS total,
    ROUND(AVG(CASE WHEN SLA_Breach_Flag = 'Yes' THEN 1.0 ELSE 0 END)*100, 1) AS breach_pct,
    ROUND(AVG(CASE WHEN Escalated_Flag = 'Yes' THEN 1.0 ELSE 0 END)*100, 1) AS esc_pct,
    ROUND(AVG(res_time_clean), 1) AS avg_resolution_hrs,
    ROUND(AVG(csat_clean), 2) AS avg_csat,
    ROUND(SUM(Resolution_Cost_VND)/1e6, 2) AS total_cost_M,
    ROUND(AVG(Resolution_Cost_VND)/1e3, 1) AS avg_cost_K
FROM norm
GROUP BY Department_Assigned
ORDER BY breach_pct DESC;


-- ────────────────────────────────────────────────────────────────────────────
-- QUERY 04 | Contact Channel Analysis
-- ────────────────────────────────────────────────────────────────────────────
WITH norm AS (
    SELECT *,
        CASE WHEN Contact_Channel = 'Điện Thoại' THEN 'Phone'
             WHEN Contact_Channel = 'Email/Phone' THEN 'Email'
             ELSE Contact_Channel END AS channel_clean,
        GREATEST(Resolution_Time_hrs, 0) AS res_time_clean,
        LEAST(CSAT_Score, 5.0) AS csat_clean
    FROM support_tickets
)
SELECT
    channel_clean,
    COUNT(*) AS total,
    ROUND(AVG(CASE WHEN SLA_Breach_Flag = 'Yes' THEN 1.0 ELSE 0 END)*100, 1) AS breach_pct,
    ROUND(AVG(csat_clean), 2) AS avg_csat,
    ROUND(AVG(res_time_clean), 1) AS avg_resolution_hrs,
    ROUND(AVG(Queue_Wait_Time_mins), 1) AS avg_queue_wait_mins,
    ROUND(AVG(Agent_Handle_Time_mins), 1) AS avg_handle_mins
FROM norm
GROUP BY channel_clean
ORDER BY breach_pct DESC;


-- ────────────────────────────────────────────────────────────────────────────
-- QUERY 05 | Root Cause & Preventability Analysis
-- ────────────────────────────────────────────────────────────────────────────
WITH norm AS (
    SELECT *, GREATEST(Resolution_Time_hrs, 0) AS res_time_clean
    FROM support_tickets
)
SELECT
    Root_Cause_Category,
    COUNT(*) AS total,
    SUM(CASE WHEN Was_Preventable = 'Yes' THEN 1 ELSE 0 END) AS preventable,
    ROUND(AVG(CASE WHEN Was_Preventable = 'Yes' THEN 1.0 ELSE 0 END)*100, 1) AS preventable_pct,
    ROUND(AVG(Resolution_Cost_VND)/1e3, 1) AS avg_cost_K,
    ROUND(SUM(Resolution_Cost_VND)/1e6, 2) AS total_cost_M,
    ROUND(AVG(res_time_clean), 1) AS avg_resolution_hrs
FROM norm
GROUP BY Root_Cause_Category
ORDER BY total DESC;


-- ────────────────────────────────────────────────────────────────────────────
-- QUERY 06 | Quarterly Trend
-- ────────────────────────────────────────────────────────────────────────────
WITH norm AS (
    SELECT *, LEAST(CSAT_Score, 5.0) AS csat_clean
    FROM support_tickets
)
SELECT
    Quarter,
    COUNT(*) AS total,
    ROUND(AVG(CASE WHEN SLA_Breach_Flag = 'Yes' THEN 1.0 ELSE 0 END)*100, 1) AS breach_pct,
    ROUND(AVG(csat_clean), 2) AS avg_csat,
    SUM(CASE WHEN Escalated_Flag = 'Yes' THEN 1 ELSE 0 END) AS escalated,
    ROUND(SUM(Resolution_Cost_VND)/1e6, 2) AS total_cost_M
FROM norm
GROUP BY Quarter
ORDER BY Quarter;


-- ────────────────────────────────────────────────────────────────────────────
-- QUERY 07 | Monthly Trend with Breach Rate
-- ────────────────────────────────────────────────────────────────────────────
SELECT
    Month,
    COUNT(*) AS total,
    SUM(CASE WHEN SLA_Breach_Flag = 'Yes' THEN 1 ELSE 0 END) AS breached,
    ROUND(AVG(CASE WHEN SLA_Breach_Flag = 'Yes' THEN 1.0 ELSE 0 END)*100, 1) AS breach_pct,
    ROUND(AVG(LEAST(CSAT_Score, 5.0)), 2) AS avg_csat
FROM support_tickets
GROUP BY Month
ORDER BY CASE Month
    WHEN 'Jan' THEN 1 WHEN 'Feb' THEN 2 WHEN 'Mar' THEN 3
    WHEN 'Apr' THEN 4 WHEN 'May' THEN 5 WHEN 'Jun' THEN 6
    WHEN 'Jul' THEN 7 WHEN 'Aug' THEN 8 WHEN 'Sep' THEN 9
    WHEN 'Oct' THEN 10 WHEN 'Nov' THEN 11 WHEN 'Dec' THEN 12 END;


-- ────────────────────────────────────────────────────────────────────────────
-- QUERY 08 | Low Priority SLA Paradox
-- Low Priority has HIGHEST SLA breach rate (60.5%) and LONGEST resolution (1,069h)
-- ────────────────────────────────────────────────────────────────────────────
WITH norm AS (
    SELECT *,
        CASE WHEN Priority = 'Khẩn Cấp' THEN 'Critical'
             WHEN Priority = 'Very High' THEN 'High' ELSE Priority END AS priority_clean,
        GREATEST(Resolution_Time_hrs, 0) AS res_time_clean
    FROM support_tickets
)
SELECT
    priority_clean,
    COUNT(*) AS total,
    ROUND(AVG(res_time_clean), 1) AS avg_resolution_hrs,
    ROUND(AVG(res_time_clean)/24, 1) AS avg_resolution_days,
    ROUND(AVG(CASE WHEN SLA_Breach_Flag = 'Yes' THEN 1.0 ELSE 0 END)*100, 1) AS breach_pct,
    ROUND(PERCENTILE_CONT(0.9) WITHIN GROUP (ORDER BY res_time_clean), 1) AS p90_resolution_hrs,
    MAX(res_time_clean) AS max_resolution_hrs,
    SUM(CASE WHEN res_time_clean > 720 THEN 1 ELSE 0 END) AS tickets_over_30days
FROM norm
GROUP BY priority_clean
ORDER BY avg_resolution_hrs DESC;


-- ────────────────────────────────────────────────────────────────────────────
-- QUERY 09 | Escalation Deep-Dive
-- ────────────────────────────────────────────────────────────────────────────
SELECT
    Escalation_Level,
    Escalation_Reason,
    COUNT(*) AS count,
    ROUND(AVG(LEAST(CSAT_Score, 5.0)), 2) AS avg_csat,
    ROUND(AVG(GREATEST(Resolution_Time_hrs, 0)), 1) AS avg_resolution_hrs,
    ROUND(AVG(Resolution_Cost_VND)/1e3, 1) AS avg_cost_K
FROM support_tickets
WHERE Escalated_Flag = 'Yes'
GROUP BY Escalation_Level, Escalation_Reason
ORDER BY count DESC;


-- ────────────────────────────────────────────────────────────────────────────
-- QUERY 10 | Agent Performance Leaderboard
-- ────────────────────────────────────────────────────────────────────────────
WITH norm AS (
    SELECT *, LEAST(CSAT_Score, 5.0) AS csat_clean
    FROM support_tickets
)
SELECT
    Agent_Name,
    COUNT(*) AS total_tickets,
    ROUND(AVG(CASE WHEN SLA_Breach_Flag = 'Yes' THEN 1.0 ELSE 0 END)*100, 1) AS breach_pct,
    ROUND(AVG(csat_clean), 2) AS avg_csat,
    SUM(CASE WHEN Escalated_Flag = 'Yes' THEN 1 ELSE 0 END) AS escalations,
    ROUND(AVG(Agent_Handle_Time_mins), 1) AS avg_handle_mins,
    SUM(CASE WHEN Repeat_Contact_Flag = 'Yes' THEN 1 ELSE 0 END) AS repeat_contacts,
    ROUND(SUM(Resolution_Cost_VND)/1e6, 2) AS total_cost_M
FROM norm
GROUP BY Agent_Name
ORDER BY total_tickets DESC
LIMIT 15;


-- ────────────────────────────────────────────────────────────────────────────
-- QUERY 11 | Third-Party Dependency – Highest Avg Cost
-- ────────────────────────────────────────────────────────────────────────────
WITH norm AS (
    SELECT *, GREATEST(Resolution_Time_hrs, 0) AS res_time_clean
    FROM support_tickets
)
SELECT
    Root_Cause_Category,
    COUNT(*) AS total,
    ROUND(AVG(Resolution_Cost_VND)/1e3, 1) AS avg_cost_K,
    ROUND(SUM(Resolution_Cost_VND)/1e6, 2) AS total_cost_M,
    ROUND(AVG(res_time_clean), 1) AS avg_res_hrs,
    SUM(CASE WHEN Was_Preventable = 'Yes' THEN 1 ELSE 0 END) AS preventable_count
FROM norm
ORDER BY avg_cost_K DESC
LIMIT 5;


-- ────────────────────────────────────────────────────────────────────────────
-- QUERY 12 | Repeat Contact Analysis
-- ────────────────────────────────────────────────────────────────────────────
SELECT
    Ticket_Type,
    COUNT(*) AS total,
    SUM(CASE WHEN Repeat_Contact_Flag = 'Yes' THEN 1 ELSE 0 END) AS repeat_contacts,
    ROUND(AVG(CASE WHEN Repeat_Contact_Flag = 'Yes' THEN 1.0 ELSE 0 END)*100, 1) AS repeat_pct,
    ROUND(AVG(LEAST(CSAT_Score, 5.0)), 2) AS avg_csat
FROM support_tickets
GROUP BY Ticket_Type
ORDER BY repeat_pct DESC;


-- ────────────────────────────────────────────────────────────────────────────
-- QUERY 13 | Unresolved Tickets – Risk Assessment
-- ────────────────────────────────────────────────────────────────────────────
SELECT
    Ticket_ID,
    Priority,
    Department_Assigned,
    Ticket_Type,
    Ticket_Status,
    Resolution_Type,
    GREATEST(Resolution_Time_hrs, 0) AS resolution_hrs,
    ROUND(GREATEST(Resolution_Time_hrs, 0)/24, 1) AS resolution_days,
    SLA_Breach_Flag,
    Escalated_Flag,
    ROUND(Resolution_Cost_VND/1e3, 1) AS cost_K,
    Agent_Name
FROM support_tickets
WHERE Resolution_Type = 'Unresolved'
ORDER BY GREATEST(Resolution_Time_hrs, 0) DESC
LIMIT 20;


-- ────────────────────────────────────────────────────────────────────────────
-- QUERY 14 | Zalo Channel SLA Worst Performance (65.5%)
-- ────────────────────────────────────────────────────────────────────────────
WITH norm AS (
    SELECT *,
        CASE WHEN Contact_Channel = 'Điện Thoại' THEN 'Phone'
             WHEN Contact_Channel = 'Email/Phone' THEN 'Email'
             ELSE Contact_Channel END AS channel_clean,
        LEAST(CSAT_Score, 5.0) AS csat_clean
    FROM support_tickets
)
SELECT
    channel_clean,
    Ticket_Type,
    COUNT(*) AS count,
    ROUND(AVG(CASE WHEN SLA_Breach_Flag = 'Yes' THEN 1.0 ELSE 0 END)*100, 1) AS breach_pct,
    ROUND(AVG(csat_clean), 2) AS avg_csat,
    ROUND(AVG(Queue_Wait_Time_mins), 1) AS avg_queue_mins
FROM norm
WHERE channel_clean = 'Zalo'
GROUP BY channel_clean, Ticket_Type
ORDER BY breach_pct DESC;


-- ────────────────────────────────────────────────────────────────────────────
-- QUERY 15 | Preventable Issue Cost – Lost Money
-- ────────────────────────────────────────────────────────────────────────────
SELECT
    Was_Preventable,
    COUNT(*) AS tickets,
    ROUND(SUM(Resolution_Cost_VND)/1e6, 2) AS total_cost_M,
    ROUND(AVG(Resolution_Cost_VND)/1e3, 1) AS avg_cost_K,
    ROUND(AVG(GREATEST(Resolution_Time_hrs, 0)), 1) AS avg_res_hrs,
    ROUND(AVG(LEAST(CSAT_Score, 5.0)), 2) AS avg_csat
FROM support_tickets
GROUP BY Was_Preventable
ORDER BY Was_Preventable;


-- ────────────────────────────────────────────────────────────────────────────
-- QUERY 16 | Customer Success Dept – Highest Breach (63.6%)
-- ────────────────────────────────────────────────────────────────────────────
WITH norm AS (
    SELECT *, LEAST(CSAT_Score, 5.0) AS csat_clean,
              GREATEST(Resolution_Time_hrs, 0) AS res_clean
    FROM support_tickets
    WHERE Department_Assigned = 'Customer Success'
)
SELECT
    Ticket_Type,
    COUNT(*) AS count,
    ROUND(AVG(CASE WHEN SLA_Breach_Flag = 'Yes' THEN 1.0 ELSE 0 END)*100, 1) AS breach_pct,
    ROUND(AVG(csat_clean), 2) AS avg_csat,
    ROUND(AVG(res_clean), 1) AS avg_res_hrs,
    SUM(CASE WHEN Escalated_Flag = 'Yes' THEN 1 ELSE 0 END) AS escalated
FROM norm
GROUP BY Ticket_Type
ORDER BY breach_pct DESC;


-- ────────────────────────────────────────────────────────────────────────────
-- QUERY 17 | Q4 SLA Deterioration Diagnosis
-- ────────────────────────────────────────────────────────────────────────────
WITH norm AS (
    SELECT *,
        CASE WHEN Priority = 'Khẩn Cấp' THEN 'Critical'
             WHEN Priority = 'Very High' THEN 'High' ELSE Priority END AS priority_clean
    FROM support_tickets
    WHERE Quarter = 'Q4'
)
SELECT
    priority_clean,
    Department_Assigned,
    COUNT(*) AS count,
    ROUND(AVG(CASE WHEN SLA_Breach_Flag = 'Yes' THEN 1.0 ELSE 0 END)*100, 1) AS breach_pct,
    ROUND(AVG(GREATEST(Resolution_Time_hrs, 0)), 1) AS avg_res_hrs
FROM norm
GROUP BY priority_clean, Department_Assigned
ORDER BY breach_pct DESC;


-- ────────────────────────────────────────────────────────────────────────────
-- QUERY 18 | SLA Target vs Actual – First Response Gap
-- ────────────────────────────────────────────────────────────────────────────
WITH norm AS (
    SELECT *,
        CASE WHEN Priority = 'Khẩn Cấp' THEN 'Critical'
             WHEN Priority = 'Very High' THEN 'High' ELSE Priority END AS priority_clean
    FROM support_tickets
)
SELECT
    priority_clean,
    AVG(SLA_Response_hrs) AS sla_target_hrs,
    ROUND(AVG(First_Response_Time_hrs), 1) AS avg_actual_hrs,
    ROUND(AVG(First_Response_Time_hrs) - AVG(SLA_Response_hrs), 1) AS gap_hrs,
    ROUND(AVG(CASE WHEN First_Response_SLA_Met = 'Yes' THEN 1.0 ELSE 0 END)*100, 1) AS first_resp_met_pct,
    COUNT(*) AS total
FROM norm
GROUP BY priority_clean
ORDER BY CASE priority_clean WHEN 'Critical' THEN 1 WHEN 'High' THEN 2 WHEN 'Medium' THEN 3 WHEN 'Low' THEN 4 END;


-- ────────────────────────────────────────────────────────────────────────────
-- QUERY 19 | Data Quality Issues Audit
-- ────────────────────────────────────────────────────────────────────────────
SELECT 'Negative Resolution_Time_hrs' AS issue,
    COUNT(*) AS count
FROM support_tickets WHERE Resolution_Time_hrs < 0
UNION ALL
SELECT 'CSAT_Score > 5 (outlier)',
    COUNT(*) FROM support_tickets WHERE CSAT_Score > 5
UNION ALL
SELECT 'Missing CSAT_Score',
    COUNT(*) FROM support_tickets WHERE CSAT_Score IS NULL
UNION ALL
SELECT 'Missing NPS_Score',
    COUNT(*) FROM support_tickets WHERE NPS_Score IS NULL
UNION ALL
SELECT 'Missing Closed_Date',
    COUNT(*) FROM support_tickets WHERE Closed_Date IS NULL
UNION ALL
SELECT 'Priority name variant: Khẩn Cấp',
    COUNT(*) FROM support_tickets WHERE Priority = 'Khẩn Cấp'
UNION ALL
SELECT 'Priority name variant: Very High',
    COUNT(*) FROM support_tickets WHERE Priority = 'Very High'
UNION ALL
SELECT 'Channel variant: Điện Thoại',
    COUNT(*) FROM support_tickets WHERE Contact_Channel = 'Điện Thoại'
UNION ALL
SELECT 'Channel variant: Email/Phone',
    COUNT(*) FROM support_tickets WHERE Contact_Channel = 'Email/Phone'
ORDER BY count DESC;


-- ────────────────────────────────────────────────────────────────────────────
-- QUERY 20 | Resolution Type Distribution & Open Backlog
-- ────────────────────────────────────────────────────────────────────────────
SELECT
    Resolution_Type,
    Ticket_Status,
    COUNT(*) AS count,
    ROUND(COUNT(*) * 100.0 / 500, 1) AS pct_of_total,
    ROUND(AVG(GREATEST(Resolution_Time_hrs, 0)), 1) AS avg_res_hrs,
    ROUND(AVG(Resolution_Cost_VND)/1e3, 1) AS avg_cost_K,
    ROUND(AVG(LEAST(CSAT_Score, 5.0)), 2) AS avg_csat
FROM support_tickets
GROUP BY Resolution_Type, Ticket_Status
ORDER BY count DESC;
