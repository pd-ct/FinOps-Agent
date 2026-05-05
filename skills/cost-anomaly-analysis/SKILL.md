---
name: cost-anomaly-analysis
description: >-
  Deep-dive skill for investigating cost anomalies, spikes, and unusual spending
  patterns. Uses dual-axis scoring (% change + $ impact) and trend analysis to
  surface both high-dollar spikes and low-dollar suspicious growth patterns.
---

# Cost Anomaly Deep-Dive Analysis

When the user requests a detailed anomaly investigation, follow this structured methodology.

---

## Step 1: Collect Per-Service Daily Cost Data

### Azure
```powershell
# Get daily costs by service for the last 30 days
$token = az account get-access-token --query accessToken -o tsv
$subId = "<subscription-id>"
$headers = @{"Authorization"="Bearer $token"}
$startDate = (Get-Date).AddDays(-30).ToString("yyyy-MM-dd")
$endDate = (Get-Date).ToString("yyyy-MM-dd")

$body = @"
{
  "type": "ActualCost",
  "timeframe": "Custom",
  "timePeriod": { "from": "$startDate", "to": "$endDate" },
  "dataset": {
    "granularity": "Daily",
    "aggregation": { "totalCost": { "name": "Cost", "function": "Sum" } },
    "grouping": [
      { "type": "Dimension", "name": "ServiceName" },
      { "type": "Dimension", "name": "ResourceGroup" }
    ]
  }
}
"@

$url = "https://management.azure.com/subscriptions/$subId/providers/Microsoft.CostManagement/query?api-version=2023-03-01"
$response = Invoke-RestMethod -Uri $url -Headers $headers -Method Post -Body $body -ContentType "application/json"
$response.properties.rows | ForEach-Object { Write-Output $_ }
```

### AWS
```bash
# Get daily costs by service for the last 30 days
aws ce get-cost-and-usage \
  --time-period Start=$(date -d '30 days ago' +%Y-%m-%d),End=$(date +%Y-%m-%d) \
  --granularity DAILY \
  --metrics BlendedCost UnblendedCost \
  --group-by Type=DIMENSION,Key=SERVICE
```

### GCP
```bash
# Query BigQuery billing export for daily costs
bq query --use_legacy_sql=false '
SELECT
  DATE(usage_start_time) as date,
  service.description as service,
  SUM(cost) as daily_cost
FROM `project.dataset.gcp_billing_export`
WHERE usage_start_time >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 30 DAY)
GROUP BY date, service
ORDER BY date, daily_cost DESC
'
```

---

## Step 2: Compute Baselines Per Service

For EACH service/resource that has cost data:

1. **Calculate the 30-day average** (or available period average)
2. **Calculate the 7-day rolling average** for the most recent week
3. **Calculate the standard deviation** over the baseline period
4. **Identify the "normal range"**: baseline ± 1.5 standard deviations

Store these as reference for scoring.

---

## Step 3: Score Every Service Using Dual-Axis System

For EACH service, compute:

### Axis 1: Percentage Change
```
% Change = ((Current Period Average - Baseline Average) / Baseline Average) × 100
```

If baseline is zero or near-zero and current has cost → flag as "New Cost Anomaly" with CRITICAL severity.

### Axis 2: Dollar Impact
```
$ Impact = Current Period Average - Baseline Average (per day)
```

### Axis 3: Trend Factor
```
Trend = Slope of daily cost regression line over the period
- Positive slope > 0.05 × baseline → "Growing"
- Negative slope → "Declining"
- Near-zero slope → "Stable"
```

Calculate the simplified trend by comparing:
- Average of first half of period vs average of second half
- If second half > first half by >20% → classify as "Growth Trend"

### Composite Score
```
Composite = (0.4 × normalize(% Change)) + (0.4 × normalize($ Impact)) + (0.2 × Trend Factor)

Where normalize(x) = x / max(all_values_of_x) to bring to 0-1 scale
```

---

## Step 4: Classify Anomalies

| Level | Criteria | Action |
|-------|----------|--------|
| 🔴 CRITICAL | >300% growth OR >$50/₹4,000/day impact OR new service with >$10/₹800/day | Investigate immediately |
| 🟠 HIGH | >100% growth OR >$25/₹2,000/day impact | Investigate this week |
| 🟡 MEDIUM | >50% growth OR >$10/₹800/day impact | Monitor closely |
| 🟢 LOW | <50% growth AND <$10/₹800/day impact | No action needed |

---

## Step 5: Determine Anomaly Type

For each flagged anomaly, classify its type:

| Type | Pattern | Likely Causes |
|------|---------|---------------|
| **Spike** | One-time sharp increase that returns to normal | Batch job, one-time migration, accidental test, DDoS |
| **Growth Trend** | Steady daily/weekly increase | New feature adoption, data accumulation, scaling events |
| **Pattern (Recurring)** | Spikes on specific days/times | Cron jobs, weekly batch processing, end-of-month reporting |
| **New Cost** | Service was $0, now has charges | New resource deployed, service activated, feature enabled |
| **Silent Grower** | No daily anomaly but weekly/monthly total is up | Gradual configuration drift, slow data growth, creeping usage |

---

## Step 6: Generate Root Cause Hypotheses

For EACH anomaly, provide 2-3 hypotheses based on its type and the specific service:

**Compute spikes:** Autoscaling event, runaway process, new deployment, performance testing
**Storage growth:** Log accumulation, backup size increase, uncompressed data, snapshot proliferation
**Network spikes:** Data transfer between regions, DDoS, content delivery, API gateway traffic
**AI/ML spikes:** Token usage surge, model training, batch inference, API key compromise
**Database spikes:** Query volume increase, storage growth, backup frequency, replication

---

## Step 7: Generate Investigation Commands

For each anomaly, provide cloud-specific investigation commands:

### Azure
```powershell
# Check resource activity log
az monitor activity-log list --resource-group <RG> --start-time <date> --query "[].{Time:eventTimestamp, Op:operationName.value, Status:status.value}"

# Check metrics for a specific resource
az monitor metrics list --resource <resource-id> --metric-names <metric> --start-time <date> --interval PT1H

# Check Azure Advisor recommendations
az advisor recommendation list --query "[?impact=='High']"
```

### AWS
```bash
# Check CloudTrail for resource changes
aws cloudtrail lookup-events --start-time <date> --lookup-attributes AttributeKey=ResourceType,AttributeValue=<type>

# Check CloudWatch metrics
aws cloudwatch get-metric-statistics --namespace <ns> --metric-name <metric> --start-time <date> --end-time <date> --period 3600 --statistics Average

# Check Trusted Advisor
aws support describe-trusted-advisor-checks --language en
```

### GCP
```bash
# Check audit logs
gcloud logging read 'resource.type="<type>" AND timestamp>="<date>"' --limit 50

# Check monitoring metrics
gcloud monitoring time-series list --filter='metric.type="<metric>"' --interval-start-time=<date>

# Check Recommender
gcloud recommender recommendations list --recommender=<recommender-id> --location=<location>
```

---

## Step 8: Output Format

### Anomaly Deep-Dive Report Structure

```markdown
# Cost Anomaly Deep-Dive Report
## [Cloud Provider] — [Account/Subscription Name]
## Analysis Period: [Date Range]

### 🎯 Anomaly Score Summary
| # | Service | Type | % Change | Daily $ Impact | Composite Score | Severity |
|---|---------|------|----------|---------------|----------------|----------|
(Sorted by composite score, highest first)

### 🔍 Detailed Analysis

#### Anomaly #1: [Service Name]
**Severity:** 🔴 CRITICAL
**Type:** [Spike / Growth / Pattern / New Cost / Silent Grower]
**Metrics:**
| Metric | Value |
| Baseline (30d avg) | $X/day |
| Current (7d avg) | $Y/day |
| % Change | +Z% |
| Annualized Impact | $W |

**What happened:**
[Narrative explanation of the anomaly pattern]

**Root Cause Hypotheses:**
1. [Hypothesis 1 with reasoning]
2. [Hypothesis 2 with reasoning]
3. [Hypothesis 3 with reasoning]

**Investigation Steps:**
[Cloud-specific commands to investigate]

**Recommended Action:**
[Specific action to take, with expected outcome]

(Repeat for each anomaly)

### 📊 Services with Normal Activity
| Service | Baseline | Current | Change | Status |
(Show that these were checked and are fine)

### 💰 Total Anomalous Spend
| Metric | Value |
| Total daily excess cost | $X |
| Monthly projection if unresolved | $Y |
| Annualized impact | $Z |
```

---

## Key Principle

**NEVER rank anomalies by dollar value alone.** A $5 resource that jumped 400% is MORE anomalous than a $500 resource that stayed flat. Both types of anomalies serve different purposes:
- High-% anomalies catch: security issues, misconfigurations, leaks, unauthorized access
- High-$ anomalies catch: runaway costs, scaling events, expensive mistakes
- The composite score ensures BOTH are surfaced appropriately.
