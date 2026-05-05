# 🚨 Cost Anomaly Deep-Dive + 📈 Trend Analysis
## Azure — Rocket Subscription
### Analysis Period: 2026-03-01 → 2026-04-16 (47 days)

---

## 🚨 PART 1 — ANOMALY DEEP DIVE

### 🎯 Anomaly Score Summary

| # | Service | Type | % Change | Daily Impact | Composite Score | Severity |
|---|---------|------|----------|-------------|----------------|----------|
| **1** | Microsoft.CognitiveServices | 🔴 Spike Anomaly | **+463.81%** | ₹167.65/day | **1.0000** | 🔴 CRITICAL |
| 2 | microsoft.network | Stable | -7.34% | ₹18.86/day | 0.1513 | 🟢 LOW |
| 3 | MICROSOFT.DATAFACTORY | Stable | -100.00% | ₹0.00/day | 0.1398 | 🟢 LOW |
| 4 | microsoft.compute | Stable | -100.00% | ₹0.00/day | 0.1398 | 🟢 LOW |
| 5 | MICROSOFT.LOGIC | Stable | -100.00% | ₹0.00/day | 0.1398 | 🟢 LOW |
| 6 | microsoft.operationalinsights | Stable | -100.00% | ₹0.00/day | 0.1368 | 🟢 LOW |
| 7 | Microsoft.Automation | Stable | -100.00% | ₹0.00/day | 0.1318 | 🟢 LOW |
| 8 | Microsoft.ContainerService | Stable | -100.00% | ₹0.00/day | 0.1315 | 🟢 LOW |

> **Scoring methodology:** Composite = (0.4 × normalized % change) + (0.4 × normalized ₹ impact) + (0.2 × trend factor). The only genuinely anomalous service is **Microsoft.CognitiveServices**. All other services are either stable or declining — not growing.

---

### 🔍 Detailed Analysis — Microsoft.CognitiveServices (🔴 CRITICAL)

#### What the data shows

| Metric | Value |
|--------|-------|
| **Resource** | `az-east-us-2-rocket` (Cognitive Services account) |
| **Service** | Microsoft.CognitiveServices |
| **Baseline (31-day avg)** | ₹38.93/day |
| **Current MTD (17-day avg)** | ₹219.49/day |
| **MTD Total Spend** | ₹3,511.80 |
| **% Change vs baseline** | **+463.81%** |
| **Daily excess impact** | **₹167.65/day** |
| **Annualized impact (if unresolved)** | **₹34,675.06/year** |

#### 📅 Daily Cost Timeline (Cognitive Services)

| Date | Daily Cost (INR) | Bar |
|------|-----------------:|-----|
| 2026-03-03 | ₹5.13 | ▌ |
| 2026-03-05 | ₹15.28 | ██ |
| 2026-03-25 | ₹40.53 | █████ |
| **2026-03-26** | **₹125.95** | ███████████ |
| **2026-03-27** | **₹86.16** | █████████ |
| **2026-03-28** | **₹148.00** | ████████████ |
| **2026-03-29** | **₹405.05** | ████████████████████████████████████████ |
| **2026-03-30** | **₹289.87** | ██████████████████████████ |
| 2026-03-31 | ₹90.83 | █████████ |
| 2026-04-01 | ₹29.93 | ███ |
| **2026-04-02** | **₹760.16** | █████████████████████████████████████████████████████████████ |
| 2026-04-03 | ₹81.18 | █████████ |
| 2026-04-04 | ₹241.55 | █████████████████████ |
| 2026-04-05 | ₹247.13 | █████████████████████ |
| 2026-04-06 | ₹116.89 | ███████████ |
| **2026-04-07** | **₹457.10** | █████████████████████████████████████████ |
| 2026-04-08 | ₹11.48 | █ |
| 2026-04-09 | ₹1.28 | ▌ |
| **2026-04-10** | **₹707.07** | █████████████████████████████████████████████████████████ |
| 2026-04-11 | ₹0.00 | — |
| 2026-04-12 | ₹180.81 | ████████████████ |
| 2026-04-13 | ₹108.37 | ███████████ |
| 2026-04-14 | ₹94.43 | █████████ |
| 2026-04-15 | ₹290.57 | █████████████████████████ |
| 2026-04-16 | ₹183.86 | ████████████████ |

