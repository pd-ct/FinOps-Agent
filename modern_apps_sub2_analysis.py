import json, math, re, subprocess
from collections import defaultdict
from datetime import datetime, timedelta

SUB_ID = "0287f2ad-7146-4351-87ee-e70ef6b49dd8"
CUR_START = "2026-04-10"   # Last week start
CUR_END   = "2026-04-17"   # Last week end (yesterday)
PRE_START = "2026-04-03"   # Previous week start
PRE_END   = "2026-04-10"   # Previous week end
FULL_START= "2026-03-10"   # Extended window for trend

def run_az(cmd):
    out = subprocess.check_output(cmd, text=True, shell=True)
    return json.loads(out)

def safe_float(x):
    try: return float(x)
    except: return 0.0

def parse_rg(instance_id):
    if not instance_id: return None
    m = re.search(r"/resourceGroups/([^/]+)/", instance_id, flags=re.IGNORECASE)
    return m.group(1) if m else None

def az_usage(start_date, end_date, top=1000):
    cmd = (f"az consumption usage list --subscription {SUB_ID} "
           f"--start-date {start_date} --end-date {end_date} --top {top} --output json")
    return run_az(cmd)

def svc_avg(data, svc, dates):
    vals = []
    for r in data:
        d = r.get('usageStart','')
        if d[:10] in dates and r.get('consumedService') == svc:
            vals.append(safe_float(r.get('pretaxCost')))
    return sum(vals), len(vals)

def date_range(s, e):
    d = datetime.strptime(s, "%Y-%m-%d").date()
    end = datetime.strptime(e, "%Y-%m-%d").date()
    out = []
    while d <= end:
        out.append(d.isoformat())
        d += timedelta(days=1)
    return out

# Load all data
cur_data = az_usage(CUR_START, CUR_END)
pre_data = az_usage(PRE_START, PRE_END)
full_data = az_usage(FULL_START, CUR_END)

print(f"Rows: cur={len(cur_data)}, pre={len(pre_data)}, full={len(full_data)}")

# Date ranges
cur_dates = set(date_range(CUR_START, CUR_END))
pre_dates  = set(date_range(PRE_START, PRE_END))
all_dates  = sorted(set(r.get('usageStart','')[:10] for r in full_data))

cur_day_count = len(cur_dates)
pre_day_count = len(pre_dates)

print(f"CUR dates: {sorted(cur_dates)}")
print(f"PRE dates: {sorted(pre_dates)}")
print(f"ALL dates: {all_dates[0]} to {all_dates[-1]} ({len(all_dates)} days)")

# Build daily tables
# date -> service -> cost
daily = defaultdict(lambda: defaultdict(float))
daily_by_rg = defaultdict(lambda: defaultdict(float))
daily_by_product = defaultdict(lambda: defaultdict(float))
daily_total = defaultdict(float)
by_rg_total = defaultdict(float)
by_svc_total_cur = defaultdict(float)
by_svc_total_pre = defaultdict(float)
by_loc = defaultdict(float)
rg_primary = {}
product_totals = defaultdict(float)
tag_totals = defaultdict(float)
tag_svc = defaultdict(lambda: defaultdict(float))

for r in full_data:
    cost = safe_float(r.get('pretaxCost'))
    if cost == 0: continue
    d = r.get('usageStart','')
    if not d: continue
    d = d[:10]
    svc = r.get('consumedService') or 'Unknown'
    prod = r.get('product') or r.get('instanceName') or 'Unknown'
    rg = parse_rg(r.get('instanceId') or '') or 'Unknown'
    loc = r.get('instanceLocation') or 'Unknown'
    tags = r.get('tags') or {}

    daily[d][svc] += cost
    daily_total[d] += cost
    daily_by_rg[d][rg] += cost
    daily_by_product[d][prod] += cost
    by_svc_total_cur[svc] += cost if d in cur_dates else 0
    by_svc_total_pre[svc] += cost if d in pre_dates else 0
    by_loc[loc] += cost if d in cur_dates else 0
    by_rg_total[rg] += cost if d in cur_dates else 0
    product_totals[prod] += cost
    for tk, tv in tags.items():
        tag_totals[f"{tk}={tv}"] += cost
        tag_svc[f"{tk}={tv}"][svc] += cost

    nm = r.get('instanceName') or '(unknown)'
    prev = rg_primary.get(rg)
    if prev is None or cost > prev[0]:
        rg_primary[rg] = (cost, nm)

