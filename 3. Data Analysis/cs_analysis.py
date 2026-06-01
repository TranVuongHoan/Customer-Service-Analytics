"""
Customer Service & Support Analytics – EDA Script
Dataset: 10_Customer_Service_Support.xlsx | Sheet: 2_CLEANED_DATA | 500 rows × 45 cols
Charts: 7 matplotlib figures saved to C:\Data Analysis\Output\
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import warnings
warnings.filterwarnings('ignore')

# ── CONFIG ─────────────────────────────────────────────────────────────────────
FILE   = r"C:\Data Analysis\10_Customer_Service_Support.xlsx"
SHEET  = "2_CLEANED_DATA"
OUTDIR = r"C:\Data Analysis\Output"

COLORS = {
    'primary': '#1a56db', 'danger': '#e02424', 'warning': '#ff8c00',
    'success': '#057a55', 'neutral': '#6b7280', 'light': '#e5edff', 'bg': '#f8f9fa',
    'purple': '#7e3af2', 'teal': '#0891b2',
}

# ── LOAD & NORMALIZE ───────────────────────────────────────────────────────────
df = pd.read_excel(FILE, sheet_name=SHEET)

df['priority_clean'] = df['Priority'].replace({'Khẩn Cấp': 'Critical', 'Very High': 'High'})
df['channel_clean']  = df['Contact_Channel'].replace({'Điện Thoại': 'Phone', 'Email/Phone': 'Email'})
df['res_time_clean'] = df['Resolution_Time_hrs'].clip(lower=0)
df['csat_clean']     = df['CSAT_Score'].clip(upper=5)
month_order = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
df['Month_cat'] = pd.Categorical(df['Month'], categories=month_order, ordered=True)


# ── CQ1: SLA Breach Overview ───────────────────────────────────────────────────
def cq1_sla_overview():
    fig, axes = plt.subplots(1, 3, figsize=(16, 5))
    fig.patch.set_facecolor(COLORS['bg'])
    fig.suptitle('SLA Breach Overview – 55.4% Tickets Breach SLA', fontsize=16, fontweight='bold')

    # Pie: SLA breach status
    ax = axes[0]
    ax.set_facecolor(COLORS['bg'])
    ax.pie([277, 223], labels=['SLA Breach\n55.4%', 'On-Time\n44.6%'],
           colors=[COLORS['danger'], COLORS['success']],
           startangle=90, wedgeprops={'edgecolor': 'white', 'linewidth': 2},
           explode=[0.05, 0])
    ax.set_title('SLA Breach Rate', fontsize=12, fontweight='bold')

    # Bar: SLA breach by priority
    ax2 = axes[1]
    ax2.set_facecolor(COLORS['bg'])
    priority_order = ['Critical', 'High', 'Medium', 'Low']
    pri_g = df.groupby('priority_clean').agg(
        count=('Ticket_ID', 'count'),
        breach=('SLA_Breach_Flag', lambda x: (x == 'Yes').sum())
    ).reindex(priority_order)
    pri_g['breach_pct'] = (pri_g['breach'] / pri_g['count'] * 100).round(1)
    bar_c = [COLORS['danger'] if v > 55 else COLORS['warning'] for v in pri_g['breach_pct']]
    bars = ax2.bar(priority_order, pri_g['breach_pct'], color=bar_c, edgecolor='white', width=0.6)
    ax2.axhline(55.4, color=COLORS['neutral'], linestyle='--', linewidth=1.2, label='Avg 55.4%')
    ax2.set_ylabel('SLA Breach %', fontsize=10)
    ax2.set_title('SLA Breach % by Priority', fontsize=12, fontweight='bold')
    for bar, val in zip(bars, pri_g['breach_pct']):
        ax2.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.5,
                 f'{val}%', ha='center', fontsize=10, fontweight='bold')
    ax2.legend(fontsize=9)
    ax2.annotate('⚠ Low priority\nworst breach!', xy=(3, pri_g.loc['Low', 'breach_pct']),
                 xytext=(2.2, 64), fontsize=9, color=COLORS['danger'],
                 arrowprops=dict(arrowstyle='->', color=COLORS['danger']))
    ax2.spines[['top', 'right']].set_visible(False)

    # Bar: SLA breach by department
    ax3 = axes[2]
    ax3.set_facecolor(COLORS['bg'])
    dept_g = df.groupby('Department_Assigned').agg(
        count=('Ticket_ID', 'count'),
        breach=('SLA_Breach_Flag', lambda x: (x == 'Yes').sum())
    ).reset_index()
    dept_g['breach_pct'] = (dept_g['breach'] / dept_g['count'] * 100).round(1)
    dept_g = dept_g.sort_values('breach_pct', ascending=True)
    bar_c3 = [COLORS['danger'] if v > 60 else COLORS['warning'] if v > 52 else COLORS['success']
              for v in dept_g['breach_pct']]
    bars3 = ax3.barh(dept_g['Department_Assigned'], dept_g['breach_pct'],
                     color=bar_c3, edgecolor='white', height=0.6)
    ax3.axvline(55.4, color=COLORS['neutral'], linestyle='--', linewidth=1.2, label='Avg 55.4%')
    ax3.set_xlabel('SLA Breach %', fontsize=10)
    ax3.set_title('SLA Breach % by Department', fontsize=12, fontweight='bold')
    for bar, val in zip(bars3, dept_g['breach_pct']):
        ax3.text(bar.get_width() + 0.3, bar.get_y() + bar.get_height() / 2,
                 f'{val}%', va='center', fontsize=9)
    ax3.legend(fontsize=9)
    ax3.spines[['top', 'right']].set_visible(False)

    plt.tight_layout()
    plt.savefig(f"{OUTDIR}\\cq1_sla_overview.png", dpi=150, bbox_inches='tight')
    plt.close()
    print("✅ cq1_sla_overview.png")


# ── CQ2: Resolution Time Analysis ─────────────────────────────────────────────
def cq2_resolution_time():
    fig, axes = plt.subplots(1, 2, figsize=(14, 6))
    fig.patch.set_facecolor(COLORS['bg'])
    fig.suptitle('Resolution Time Analysis', fontsize=16, fontweight='bold')

    # Left: resolution time distribution
    ax = axes[0]
    ax.set_facecolor(COLORS['bg'])
    res = df['res_time_clean'].dropna()
    res_capped = res.clip(upper=res.quantile(0.95))
    ax.hist(res_capped, bins=30, color=COLORS['primary'], alpha=0.7, edgecolor='white')
    ax.axvline(res.mean(), color=COLORS['danger'], linewidth=2,
               linestyle='--', label=f'Mean {res.mean():.0f}h')
    ax.axvline(res.median(), color=COLORS['warning'], linewidth=2,
               linestyle='--', label=f'Median {res.median():.0f}h')
    ax.set_xlabel('Resolution Time (Hours)', fontsize=10)
    ax.set_ylabel('Number of Tickets', fontsize=10)
    ax.set_title('Resolution Time Distribution (95th pct cap)', fontsize=12, fontweight='bold')
    ax.legend(fontsize=9)
    ax.spines[['top', 'right']].set_visible(False)

    # Right: avg resolution by priority (shows Low paradox)
    ax2 = axes[1]
    ax2.set_facecolor(COLORS['bg'])
    priority_order = ['Critical', 'High', 'Medium', 'Low']
    pri_res = df.groupby('priority_clean')['res_time_clean'].mean().reindex(priority_order)
    bar_c = [COLORS['success'], COLORS['warning'], COLORS['warning'], COLORS['danger']]
    bars = ax2.bar(priority_order, pri_res.values, color=bar_c, edgecolor='white', width=0.6)
    ax2.set_ylabel('Avg Resolution Time (Hours)', fontsize=10)
    ax2.set_title('Avg Resolution Time by Priority\nLow Priority: Longest Wait!', fontsize=12, fontweight='bold')
    for bar, val in zip(bars, pri_res.values):
        ax2.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 10,
                 f'{val:.0f}h\n({val/24:.1f}d)', ha='center', fontsize=9)
    ax2.annotate('⚠ Low priority neglected\n1,069h avg = 44 days!', xy=(3, 1068),
                 xytext=(2.0, 1200), fontsize=9, color=COLORS['danger'],
                 arrowprops=dict(arrowstyle='->', color=COLORS['danger']))
    ax2.spines[['top', 'right']].set_visible(False)

    plt.tight_layout()
    plt.savefig(f"{OUTDIR}\\cq2_resolution_time.png", dpi=150, bbox_inches='tight')
    plt.close()
    print("✅ cq2_resolution_time.png")


# ── CQ3: Root Cause & Preventability ──────────────────────────────────────────
def cq3_root_cause():
    rc = df.groupby('Root_Cause_Category').agg(
        count=('Ticket_ID', 'count'),
        preventable=('Was_Preventable', lambda x: (x == 'Yes').sum()),
        avg_cost=('Resolution_Cost_VND', 'mean')
    ).reset_index().sort_values('count', ascending=True)
    rc['prev_pct']   = (rc['preventable'] / rc['count'] * 100).round(1)
    rc['avg_cost_K'] = rc['avg_cost'] / 1e3

    fig, axes = plt.subplots(1, 2, figsize=(14, 6))
    fig.patch.set_facecolor(COLORS['bg'])
    fig.suptitle('Root Cause Analysis & Preventability', fontsize=16, fontweight='bold')

    ax = axes[0]
    ax.set_facecolor(COLORS['bg'])
    bar_c = [COLORS['danger'] if v > 30 else COLORS['warning'] if v > 20 else COLORS['success']
             for v in rc['prev_pct']]
    bars = ax.barh(rc['Root_Cause_Category'], rc['count'], color=COLORS['light'],
                   edgecolor=COLORS['primary'], height=0.6, label='Total Count')
    bars2 = ax.barh(rc['Root_Cause_Category'], rc['preventable'], color=bar_c,
                    edgecolor='white', height=0.6, label='Preventable')
    ax.set_xlabel('Number of Tickets', fontsize=10)
    ax.set_title('Root Cause: Total vs Preventable', fontsize=12, fontweight='bold')
    ax.legend(fontsize=9)
    ax.spines[['top', 'right']].set_visible(False)

    ax2 = axes[1]
    ax2.set_facecolor(COLORS['bg'])
    rc_s = rc.sort_values('avg_cost_K', ascending=True)
    bar_c2 = [COLORS['danger'] if v > 450 else COLORS['warning'] if v > 380 else COLORS['success']
              for v in rc_s['avg_cost_K']]
    bars3 = ax2.barh(rc_s['Root_Cause_Category'], rc_s['avg_cost_K'],
                     color=bar_c2, edgecolor='white', height=0.6)
    ax2.set_xlabel('Avg Resolution Cost (K VND)', fontsize=10)
    ax2.set_title('Avg Cost by Root Cause', fontsize=12, fontweight='bold')
    for bar, val in zip(bars3, rc_s['avg_cost_K']):
        ax2.text(bar.get_width() + 2, bar.get_y() + bar.get_height() / 2,
                 f'{val:.0f}K', va='center', fontsize=9)
    ax2.spines[['top', 'right']].set_visible(False)

    plt.tight_layout()
    plt.savefig(f"{OUTDIR}\\cq3_root_cause.png", dpi=150, bbox_inches='tight')
    plt.close()
    print("✅ cq3_root_cause.png")


# ── CQ4: Channel & CSAT Analysis ──────────────────────────────────────────────
def cq4_channel_csat():
    ch = df.groupby('channel_clean').agg(
        count=('Ticket_ID', 'count'),
        breach=('SLA_Breach_Flag', lambda x: (x == 'Yes').sum()),
        avg_csat=('csat_clean', 'mean'),
        avg_res=('res_time_clean', 'mean')
    ).reset_index()
    ch['breach_pct'] = (ch['breach'] / ch['count'] * 100).round(1)
    ch = ch.sort_values('avg_csat', ascending=False)

    fig, axes = plt.subplots(1, 2, figsize=(14, 6))
    fig.patch.set_facecolor(COLORS['bg'])
    fig.suptitle('Contact Channel & CSAT Performance', fontsize=16, fontweight='bold')

    ax = axes[0]
    ax.set_facecolor(COLORS['bg'])
    bar_c = [COLORS['success'] if v >= 3.6 else COLORS['warning'] if v >= 3.4 else COLORS['danger']
             for v in ch['avg_csat']]
    bars = ax.barh(ch['channel_clean'], ch['avg_csat'], color=bar_c, edgecolor='white', height=0.6)
    ax.axvline(3.51, color=COLORS['neutral'], linestyle='--', linewidth=1.2, label='Avg 3.51')
    ax.set_xlabel('Avg CSAT Score (1–5)', fontsize=10)
    ax.set_title('CSAT Score by Contact Channel', fontsize=12, fontweight='bold')
    for bar, val in zip(bars, ch['avg_csat']):
        ax.text(bar.get_width() + 0.02, bar.get_y() + bar.get_height() / 2,
                f'{val:.2f}', va='center', fontsize=9)
    ax.legend(fontsize=9)
    ax.spines[['top', 'right']].set_visible(False)

    ax2 = axes[1]
    ax2.set_facecolor(COLORS['bg'])
    ch_s = ch.sort_values('breach_pct', ascending=True)
    bar_c2 = [COLORS['danger'] if v > 60 else COLORS['warning'] if v > 54 else COLORS['success']
              for v in ch_s['breach_pct']]
    bars2 = ax2.barh(ch_s['channel_clean'], ch_s['breach_pct'],
                     color=bar_c2, edgecolor='white', height=0.6)
    ax2.axvline(55.4, color=COLORS['neutral'], linestyle='--', linewidth=1.2, label='Avg 55.4%')
    ax2.set_xlabel('SLA Breach %', fontsize=10)
    ax2.set_title('SLA Breach % by Channel\n(Zalo worst at 65.5%)', fontsize=12, fontweight='bold')
    for bar, val in zip(bars2, ch_s['breach_pct']):
        ax2.text(bar.get_width() + 0.3, bar.get_y() + bar.get_height() / 2,
                 f'{val}%', va='center', fontsize=9)
    ax2.legend(fontsize=9)
    ax2.spines[['top', 'right']].set_visible(False)

    plt.tight_layout()
    plt.savefig(f"{OUTDIR}\\cq4_channel_csat.png", dpi=150, bbox_inches='tight')
    plt.close()
    print("✅ cq4_channel_csat.png")


# ── CQ5: Quarterly & Monthly Trend ────────────────────────────────────────────
def cq5_trend():
    q = df.groupby('Quarter').agg(
        count=('Ticket_ID', 'count'),
        breach=('SLA_Breach_Flag', lambda x: (x == 'Yes').sum()),
        avg_csat=('csat_clean', 'mean'),
        cost=('Resolution_Cost_VND', 'sum')
    ).reset_index().sort_values('Quarter')
    q['breach_pct'] = (q['breach'] / q['count'] * 100).round(1)
    q['cost_M'] = q['cost'] / 1e6

    m = df.groupby('Month_cat', observed=True).agg(
        count=('Ticket_ID', 'count'),
        breach=('SLA_Breach_Flag', lambda x: (x == 'Yes').sum())
    ).reset_index()
    m['breach_pct'] = (m['breach'] / m['count'] * 100).round(1)
    months = [str(x) for x in m['Month_cat']]

    fig, axes = plt.subplots(2, 1, figsize=(14, 9))
    fig.patch.set_facecolor(COLORS['bg'])
    fig.suptitle('Quarterly & Monthly Trends (FY2024)', fontsize=16, fontweight='bold')

    ax = axes[0]
    ax.set_facecolor(COLORS['bg'])
    ax2_twin = ax.twinx()
    x = np.arange(len(q))
    ax.bar(x, q['count'], color=COLORS['light'], edgecolor=COLORS['primary'],
           width=0.5, label='# Tickets')
    ax2_twin.plot(x, q['breach_pct'], 'o-', color=COLORS['danger'], linewidth=2.5,
                  markersize=8, label='SLA Breach %')
    ax.set_xticks(x)
    ax.set_xticklabels(q['Quarter'])
    ax.set_ylabel('# Tickets', fontsize=10, color=COLORS['neutral'])
    ax2_twin.set_ylabel('SLA Breach %', fontsize=10, color=COLORS['danger'])
    ax.set_title('Quarterly Ticket Volume & SLA Breach – Q4 Worsening', fontsize=12, fontweight='bold')
    for xi, val in enumerate(q['breach_pct']):
        ax2_twin.annotate(f'{val}%', (xi, val), textcoords='offset points',
                          xytext=(0, 8), ha='center', fontsize=10, color=COLORS['danger'], fontweight='bold')
    lines1, labels1 = ax.get_legend_handles_labels()
    lines2, labels2 = ax2_twin.get_legend_handles_labels()
    ax.legend(lines1 + lines2, labels1 + labels2, loc='upper left', fontsize=9)
    ax.spines[['top', 'right']].set_visible(False)

    ax3 = axes[1]
    ax3.set_facecolor(COLORS['bg'])
    bar_c = [COLORS['danger'] if v > 60 else COLORS['warning'] if v > 52 else COLORS['success']
             for v in m['breach_pct']]
    ax3.bar(months, m['breach_pct'], color=bar_c, edgecolor='white', width=0.6)
    ax3.axhline(55.4, color=COLORS['neutral'], linestyle='--', linewidth=1.2, label='Avg 55.4%')
    ax3.set_ylabel('SLA Breach %', fontsize=10)
    ax3.set_title('Monthly SLA Breach Rate', fontsize=12, fontweight='bold')
    for i, val in enumerate(m['breach_pct']):
        ax3.text(i, val + 0.5, f'{val:.0f}%', ha='center', fontsize=8)
    ax3.legend(fontsize=9)
    ax3.spines[['top', 'right']].set_visible(False)

    plt.tight_layout()
    plt.savefig(f"{OUTDIR}\\cq5_trend.png", dpi=150, bbox_inches='tight')
    plt.close()
    print("✅ cq5_trend.png")


# ── CQ6: Escalation & Repeat Contact ─────────────────────────────────────────
def cq6_escalation():
    fig, axes = plt.subplots(1, 3, figsize=(16, 5))
    fig.patch.set_facecolor(COLORS['bg'])
    fig.suptitle('Escalation & Repeat Contact Analysis', fontsize=16, fontweight='bold')

    # Pie: escalation breakdown
    ax = axes[0]
    ax.set_facecolor(COLORS['bg'])
    esc_levels = df[df['Escalated_Flag'] == 'Yes']['Escalation_Level'].value_counts()
    vals   = [esc_levels.get('L2', 0), esc_levels.get('L3', 0), esc_levels.get('Management', 0)]
    labels = [f'L2\n{vals[0]}', f'L3\n{vals[1]}', f'Management\n{vals[2]}']
    ax.pie(vals, labels=labels, colors=[COLORS['warning'], COLORS['danger'], COLORS['purple']],
           startangle=90, wedgeprops={'edgecolor': 'white', 'linewidth': 2})
    ax.set_title(f'Escalation Level Breakdown\n70 escalated (14.0%)', fontsize=11, fontweight='bold')

    # Bar: resolution type
    ax2 = axes[1]
    ax2.set_facecolor(COLORS['bg'])
    rt = df['Resolution_Type'].value_counts()
    bar_c = [COLORS['success'] if k == 'Resolved' else
             COLORS['danger'] if k == 'Unresolved' else COLORS['warning']
             for k in rt.index]
    bars = ax2.bar(range(len(rt)), rt.values, color=bar_c, edgecolor='white', width=0.6)
    ax2.set_xticks(range(len(rt)))
    ax2.set_xticklabels([k.replace(' ', '\n') for k in rt.index], fontsize=8)
    ax2.set_ylabel('Count', fontsize=10)
    ax2.set_title('Resolution Type Distribution\n59 Unresolved!', fontsize=12, fontweight='bold')
    for bar, val in zip(bars, rt.values):
        ax2.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.5,
                 str(val), ha='center', fontsize=9)
    ax2.spines[['top', 'right']].set_visible(False)

    # Bar: CSAT by ticket type
    ax3 = axes[2]
    ax3.set_facecolor(COLORS['bg'])
    tt = df.groupby('Ticket_Type')['csat_clean'].mean().sort_values(ascending=True)
    bar_c3 = [COLORS['danger'] if v < 3.4 else COLORS['warning'] if v < 3.6 else COLORS['success']
              for v in tt.values]
    bars3 = ax3.barh(tt.index, tt.values, color=bar_c3, edgecolor='white', height=0.6)
    ax3.axvline(3.51, color=COLORS['neutral'], linestyle='--', linewidth=1.2, label='Avg 3.51')
    ax3.set_xlabel('Avg CSAT Score', fontsize=10)
    ax3.set_title('CSAT by Ticket Type', fontsize=12, fontweight='bold')
    ax3.legend(fontsize=9)
    ax3.spines[['top', 'right']].set_visible(False)

    plt.tight_layout()
    plt.savefig(f"{OUTDIR}\\cq6_escalation.png", dpi=150, bbox_inches='tight')
    plt.close()
    print("✅ cq6_escalation.png")


# ── CQ7: Data Quality ─────────────────────────────────────────────────────────
def cq7_data_quality():
    fig, axes = plt.subplots(1, 2, figsize=(14, 6))
    fig.patch.set_facecolor(COLORS['bg'])
    fig.suptitle('Data Quality Report – 10_Customer_Service_Support', fontsize=16, fontweight='bold')

    ax = axes[0]
    ax.set_facecolor(COLORS['bg'])
    issues = {
        'Missing CSAT_Score':       62,
        'Missing NPS_Score':        63,
        'Missing Closed_Date':     131,
        'Negative Resolution_Time':  9,
        'CSAT > 5 (Outliers)':      17,
        'Priority Name Variants':    3,
        'Channel Name Variants':     2,
    }
    bar_c = [COLORS['danger'] if v > 50 else COLORS['warning'] for v in issues.values()]
    bars = ax.barh(list(issues.keys()), list(issues.values()),
                   color=bar_c, edgecolor='white', height=0.5)
    for bar, val in zip(bars, issues.values()):
        ax.text(bar.get_width() + 0.5, bar.get_y() + bar.get_height() / 2,
                str(val), va='center', fontsize=10, fontweight='bold')
    ax.set_xlabel('Count', fontsize=10)
    ax.set_title('Data Quality Issues Found', fontsize=12, fontweight='bold')
    ax.spines[['top', 'right']].set_visible(False)

    ax2 = axes[1]
    ax2.set_facecolor(COLORS['bg'])
    fields = ['Ticket_ID', 'Created_Date', 'Priority', 'Agent_Name',
              'CSAT_Score', 'NPS_Score', 'Closed_Date', 'Root_Cause_Category']
    completeness = []
    for f in fields:
        pct = round((1 - df[f].isna().sum() / 500) * 100, 1)
        completeness.append(pct)
    bar_c2 = [COLORS['success'] if v >= 95 else COLORS['warning'] if v >= 75 else COLORS['danger']
              for v in completeness]
    bars2 = ax2.barh(fields, completeness, color=bar_c2, edgecolor='white', height=0.6)
    ax2.axvline(100, color=COLORS['neutral'], linestyle='--', linewidth=1, alpha=0.5)
    ax2.set_xlim(0, 110)
    ax2.set_xlabel('Completeness %', fontsize=10)
    ax2.set_title('Field Completeness Rate', fontsize=12, fontweight='bold')
    for bar, val in zip(bars2, completeness):
        ax2.text(bar.get_width() + 0.5, bar.get_y() + bar.get_height() / 2,
                 f'{val:.0f}%', va='center', fontsize=9)
    ax2.spines[['top', 'right']].set_visible(False)

    plt.tight_layout()
    plt.savefig(f"{OUTDIR}\\cq7_data_quality.png", dpi=150, bbox_inches='tight')
    plt.close()
    print("✅ cq7_data_quality.png")


# ── RUN ALL ───────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("Running Customer Service & Support EDA...")
    cq1_sla_overview()
    cq2_resolution_time()
    cq3_root_cause()
    cq4_channel_csat()
    cq5_trend()
    cq6_escalation()
    cq7_data_quality()
    print("\nAll 7 charts saved to:", OUTDIR)