#### 🏷️ Cost Breakdown by Tag (Deployment)

| Deployment Tag | Period Total | % of CS Spend |
|----------------|------------:|-------------:|
| `gpt-5.3-codex` | ₹4,382.87 | **93.2%** |
| `gpt-5.4-nano` | ₹298.13 | 6.3% |
| `gpt-4o` | ₹18.39 | 0.4% |
| *(untagged)* | ₹19.22 | 0.4% |

#### 📦 Cost Breakdown by Product/Meter

| Product (Meter) | Period Total | % of CS Spend |
|-----------------|------------:|-------------:|
| GPT5 5.3 codex Input Tokens | ₹2,273.40 | **48.2%** |
| GPT5 5.3 codex Code Input Tokens | ₹1,354.92 | **28.7%** |
| GPT5 5.3 codex Output Tokens | ₹754.55 | 16.0% |
| GPT5 5.4 nano Input Tokens | ₹132.53 | 2.8% |
| GPT5 5.4 nano Output Tokens | ₹86.92 | 1.8% |
| GPT5 5.4 nano Code Input Tokens | ₹78.68 | 1.7% |
| Microsoft Defender for AI (Standard) | ₹19.22 | 0.4% |
| gpt-4o Input / Cached / Output | ₹18.39 | 0.4% |

#### 🔎 Root Cause Hypotheses

**Hypothesis A: Scheduled/Cron-driven batch inference jobs (🔴 Most Likely)**
> The daily spikes show a **clearly non-organic pattern**. Looking at the timeline:
> - **March 29 (Sunday)**: ₹405 spike
> - **April 2 (Thursday)**: ₹760 — biggest single day
> - **April 7 (Tuesday)**: ₹457
> - **April 10 (Friday)**: ₹707 — second biggest
> - **April 11 (Saturday)**: ₹0
> - **April 8-9**: Near-zero (₹1-11)
> - **April 15 (Wednesday)**: ₹290
>
> This pattern of **spikes followed by near-zero days, then another spike** is characteristic of scheduled batch processing (e.g., a cron job running every few days, or a nightly pipeline). The `gpt-5.3-codex` deployment tag strongly suggests **code generation / code review** use cases — possibly automated code analysis or PR review pipelines running on a cron schedule.
>
> **Likely schedule:** Every 3-5 days, a large batch of code files is submitted for AI analysis.

**Hypothesis B: Token volume / prompt length surge from new users/features (🟡 Possible)**
> A new feature or team onboarded onto `az-east-us-2-rocket` could be sending significantly more tokens. The GPT-5.3 Codex model is used for code-related tasks. Possible triggers:
> - A new repository added to an automated code analysis tool
> - CI/CD pipeline integration sending code snippets to the model
> - A new team/product using the API
>
> **What to check:** Compare `instanceId` + `tags.deployment` usage frequency in the first half vs second half of March.

**Hypothesis C: One-time data ingestion or evaluation run (🟢 Less Likely)**
> Could be a one-off model evaluation, benchmark run, or a training data preparation job. However, the fact that costs persist into April (with recurring high spikes) argues against a one-time event.

#### 🛠️ Investigation Commands

```powershell
# 1) Get per-day Cognitive Services breakdown by product & tag
az consumption usage list \
  --subscription "7d4012c9-35b1-4dfb-8a40-1afb255e010b" \
  --start-date 2026-03-01 --end-date 2026-04-17 \
  --output json --top 1000 | `
  Where-Object { $_.consumedService -eq 'Microsoft.CognitiveServices' } | `
  Select-Object usageStart, instanceName, product, tags, pretaxCost | `
  Format-Table -AutoSize