# Cur/pre totals
cur_total = sum(daily_total[d] for d in cur_dates)
pre_total = sum(daily_total[d] for d in pre_dates)
mom_pct = ((cur_total - pre_total) / pre_total * 100) if pre_total > 0 else 0
cur_daily_avg = cur_total / max(cur_day_count, 1)
pre_daily_avg = pre_total / max(pre_day_count, 1)
projected = cur_daily_avg * 7  # weekly projection

print(f"\n=== COST OVERVIEW ===")
print(f"Current week total:  INR {cur_total:.4f}")
print(f"Previous week total:  INR {pre_total:.4f}")
print(f"WoW change:           {mom_pct:.2f}%")
print(f"Cur daily avg:        INR {cur_daily_avg:.4f}")
print(f"Pre daily avg:        INR {pre_daily_avg:.4f}")
print(f"Projected 7-day end:  INR {projected:.4f}")

# Service breakdown
print(f"\n=== SERVICE BREAKDOWN (Current Week) ===")
services = sorted(by_svc_total_cur.items(), key=lambda x: x[1], reverse=True)
cur_svc_list = {s for s,_ in services}
pre_svc_list = set(by_svc_total_pre.keys())
all_svcs = cur_svc_list | pre_svc_list

for svc, c in services:
    pre_c = by_svc_total_pre.get(svc, 0)
    pct = (c / cur_total * 100) if cur_total > 0 else 0
    change = ((c - pre_c) / pre_c * 100) if pre_c > 0 else (100 if c > 0 else 0)
    status = "HIGH" if pct >= 20 else ("MED" if pct >= 8 else "LOW")
    print(f"  [{status}] {svc}: INR {c:.4f} ({pct:.1f}%) | WoW: {change:+.1f}%")

# Location breakdown
print(f"\n=== LOCATION BREAKDOWN (Current Week) ===")
for loc, c in sorted(by_loc.items(), key=lambda x: x[1], reverse=True):
    pct = (c / cur_total * 100) if cur_total > 0 else 0
    print(f"  {loc}: INR {c:.4f} ({pct:.1f}%)")

# RG breakdown
print(f"\n=== RG BREAKDOWN (Current Week, top 15) ===")
rg_sorted = sorted(by_rg_total.items(), key=lambda x: x[1], reverse=True)[:15]
for rg, c in rg_sorted:
    primary = rg_primary.get(rg, (0, '(unknown)'))[1]
    pct = (c / cur_total * 100) if cur_total > 0 else 0
    print(f"  {rg}: INR {c:.4f} ({pct:.1f}%) | Primary: {primary}")

# Daily trend
print(f"\n=== DAILY TOTALS (all available dates) ===")
for d in all_dates:
    v = daily_total.get(d, 0)
    bar = '#' * min(int(v / max(daily_total.values()) * 40 + 1), 40) if v > 0 else ''
    mark = ' <-- CUR WEEK' if d in cur_dates else (' <-- PRE WEEK' if d in pre_dates else '')
    print(f"  {d}: INR {v:.4f} {bar}{mark}")

# Per-service daily trend (top 5 services in current week)
top5_svcs = [s for s,_ in services[:5]]
print(f"\n=== DAILY TREND BY TOP SERVICE ===")
for svc in top5_svcs:
    vals = [(d, daily[d].get(svc, 0)) for d in all_dates]
    print(f"\n[{svc}]")
    for d, v in vals:
        bar = '#' * min(int(v / max((daily[d].get(svc,0) for d in all_dates), default=1) * 20 + 1), 20) if v > 0 else ''
        print(f"  {d}: INR {v:.4f} {bar}")

# Product breakdown
print(f"\n=== PRODUCT BREAKDOWN (current week, top 15) ===")
product_cur = defaultdict(float)
for r in full_data:
    d = r.get('usageStart','')[:10]
    if d in cur_dates:
        product_cur[r.get('product') or r.get('instanceName') or 'Unknown'] += safe_float(r.get('pretaxCost'))
for p, c in sorted(product_cur.items(), key=lambda x: x[1], reverse=True)[:15]:
    pct = (c / cur_total * 100) if cur_total > 0 else 0
    print(f"  {p}: INR {c:.4f} ({pct:.1f}%)")

# Tag breakdown
print(f"\n=== TAG BREAKDOWN ===")
for t, c in sorted(tag_totals.items(), key=lambda x: x[1], reverse=True)[:15]:
    pct = (c / cur_total * 100) if cur_total > 0 else 0
    print(f"  {t}: INR {c:.4f} ({pct:.1f}%)")
    # Show service split
    for svc, sc in sorted(tag_svc[t].items(), key=lambda x: x[1], reverse=True)[:3]:
        print(f"    -> {svc}: INR {sc:.4f}")

