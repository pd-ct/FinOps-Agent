import json
import math
import re
import subprocess
from collections import defaultdict
from datetime import date, datetime, timedelta


SUB_ID = "7d4012c9-35b1-4dfb-8a40-1afb255e010b"  # Rocket subscription


def run_az(cmd: str):
    out = subprocess.check_output(cmd, text=True, shell=True)
    return json.loads(out)


def az_usage(start_date: str, end_date: str, top: int = 1000):
    cmd = (
        "az consumption usage list "
        f"--subscription {SUB_ID} "
        f"--start-date {start_date} --end-date {end_date} "
        f"--top {top} --output json"
    )
    return run_az(cmd)


def parse_rg(instance_id: str):
    if not instance_id:
        return None
    m = re.search(r"/resourceGroups/([^/]+)/", instance_id, flags=re.IGNORECASE)
    return m.group(1) if m else None


def safe_float(x):
    try:
        return float(x)
    except Exception:
        return 0.0


def aggregate_usage(rows):
    total = 0.0
    by_service = defaultdict(float)
    by_location = defaultdict(float)
    by_rg = defaultdict(float)
    rg_primary_resource = {}  # rg -> (cost, instanceName)

    for r in rows:
        cost = safe_float(r.get("pretaxCost"))
        if cost == 0:
            continue
        total += cost

        service = r.get("consumedService") or "Unknown"
        by_service[service] += cost

        loc = r.get("instanceLocation") or "Unknown"
        by_location[loc] += cost

        instance_id = r.get("instanceId") or ""
        rg = parse_rg(instance_id)
        if rg:
            by_rg[rg] += cost
            name = r.get("instanceName") or "(unknown)"
            prev = rg_primary_resource.get(rg)
            if prev is None or cost > prev[0]:
                rg_primary_resource[rg] = (cost, name)

    return {
        "total": total,
        "by_service": dict(by_service),
        "by_location": dict(by_location),
        "by_rg": dict(by_rg),
        "rg_primary_resource": rg_primary_resource,
    }


def build_daily_by_service(rows):
    # date -> service -> cost
    daily = defaultdict(lambda: defaultdict(float))
    for r in rows:
        cost = safe_float(r.get("pretaxCost"))
        if cost == 0:
            continue
        service = r.get("consumedService") or "Unknown"
        usage_start = r.get("usageStart")
        if not usage_start:
            continue
        d = usage_start.split("T")[0]
        daily[d][service] += cost
    return daily


