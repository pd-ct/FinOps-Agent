import json, math, re, subprocess
from collections import defaultdict
from datetime import datetime, timedelta

SUB_ID = "7d4012c9-35b1-4dfb-8a40-1afb255e010b"
MTD_START = "2026-04-01"
MTD_END = "2026-04-17"
PREV_START = "2026-03-01"
PREV_END = "2026-03-31"

def run_az(cmd):
    out = subprocess.check_output(cmd, text=True, shell=True)
    return json.loads(out)

def safe_float(x):
    try:
        return float(x)
    except Exception:
        return 0.0

def parse_rg(instance_id):
    if not instance_id:
        return None
    m = re.search(r"/resourceGroups/([^/]+)/", instance_id, flags=re.IGNORECASE)
    return m.group(1) if m else None

def az_usage(start_date, end_date, top=1000):
    cmd = (
        "az consumption usage list "
        f"--subscription {SUB_ID} "
        f"--start-date {start_date} --end-date {end_date} "
        f"--top {top} --output json"
    )
    return run_az(cmd)

# --- Collect all data ---
all_data = az_usage("2026-03-01", "2026-04-17")
print(f"[INFO] Total usage rows: {len(all_data)}", file=__import__('sys').stderr)

# Split MTD vs prev
mtd_rows = [r for r in all_data if r.get('usageStart','') >= MTD_START]
prev_rows = [r for r in all_data if MTD_START > r.get('usageStart','') >= PREV_START]
trend_rows = all_data  # full 46-day window

mtd_days = 17
prev_days = 31

# --- Build daily cost tables ---
# date_str -> service -> cost
daily = defaultdict(lambda: defaultdict(float))
daily_by_rg = defaultdict(lambda: defaultdict(float))
daily_by_product = defaultdict(lambda: defaultdict(float))
daily_by_rg_service = defaultdict(lambda: defaultdict(lambda: defaultdict(float)))

for r in all_data:
    cost = safe_float(r.get('pretaxCost'))
    if cost == 0:
        continue
    usage_start = r.get('usageStart', '')
    if not usage_start:
        continue
    d = usage_start.split('T')[0]
    service = r.get('consumedService') or 'Unknown'
    product = r.get('product') or r.get('instanceName') or 'Unknown'
    instance_id = r.get('instanceId') or ''
    rg = parse_rg(instance_id) or 'Unknown'
    daily[d][service] += cost
    daily_by_rg[d][rg] += cost
    daily_by_product[d][product] += cost
    daily_by_rg_service[d][rg][service] += cost

# Get all dates sorted
all_dates = sorted(daily.keys())
print(f"[INFO] Date range: {all_dates[0]} to {all_dates[-1]}", file=__import__('sys').stderr)

# --- Per-service analysis ---
services_all = set()
for d in daily.values():
    services_all.update(d.keys())

# Baseline: first 31 days (March)
baseline_dates = [d for d in all_dates if d < MTD_START]
mtd_dates = [d for d in all_dates if d >= MTD_START]

def svc_avg(svc, dates):
    total = sum(daily[d].get(svc, 0.0) for d in dates)
    return total / max(len(dates), 1), total