# Anomaly detection
print(f"\n=== ANOMALY DETECTION ===")
# Compare last 7 days vs prev 7 days per service
all_svcs = set(by_svc_total_cur.keys()) | set(by_svc_total_pre.keys())
anomalies = []
for svc in all_svcs:
    cur = by_svc_total_cur.get(svc, 0)
    pre = by_svc_total_pre.get(svc, 0)
    cur_avg = cur / max(cur_day_count, 1)
    pre_avg = pre / max(pre_day_count, 1)
    pct_change = ((cur_avg - pre_avg) / pre_avg * 100) if pre_avg > 1e-9 else (1000 if cur_avg > 0 else 0)
    dollar_impact = cur - pre
    impact_day = dollar_impact / max(cur_day_count, 1)

    if pre_avg <= 1e-9 and cur_avg > 0:
        anom_type = "New Cost"
    elif pre_avg > 0 and pct_change > 50:
        anom_type = "Spike/Growth"
    elif pre_avg > 0 and pct_change < -50:
        anom_type = "Decline"
    else:
        anom_type = "Stable"

    if abs(pct_change) > 30 or abs(impact_day) > 500:
        anomalies.append({
            'service': svc, 'cur': cur, 'pre': pre,
            'cur_avg': cur_avg, 'pre_avg': pre_avg,
            'pct_change': pct_change, 'dollar_impact': dollar_impact,
            'impact_day': impact_day, 'anom_type': anom_type
        })

anomalies.sort(key=lambda x: abs(x['pct_change']), reverse=True)
for a in anomalies:
    print(f"  [{a['anom_type']}] {a['service']}: cur=INR {a['cur']:.2f} pre=INR {a['pre']:.2f} | {a['pct_change']:+.1f}% | INR {a['impact_day']:.2f}/day")

# Resource inventory sample
print(f"\n=== RESOURCE INVENTORY SAMPLE ===")
sample = run_az(f"az resource list --subscription {SUB_ID} -o json --query \"[0:500].{{id:id,tags:tags,type:type,name:name,rg:resourceGroup,loc:location}}\"")
total_res = len(sample)
type_counts = defaultdict(int)
tagged = 0; untagged = 0
for r in sample:
    type_counts[r.get('type') or '(unknown)'] += 1
    t = r.get('tags')
    if t is None or t == {}: untagged += 1
    else: tagged += 1
tag_pct = (tagged / max(total_res, 1)) * 100
print(f"Total resources in sample: {total_res}")
print(f"Tagged: {tagged} ({tag_pct:.1f}%), Untagged: {untagged} ({100-tag_pct:.1f}%)")
print(f"\nTop resource types:")
for t, c in sorted(type_counts.items(), key=lambda x: x[1], reverse=True)[:15]:
    print(f"  {t}: {c}")

# Idle resources (from prior API calls - already have data)
# Advisor cost recommendations - already fetched
advisors = run_az(f"az advisor recommendation list --subscription {SUB_ID} --category Cost -o json")
print(f"\n=== AZURE ADVISOR COST RECOMMENDATIONS ===")
for rec in advisors:
    val = rec.get('extendedProperties', {})
    impact = rec.get('impact')
    problem = rec.get('shortDescription', {}).get('problem', '')
    sol = rec.get('shortDescription', {}).get('solution', '')
    rg = rec.get('resourceGroup', '')
    name = rec.get('impactedValue', '')
    print(f"  [{impact}] {problem}")
    print(f"    -> Solution: {sol}")
    print(f"    -> Resource: {name} (RG: {rg})")
    if val:
        for k, v in val.items():
            print(f"    -> {k}: {v}")
    print()

# Summary JSON
summary = {
    'subscription': SUB_ID,
    'currency': 'INR',
    'periods': {
        'current_week': {'start': CUR_START, 'end': CUR_END, 'days': cur_day_count},
        'prev_week': {'start': PRE_START, 'end': PRE_END, 'days': pre_day_count},
    },
    'cost_overview': {
        'cur_total': cur_total, 'pre_total': pre_total,
        'wow_pct': mom_pct, 'cur_daily_avg': cur_daily_avg,
        'pre_daily_avg': pre_daily_avg, 'projected_week': projected
    },
    'service_breakdown_cur': dict(services),
    'location_breakdown': dict(sorted(by_loc.items(), key=lambda x: x[1], reverse=True)),
    'rg_breakdown': [(rg, c, rg_primary.get(rg,(0,''))[1]) for rg,c in rg_sorted],
    'anomalies': anomalies,
    'tagged_pct': tag_pct,
    'untagged': untagged,
    'tagged': tagged,
    'resource_count': total_res,
}
print("\n=== JSON SUMMARY ===")
print(json.dumps(summary, indent=2))