def anomaly_detection(mtd_rows, prev_month_rows, trend_rows, mtd_days: int, prev_month_days: int):
    mtd_agg = aggregate_usage(mtd_rows)
    prev_agg = aggregate_usage(prev_month_rows)
    daily = build_daily_by_service(trend_rows)  # includes enough days for trend

    # Build baseline and current per service
    services = set(mtd_agg["by_service"].keys()) | set(prev_agg["by_service"].keys())
    baseline_daily = {}
    for s in services:
        baseline_daily[s] = prev_agg["by_service"].get(s, 0.0) / max(prev_month_days, 1)

    current_service_total = mtd_agg["by_service"]
    expected_mtd = {s: baseline_daily[s] * mtd_days for s in services}

    # Trend windows (last 14 days ending at end of MTD)
    end_date = datetime.strptime(MTD_END, "%Y-%m-%d").date()
    last14_start = end_date - timedelta(days=13)
    prev7_start = end_date - timedelta(days=20)
    prev7_end = end_date - timedelta(days=14)
    last7_start = end_date - timedelta(days=6)
    last7_end = end_date

    def sum_daily(s, start_d, end_d):
        total = 0.0
        d = start_d
        while d <= end_d:
            ds = d.isoformat()
            total += daily.get(ds, {}).get(s, 0.0)
            d += timedelta(days=1)
        return total

    records = []
    for s in services:
        current = current_service_total.get(s, 0.0)
        baseline = expected_mtd.get(s, 0.0)
        dollar_change = current - baseline
        pct_change = None
        if baseline > 0:
            pct_change = (current - baseline) / baseline * 100.0
        else:
            # New cost anomaly: baseline ~ 0
            pct_change = 1000.0 if current > 0 else 0.0

        impact_per_day = dollar_change / max(mtd_days, 1)

        # Trend factor: (avg last7 - avg prev7)/avg prev7
        last7_total = sum_daily(s, last7_start, last7_end)
        prev7_total = sum_daily(s, prev7_start, prev7_end)
        avg_last7 = last7_total / 7.0
        avg_prev7 = prev7_total / 7.0
        if avg_prev7 > 0:
            trend_ratio = (avg_last7 - avg_prev7) / avg_prev7
        else:
            trend_ratio = 1.0 if avg_last7 > 0 else 0.0

        # Determine anomaly type (simple heuristics)
        max_day = 0.0
        for d in daily.keys():
            if last14_start.isoformat() <= d <= end_date.isoformat():
                max_day = max(max_day, daily[d].get(s, 0.0))
        anomaly_type = "Observation"
        if baseline <= 1e-9 and current > 0:
            anomaly_type = "New Cost Anomaly"
        elif max_day > (baseline / max(mtd_days, 1)) * 2.0 and current > baseline * 1.05:
            anomaly_type = "Spike Anomaly"
        elif trend_ratio > 0.3:
            anomaly_type = "Growth Anomaly"

        records.append(
            {
                "resource_or_service": s,
                "anomaly_type": anomaly_type,
                "pct_change": pct_change,
                "dollar_change": dollar_change,
                "impact_per_day": impact_per_day,
                "baseline_mtd": baseline,
                "current": current,
                "trend_ratio": trend_ratio,
                "annualized_impact": dollar_change * (365.0 / 30.0),
            }
        )

    # Severity
    for r in records:
        pct = r["pct_change"]
        impact_day = abs(r["impact_per_day"])
        if pct > 300 or impact_day > 4000:
            sev = "🔴 CRITICAL"
        elif pct > 100 or impact_day > 2000:
            sev = "🟠 HIGH"
        elif pct > 50 or impact_day > 800:
            sev = "🟡 MEDIUM"
        else:
            sev = "🟢 LOW"
        r["severity"] = sev

    # Composite score using normalization across services
    pct_vals = [r["pct_change"] for r in records]
    imp_vals = [r["dollar_change"] for r in records]
    trend_vals = [r["trend_ratio"] for r in records]

    def norm(vals, x):
        vmin = min(vals)
        vmax = max(vals)
        if abs(vmax - vmin) < 1e-9:
            return 0.0
        return (x - vmin) / (vmax - vmin)

    for r in records:
        r["composite_score"] = (
            0.4 * norm(pct_vals, r["pct_change"]) +
            0.4 * norm(imp_vals, r["dollar_change"]) +
            0.2 * norm(trend_vals, r["trend_ratio"])
        )

    records.sort(key=lambda x: x["composite_score"], reverse=True)
    return records[:5]


def tag_compliance_sample(sample_rows):
    total = len(sample_rows)
    if total == 0:
        return {"tag_compliance_pct": 0.0, "untagged": 0, "tagged": 0}
    tagged = 0
    untagged = 0
    for r in sample_rows:
        tags = r.get("tags")
        if tags is None or tags == {}:
            untagged += 1
        else:
            tagged += 1
    return {
        "tag_compliance_pct": (tagged / total) * 100.0,
        "untagged": untagged,
        "tagged": tagged,
        "sample_total": total,
    }