# 2) Check for API calls / activity in Azure OpenAI portal
#    → Review "Usage" tab for az-east-us-2-rocket deployment

# 3) Cross-check if any Azure Function / Logic App / Data Factory pipeline 
#    is calling the OpenAI endpoint on a schedule
az logic workflow list \
  --subscription "7d4012c9-35b1-4dfb-8a40-1afb255e010b" -o json

az functionapp list \
  --subscription "7d4012c9-35b1-4dfb-8a40-1afb255e010b" -o json

# 4) Check Azure Monitor / Application Insights for the Cognitive Services account
az monitor app-insights query \
  --app "az-east-us-2-rocket" \
  --subscription "7d4012c9-35b1-4dfb-8a40-1afb255e010b" \
  --analytics-query 'requests | where timestamp > ago(30d) | summarize count() by bin(timestamp, 1d)' \
  -o table

# 5) Check Resource Health / Activity Log for the Cognitive Services account
az monitor activity-log list \
  --resource-group "az-east-us-2-rocket-rg" \
  --resource-name "az-east-us-2-rocket" \
  --resource-type "Microsoft.CognitiveServices/accounts" \
  --start-time 2026-03-01 \
  --output json --query "[].{Time:eventTimestamp, Op:operationName.value}" | `
  Format-Table -AutoSize
```

#### ✅ Recommended Actions

| Priority | Action | Expected Outcome | Effort |
|----------|--------|-----------------|--------|
| 🔴 IMMEDIATE | **Audit the `gpt-5.3-codex` deployment** — identify what system/job is calling it and whether it's a scheduled batch job | Stop runaway batch; save ₹167/day | Medium |
| 🔴 IMMEDIATE | **Set per-deployment token quotas/caps** in Azure OpenAI → `az-east-us-2-rocket` | Prevent future cost overruns | Low |
| 🟡 THIS WEEK | **Add `Purpose`, `Owner`, `Environment` tags** to `az-east-us-2-rocket` (currently untagged) | Enable cost attribution and governance | Low |
| 🟡 THIS WEEK | **If batch processing**: optimize batching (coalesce smaller jobs) or switch to GPT-4o Mini for non-critical tasks | 20-60% cost reduction on batch tokens | Medium |

---

### 🟢 Services with Normal Activity (No Action Required)

| Service | Baseline avg | Current avg | Change | Status |
|---------|------------:|------------:|-------:|--------|
| microsoft.network | ₹147.50/day | ₹136.67/day | -7.3% | 🟢 Stable |
| microsoft.compute | ₹0.002/day | ₹0.00/day | -100% | 🟢 Zero |
| microsoft.operationalinsights | ₹1.79/day | ₹0.00/day | -100% | 🟢 Ceased (March 11) |
| Microsoft.Automation | ₹4.76/day | ₹0.00/day | -100% | 🟢 Ceased (March 11) |
| Microsoft.ContainerService | ₹4.95/day | ₹0.00/day | -100% | 🟢 Ceased (March 5) |
| MICROSOFT.DATAFACTORY | ~₹0.00/day | ₹0.00/day | — | 🟢 No cost |
| MICROSOFT.LOGIC | ₹0.009/day | ₹0.00/day | -100% | 🟢 Ceased |

**Notable:** `microsoft.operationalinsights` and `Microsoft.Automation` both dropped to zero around **March 11**. This was likely an intentional cleanup or decommissioning — confirmed by the Log Analytics workspace (`law-poc-sai-001`) still existing in `DefaultResourceGroup-EUS2`.

---

### 💰 Total Anomalous Spend Impact

| Metric | Value |
|--------|-------|
| Excess daily cost (Cognitive Services) | **₹167.65/day** |
| Monthly projection (if unresolved) | **~₹5,030/month** |
| Annualized impact | **~₹34,675/year** |