# Split baseline into first-half and second-half
bl_first = baseline_dates[:len(baseline_dates)//2]
bl_second = baseline_dates[len(baseline_dates)//2:]

results = []
for svc in services_all:
    bl_avg, bl_total = svc_avg(svc, baseline_dates)
    bl_first_avg, _ = svc_avg(svc, bl_first)
    bl_second_avg, _ = svc_avg(svc, bl_second)
    curr_avg, curr_total = svc_avg(svc, mtd_dates)

    dollar_change = curr_total - bl_total * (mtd_days / prev_days)
    pct_change = ((curr_avg - bl_avg) / bl_avg * 100) if bl_avg > 0 else (1000 if curr_avg > 0 else 0)

    # Trend factor
    if bl_first_avg > 0:
        trend_ratio = (bl_second_avg - bl_first_avg) / bl_first_avg
    else:
        trend_ratio = 0.0

    # Last 7 days avg vs previous 7 days avg (within full dataset)
    last7_dates = all_dates[-7:]
    prev7_dates = all_dates[-14:-7]
    last7_avg, _ = svc_avg(svc, last7_dates)
    prev7_avg, _ = svc_avg(svc, prev7_dates)
    if prev7_avg > 0:
        recent_trend = (last7_avg - prev7_avg) / prev7_avg
    else:
        recent_trend = 0.0

    # Anomaly type
    max_day = max((daily[d].get(svc, 0.0) for d in mtd_dates), default=0)
    if bl_avg <= 1e-9 and curr_avg > 0:
        anomaly_type = "New Cost Anomaly"
    elif max_day > bl_avg * 2.0 and curr_avg > bl_avg * 1.3:
        anomaly_type = "Spike Anomaly"
    elif recent_trend > 0.25 and curr_avg > bl_avg:
        anomaly_type = "Growth Trend"
    elif recent_trend < -0.2:
        anomaly_type = "Declining"
    else:
        anomaly_type = "Stable"

    # Severity
    abs_impact_day = abs(dollar_change) / max(mtd_days, 1)
    if pct_change > 300 or abs_impact_day > 4000:
        severity = "CRITICAL"
    elif pct_change > 100 or abs_impact_day > 2000:
        severity = "HIGH"
    elif pct_change > 50 or abs_impact_day > 800:
        severity = "MEDIUM"
    else:
        severity = "LOW"

    results.append({
        'service': svc,
        'bl_avg': bl_avg,
        'curr_avg': curr_avg,
        'curr_total': curr_total,
        'dollar_change': dollar_change,
        'pct_change': pct_change,
        'trend_ratio': trend_ratio,
        'recent_trend': recent_trend,
        'anomaly_type': anomaly_type,
        'severity': severity,
        'impact_per_day': abs_impact_day,
        'annualized': dollar_change * (365.0 / 30.0),
    })

# Composite score
all_pct = [r['pct_change'] for r in results]
all_impact = [r['dollar_change'] for r in results]
all_trend = [r['recent_trend'] for r in results]

def norm(vals, x):
    vmin = min(vals); vmax = max(vals)
    if abs(vmax - vmin) < 1e-9:
        return 0.0
    return (x - vmin) / (vmax - vmin)

for r in results:
    r['composite'] = (
        0.4 * norm(all_pct, r['pct_change']) +
        0.4 * norm(all_impact, r['dollar_change']) +
        0.2 * norm(all_trend, r['recent_trend'])
    )

results.sort(key=lambda x: x['composite'], reverse=True)

# --- Print top anomalies ---
print("\n=== TOP ANOMALIES BY COMPOSITE SCORE ===")
for i, r in enumerate(results[:8], 1):
    print(f"\n#{i} {r['service']}")
    print(f"  Type: {r['anomaly_type']} | Severity: {r['severity']}")
    print(f"  Baseline avg: {r['bl_avg']:.4f}/day | Current MTD avg: {r['curr_avg']:.4f}/day")
    print(f"  % Change: {r['pct_change']:.2f}% | $ Change total: {r['dollar_change']:.4f}")
    print(f"  Impact/day: {r['impact_per_day']:.4f} | Annualized: {r['annualized']:.4f}")
    print(f"  Composite: {r['composite']:.4f}")
    print(f"  Recent trend (last7/prev7): {r['recent_trend']:.4f}")

# --- Trend analysis: daily totals per service ---
print("\n\n=== DAILY TREND BY SERVICE ===")
# For each service, print last 46 days
for svc in sorted(services_all):
    daily_vals = [(d, daily[d].get(svc, 0.0)) for d in all_dates]
    print(f"\n[{svc}]")
    for d, v in daily_vals:
        bar = '#' * min(int(v * 10), 50) if v > 0 else ''
        print(f"  {d}: {v:.4f} {bar}")

# --- Cognitive Services detailed breakdown ---
print("\n\n=== COGNITIVE SERVICES DETAILED BREAKDOWN ===")
cs_rows = [r for r in all_data if r.get('consumedService') == 'Microsoft.CognitiveServices']
# Group by product + date
cs_daily_product = defaultdict(lambda: defaultdict(float))
for r in cs_rows:
    cost = safe_float(r.get('pretaxCost'))
    d = r.get('usageStart', '').split('T')[0]
    product = r.get('product') or r.get('instanceName') or 'Unknown'
    cs_daily_product[d][product] += cost

print(f"\nTotal Cognitive Services rows: {len(cs_rows)}")
print(f"Unique products: {len(cs_daily_product.get(list(cs_daily_product.keys())[0], {}))}")

# Print daily totals
cs_daily_total = defaultdict(float)
for r in cs_rows:
    d = r.get('usageStart', '').split('T')[0]
    cs_daily_total[d] += safe_float(r.get('pretaxCost'))

print("\nDaily Cognitive Services totals:")
for d in sorted(cs_daily_total.keys()):
    v = cs_daily_total[d]
    bar = '#' * min(int(v * 2), 80)
    print(f"  {d}: INR {v:.4f} {bar}")

# Print by product for full period
print("\nCognitive Services by product (full period):")
product_totals = defaultdict(float)
for r in cs_rows:
    product_totals[r.get('product') or 'Unknown'] += safe_float(r.get('pretaxCost'))
for p, c in sorted(product_totals.items(), key=lambda x: x[1], reverse=True):
    print(f"  {p}: INR {c:.4f}")

# Tags breakdown
print("\nCognitive Services by tags (deployment):")
tag_totals = defaultdict(float)
for r in cs_rows:
    tags = r.get('tags', {}) or {}
    dep = tags.get('deployment', 'untagged')
    tag_totals[dep] += safe_float(r.get('pretaxCost'))
for t, c in sorted(tag_totals.items(), key=lambda x: x[1], reverse=True):
    print(f"  deployment={t}: INR {c:.4f}")

# --- Network cost breakdown ---
print("\n\n=== NETWORK COST DETAILED BREAKDOWN ===")
net_rows = [r for r in all_data if r.get('consumedService') == 'microsoft.network']
print(f"Total network rows: {len(net_rows)}")
net_daily = defaultdict(float)
net_by_product = defaultdict(float)
net_by_rg = defaultdict(float)
for r in net_rows:
    cost = safe_float(r.get('pretaxCost'))
    d = r.get('usageStart', '').split('T')[0]
    net_daily[d] += cost
    net_by_product[r.get('product') or 'Unknown'] += cost
    rg = parse_rg(r.get('instanceId') or '') or 'Unknown'
    net_by_rg[rg] += cost

print("\nDaily network totals:")
for d in sorted(net_daily.keys()):
    v = net_daily[d]
    bar = '#' * min(int(v * 2), 80)
    print(f"  {d}: INR {v:.4f} {bar}")

print("\nNetwork by product:")
for p, c in sorted(net_by_product.items(), key=lambda x: x[1], reverse=True)[:10]:
    print(f"  {p}: INR {c:.4f}")

print("\nNetwork by resource group:")
for rg, c in sorted(net_by_rg.items(), key=lambda x: x[1], reverse=True):
    print(f"  {rg}: INR {c:.4f}")

# --- RG-level daily trend ---
print("\n\n=== RG-LEVEL DAILY TREND ===")
all_rgs = set()
for d in daily_by_rg.values():
    all_rgs.update(d.keys())

for rg in sorted(all_rgs, key=lambda r: sum(daily_by_rg[d].get(r, 0) for d in all_dates), reverse=True)[:8]:
    vals = [(d, daily_by_rg[d].get(rg, 0)) for d in all_dates]
    print(f"\n[{rg}]")
    for d, v in vals:
        bar = '#' * min(int(v * 2), 80) if v > 0 else ''
        print(f"  {d}: INR {v:.4f} {bar}")

# --- Overall daily total trend ---
print("\n\n=== OVERALL DAILY TOTAL TREND ===")
daily_total = defaultdict(float)
for d in all_dates:
    daily_total[d] = sum(daily[d].values())

first_half = all_dates[:len(all_dates)//2]
second_half = all_dates[len(all_dates)//2:]
first_avg = sum(daily_total[d] for d in first_half) / max(len(first_half), 1)
second_avg = sum(daily_total[d] for d in second_half) / max(len(second_half), 1)
print(f"First-half avg: INR {first_avg:.4f}/day")
print(f"Second-half avg: INR {second_avg:.4f}/day")
print(f"Change: {((second_avg-first_avg)/first_avg*100):.2f}%")

print("\nDaily totals:")
for d in all_dates:
    v = daily_total[d]
    bar = '#' * min(int(v * 2), 80)
    print(f"  {d}: INR {v:.4f} {bar}")

# Output summary as JSON for downstream use
summary = {
    'top_anomalies': results[:8],
    'cs_daily': dict(sorted(cs_daily_total.items())),
    'net_daily': dict(sorted(net_daily.items())),
    'daily_total': dict(sorted(daily_total.items())),
    'services_all': sorted(services_all),
    'all_dates': all_dates,
    'product_totals': dict(sorted(product_totals.items(), key=lambda x: x[1], reverse=True)),
    'tag_totals': dict(sorted(tag_totals.items(), key=lambda x: x[1], reverse=True)),
    'net_by_product': dict(sorted(net_by_product.items(), key=lambda x: x[1], reverse=True)),
    'net_by_rg': dict(sorted(net_by_rg.items(), key=lambda x: x[1], reverse=True)),
}
print("\n\n=== JSON SUMMARY ===")
print(json.dumps(summary, indent=2))