def main():
    global MTD_END
    MTD_START = "2026-04-01"
    MTD_END = "2026-04-17"
    PREV_START = "2026-03-01"
    PREV_END = "2026-03-31"

    mtd_days = (datetime.strptime(MTD_END, "%Y-%m-%d").date() - datetime.strptime(MTD_START, "%Y-%m-%d").date()).days + 1
    prev_days = (datetime.strptime(PREV_END, "%Y-%m-%d").date() - datetime.strptime(PREV_START, "%Y-%m-%d").date()).days + 1

    mtd_rows = az_usage(MTD_START, MTD_END)
    prev_rows = az_usage(PREV_START, PREV_END)

    mtd_agg = aggregate_usage(mtd_rows)
    prev_agg = aggregate_usage(prev_rows)

    daily_avg_mtd = mtd_agg["total"] / max(mtd_days, 1)
    projected_eom = daily_avg_mtd * 30  # April has 30 days

    mom_change_pct = ((mtd_agg["total"] - prev_agg["total"]) / prev_agg["total"] * 100.0) if prev_agg["total"] > 0 else 0.0

    # Service/Location/RG tables
    def status_from_share(share):
        if share >= 20:
            return "🔴 High"
        if share >= 8:
            return "🟡 Medium"
        return "🟢 Low"

    services = sorted(mtd_agg["by_service"].items(), key=lambda x: x[1], reverse=True)
    service_rows = []
    for s, c in services:
        share = (c / mtd_agg["total"]) * 100.0 if mtd_agg["total"] > 0 else 0
        service_rows.append({"service": s, "cost": c, "pct": share, "status": status_from_share(share)})

    location_rows = []
    for loc, c in sorted(mtd_agg["by_location"].items(), key=lambda x: x[1], reverse=True):
        share = (c / mtd_agg["total"]) * 100.0 if mtd_agg["total"] > 0 else 0
        location_rows.append({"region": loc, "cost": c, "pct": share})

    rg_rows = []
    for rg, c in sorted(mtd_agg["by_rg"].items(), key=lambda x: x[1], reverse=True):
        primary = mtd_agg["rg_primary_resource"].get(rg, (0, "(unknown)") )[1]
        rg_rows.append({"resource_group": rg, "cost": c, "primary_resource": primary})

    # Anomaly radar
    # Trend rows: fetch enough history to cover last 21 days
    trend_start = (datetime.strptime(MTD_START, "%Y-%m-%d").date() - timedelta(days=35)).isoformat()
    trend_rows = az_usage(trend_start, MTD_END)
    top_anoms = anomaly_detection(mtd_rows, prev_rows, trend_rows, mtd_days=mtd_days, prev_month_days=prev_days)

    # Idle resources cost chain (30d): unattached disks + unattached public IPs
    idle_start = (datetime.strptime(MTD_END, "%Y-%m-%d").date() - timedelta(days=30)).isoformat()
    idle_end = MTD_END
    idle_rows = az_usage(idle_start, idle_end)

    disks = run_az(
        "az disk list --subscription "
        f"{SUB_ID} --query \"[?managedBy==null].{{name:name,rg:resourceGroup,location:location,sku:sku.name}}\" -o json"
    )
    public_ips = run_az(
        "az network public-ip list --subscription "
        f"{SUB_ID} --query \"[?ipConfiguration==null].{{name:name,rg:resourceGroup,location:location,sku:sku.name,ip:ipAddress}}\" -o json"
    )

    idle_names = {d.get('name') for d in disks if d.get('name')} | {p.get('name') for p in public_ips if p.get('name')}
    idle_costs = defaultdict(float)
    for r in idle_rows:
        name = r.get('instanceName')
        if name in idle_names:
            idle_costs[name] += safe_float(r.get('pretaxCost'))

    idle_table = []
    for d in disks:
        nm = d.get('name')
        waste = idle_costs.get(nm, 0.0)
        idle_table.append({
            'resource': nm,
            'type': 'Managed Disk (unattached)',
            'status': '🟡 Idle',
            'monthly_waste': waste,
            'action': 'Delete disk or re-attach to a VM if still required'
        })
    for p in public_ips:
        nm = p.get('name')
        waste = idle_costs.get(nm, 0.0)
        idle_table.append({
            'resource': nm,
            'type': 'Public IP (unattached)',
            'status': '🟡 Idle',
            'monthly_waste': waste,
            'action': 'Remove public IP or associate it with a NIC/Load Balancer'
        })
    total_idle_waste = sum(r['monthly_waste'] for r in idle_table)

    # Rightsizing/Optimization: use Azure Advisor cost recommendations
    advisors = run_az(
        "az advisor recommendation list --subscription "
        f"{SUB_ID} --category Cost -o json"
    )
    # Map to quick wins
    quick_wins = []
    for rec in advisors:
        val = rec.get('extendedProperties', {})
        impacted = rec.get('resourceMetadata', {}).get('resourceId') or rec.get('impactedValue') or rec.get('id')
        quick_wins.append({
            'action': rec.get('shortDescription', {}).get('solution') or rec.get('shortDescription', {}).get('problem'),
            'priority': rec.get('impact', 'Medium'),
            'est_monthly_savings': None,
            'effort': 'TBD',
            'affected_resources': impacted
        })

    # Governance scorecard (sample)
    sample = run_az(
        "az resource list --subscription "
        f"{SUB_ID} -o json --query \"[0:500].{{id:id,tags:tags,type:type,name:name,rg:resourceGroup,loc:location}}\""
    )
    tag_stats = tag_compliance_sample(sample)

    # Resource inventory summary (sample-based)
    type_counts = defaultdict(int)
    top_resources = []
    for r in sample:
        type_counts[r.get("type") or "(unknown)"] += 1
    # Pick top 10 resources by cost proxy: prefer those with names that appear in RG breakdown primary resources
    rg_primary_names = {v[1] for v in mtd_agg["rg_primary_resource"].values()}
    scored = []
    for r in sample:
        nm = r.get("name")
        score = 1 if nm in rg_primary_names else 0
        if score:
            scored.append(r)
    top_resources = scored[:10] if scored else sample[:10]

    report = {
        "subscription": {"id": SUB_ID},
        "currency": (mtd_rows[0].get('currency') if mtd_rows else 'INR'),
        "periods": {
            "mtd": {"start": MTD_START, "end": MTD_END, "days": mtd_days},
            "prev_month": {"start": PREV_START, "end": PREV_END, "days": prev_days},
        },
        "cost_overview": {
            "mtd_total": mtd_agg['total'],
            "prev_total": prev_agg['total'],
            "daily_avg_mtd": daily_avg_mtd,
            "daily_avg_prev": prev_agg['total'] / max(prev_days, 1),
            "projected_eom": projected_eom,
            "mom_change_pct": mom_change_pct,
        },
        "service_breakdown": service_rows,
        "location_breakdown": location_rows,
        "rg_breakdown": rg_rows,
        "anomaly_radar_top5": top_anoms,
        "idle_resources": idle_table,
        "total_idle_waste": total_idle_waste,
        "quick_wins_from_advisor": quick_wins,
        "governance": {
            "tag_compliance_pct": tag_stats['tag_compliance_pct'],
            "untagged_count": tag_stats['untagged'],
            "tagged_count": tag_stats['tagged'],
            "sample_total": tag_stats['sample_total'],
            "budget_count": 0,
            "policy_compliance": None,
            "naming_convention": None,
        },
        "resource_inventory_sample": {
            "sample_total_resources": tag_stats['sample_total'],
            "type_counts": dict(sorted(type_counts.items(), key=lambda x: x[1], reverse=True)[:15]),
            "top_resources_sample": [
                {
                    "name": r.get("name"),
                    "type": r.get("type"),
                    "resource_group": r.get("rg"),
                    "location": r.get("loc"),
                    "tags_present": (r.get("tags") is not None and r.get("tags") != {})
                }
                for r in top_resources
            ],
        },
    }

    print(json.dumps(report))


if __name__ == "__main__":
    main()