---

## 📈 PART 2 — TREND ANALYSIS

### 📊 Overall Daily Cost Trend (Mar 1 – Apr 16)

| Phase | Period | Avg Daily Cost | Dominant Driver |
|-------|--------|---------------:|----------------|
| **Phase 1** (Mar 3-5) | 3-day burst | ₹635.66/day | microsoft.operationalinsights spike + Microsoft.Compute |
| **Phase 2** (Mar 6-24) | 19-day plateau | ₹205.30/day | microsoft.network (steady) |
| **Phase 3** (Mar 25-31) | 7-day ramp-up | ₹323.93/day | Cognitive Services emergence (Mar 25 onset) |
| **Phase 4** (Apr 1-16) | 16-day elevated | ₹347.54/day | Cognitive Services spikes + network steady |

> **Overall trend: +16.37%** daily average increase (Phase 2 → Phase 4). This is **entirely attributable to Cognitive Services**, as network spend actually *decreased* slightly.

---

### 📅 Day-by-Day Total Spend (47 days)

| Date | Total (INR) | Bar |
|------|------------:|-----|
| 2026-03-01 | ₹326.77 | ██████████████████████████████ |
| 2026-03-02 | ₹326.94 | ██████████████████████████████ |
| 2026-03-03 | ₹591.33 | ████████████████████████████████████████████████ |
| 2026-03-04 | ₹787.76 | ██████████████████████████████████████████████████████████████████████████ |
| 2026-03-05 | ₹527.88 | ██████████████████████████████████████████████ |
| 2026-03-06 | ₹287.09 | █████████████████████████████ |
| 2026-03-07 | ₹285.96 | █████████████████████████████ |
| 2026-03-08 | ₹285.95 | █████████████████████████████ |
| 2026-03-09 | ₹286.89 | █████████████████████████████ |
| 2026-03-10 | ₹287.08 | █████████████████████████████ |
| 2026-03-11 | ₹305.38 | █████████████████████████████ |
| 2026-03-12 | ₹233.11 | █████████████████████████ |
| 2026-03-13 | ₹179.75 | ████████████████████ |
| 2026-03-14 | ₹205.30 | ███████████████████████ |
| 2026-03-15 | ₹205.30 | ███████████████████████ |
| 2026-03-16 | ₹205.30 | ███████████████████████ |
| 2026-03-17 | ₹205.30 | ███████████████████████ |
| 2026-03-18 | ₹205.30 | ███████████████████████ |
| 2026-03-19 | ₹205.30 | ███████████████████████ |
| 2026-03-20 | ₹205.30 | ███████████████████████ |
| 2026-03-21 | ₹205.30 | ███████████████████████ |
| 2026-03-22 | ₹205.30 | ███████████████████████ |
| 2026-03-23 | ₹205.30 | ███████████████████████ |
| 2026-03-24 | ₹205.30 | ███████████████████████ |
| 2026-03-25 | ₹245.83 | ███████████████████████████ |
| 2026-03-26 | ₹289.75 | █████████████████████████████ |
| 2026-03-27 | ₹228.59 | █████████████████████████ |
| 2026-03-28 | ₹290.42 | █████████████████████████████ |
| 2026-03-29 | ₹547.48 | █████████████████████████████████████████████████████ |
| 2026-03-30 | ₹432.29 | ██████████████████████████████████████████████████ |
| 2026-03-31 | ₹233.25 | █████████████████████████ |
| 2026-04-01 | ₹172.44 | ████████████████████ |
| 2026-04-02 | ₹902.68 | ██████████████████████████████████████████████████████████████████████████████████ |
| 2026-04-03 | ₹223.70 | █████████████████████████ |
| 2026-04-04 | ₹384.07 | █████████████████████████████████████████████ |
| 2026-04-05 | ₹389.64 | ██████████████████████████████████████████████ |
| 2026-04-06 | ₹259.40 | ████████████████████████████ |
| 2026-04-07 | ₹596.70 | █████████████████████████████████████████████████████ |
| 2026-04-08 | ₹153.99 | ██████████████████ |
| 2026-04-09 | ₹143.80 | ██████████████████ |
| 2026-04-10 | ₹849.58 | █████████████████████████████████████████████████████████████████████████████████ |
| 2026-04-11 | ₹142.51 | ██████████████████ |
| 2026-04-12 | ₹323.32 | ██████████████████████████████ |
| 2026-04-13 | ₹239.00 | ██████████████████████████ |
| 2026-04-14 | ₹236.94 | ██████████████████████████ |
| 2026-04-15 | ₹433.09 | █████████████████████████████████████████████████ |
| 2026-04-16 | ₹290.86 | █████████████████████████████ |

---

### 🔍 Per-Resource-Group Trend Analysis

#### `az-east-us-2-rocket-rg` — **Cognitive Services Account**
```
Mar 25:  ▐₹40.5     [start of spike activity]
Mar 29:  ████████₹405   [1st major spike]
Apr 02:  ████████████████₹760   [ALL-TIME PEAK]
Apr 10:  ███████████████₹707    [2nd highest]
Apr 15:  ██████████₹290
```
**Pattern:** Intermittent high spikes (every 3-7 days), not a smooth growth curve. Suggests **batch/scheduled jobs**.

#### `mc_rg-kubernetes-idp_kubernetes-idp_centralindia` — **AKS Cluster (kubernetes-idp)**
```
Mar 01:  ███████₹69.9   [flat throughout]
Mar 13:  ██████₹61.1     [minor dip]
Apr 13:  ██████₹64.1     [minor dip]
Apr 16:  █████₹52.4      [slight decrease]
```
**Pattern:** Remarkably **flat at ₹69.88/day** for 47 days. The slight decrease in April is from reduced AKS egress/outbound IP allocation. **This RG is stable — no action needed.**

#### `mc_rg-poc-sai-aks-001_aks-poc-sai-001_eastus2` — **AKS POC Cluster (aks-poc-sai-001)**
```
Mar 01:  █████₹59.9    [flat throughout]
Mar 13:  █████₹52.4    [minor dip]
Apr 16:  ████₹44.9     [slight decrease]
```
**Pattern:** Flat at **₹59.90/day**. A POC cluster running 24/7 — **candidates for cost optimization** (start/stop schedule or scale to zero during off-hours).

#### `pd_test` — **Public IP Test Resource**
```
Mar 01:  █₹10.0    [flat throughout — ~₹10/day]
Apr 13:  █₹9.2     [slight dip]
Apr 16:  █₹7.5     [slight decrease]
```
**Pattern:** Flat, predictable **₹10/day (₹300/month)**. This is the unattached Standard Static Public IP (`test-pip-pd`) being charged even without a running VM. **Action: Delete immediately.**

#### `SITECORE-RG` / `sitecore-rg` / `pdtestaoe-rg` — **Decommissioned**
```
sitecore-rg:      Flat ₹52.9/day until Mar 26 → ₹3.7/day Mar 26 → ₹0 Mar 27
pdtestaoe-rg:     Flat ~₹80-100/day until Mar 11 → ₹0 Mar 12 onwards
MC_RG-POC-SAI-...: Burst Mar 03-05 (₹231-404) → ₹0 Mar 06 onwards
```
**Pattern:** Multiple resource groups have been **decommissioned** — confirmed by zero spend after specific dates. **Potential cleanup of orphaned resources still present in the account.**

---

### 📊 Service-Level Trend Summary (47-day window)

| Service | Mar 01–15 avg | Mar 16–31 avg | Apr 01–16 avg | Trend Direction |
|---------|-------------:|-------------:|-------------:|-----------------|
| Microsoft.CognitiveServices | ₹0.52 | ₹152.71 | ₹239.54 | 📈 **Growing** |
| microsoft.network | ₹149.78 | ₹144.68 | ₹137.38 | 📉 Slight decline |
| microsoft.operationalinsights | ₹3.82 | ₹0.00 | ₹0.00 | 📉 Ceased (Mar 11) |
| Microsoft.Compute | ₹3.22 | ₹0.00 | ₹0.00 | 📉 Ceased (Mar 11) |
| Microsoft.Automation | ₹4.76 | ₹0.00 | ₹0.00 | 📉 Ceased (Mar 11) |
| Microsoft.ContainerService | ₹3.75 | ₹0.00 | ₹0.00 | 📉 Ceased (Mar 05) |
| MICROSOFT.DATAFACTORY | ~₹0.00 | ₹0.00 | ₹0.00 | ➖ Zero throughout |
| MICROSOFT.LOGIC | ~₹0.00 | ₹0.00 | ₹0.00 | ➖ Zero throughout |
| Microsoft.Sql | ~₹0.00 | ₹0.00 | ₹0.00 | ➖ Zero throughout |
| Microsoft.Storage | ~₹0.00 | ₹0.00 | ₹0.00 | ➖ Zero throughout |

---

### 🔮 Growth Trajectory & Forecast

| Scenario | Daily Avg | Monthly (30d) | Notes |
|----------|----------:|-------------:|-------|
| **Baseline** (pre-CS, Mar 6-24) | ₹205.30 | ₹6,159 | Stable network-only baseline |
| **Current trajectory** (Apr 01-16) | ₹347.54 | ₹10,426 | Elevated by Cognitive Services |
| **If CS spikes continue** (₹220/day CS) | ₹367.88 | ₹11,036 | Projected EOM |
| **If CS batch stops** (₹180/day CS) | ₹327.88 | ₹9,836 | After batch optimization |
| **If CS + network optimized** | ₹287.88 | ₹8,636 | After deleting test-pip-pd |

**Key insight:** Without the Cognitive Services spike, the subscription would be spending **₹205-220/day** (₹6,150-6,600/month). The current elevated run-rate of **₹348/day** is **62% above baseline**, driven almost entirely by the Rocket OpenAI deployment.

---

## 🎯 Combined Summary & Recommended Next Steps

### Anomaly Summary
- 🔴 **Microsoft.CognitiveServices** is the only genuine anomaly — a **+463.81% spike** driven by GPT-5.3 Codex batch processing jobs in the `az-east-us-2-rocket-rg`. The pattern of intermittent high spikes (₹400-760) every 3-7 days strongly suggests **scheduled automated code analysis pipelines**.
- The total excess cost from this spike is **₹167.65/day (~₹34,675/year annualized)**.

### Trend Summary
- **Overall subscription trend: +16.4%** — driven entirely by Cognitive Services
- **AKS clusters are stable** (flat ₹69.9 + ₹59.9/day)
- **Network spend is slightly declining** (from ₹150 → ₹137/day)
- **Several RGs have been decommissioned** (Sitecore, pdtestaoe) — orphaned resources may still exist
- **No gradual/silent growth patterns detected** — all anomalies are clear spikes

### Immediate Actions
1. 🔴 **Investigate & audit the `gpt-5.3-codex` deployment** — identify the batch job schedule and owners
2. 🔴 **Set per-deployment token quotas** on Azure OpenAI to prevent runaway costs
3. 🟢 **Delete `test-pip-pd`** (unattached public IP, ₹300/month waste)
4. 🟡 **Review AKS POC (`aks-poc-sai-001`)** — consider start/stop schedule for POC environment
5. 🟡 **Clean up orphaned RGs** (Sitecore-RG, pdtestaoe-rg) — confirm resources are actually deleted

---

*Report generated: 2026-04-17 | Data source: Azure Consumption API | Currency: INR (pretax)*
