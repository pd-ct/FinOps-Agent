# Rocket (Azure) Costing Report — 2026-04-17

**Subscription:** Rocket (`7d4012c9-35b1-4dfb-8a40-1afb255e010b`)

**Time windows analyzed (UTC):**
- **Current Month (MTD):** 2026-04-01 → 2026-04-17 (17 days)
- **Previous Month:** 2026-03-01 → 2026-03-31 (31 days)

**Currency:** INR (pretax cost)

> Note: Some sections (Idle/rightsizing/governance) use inventory + 30-day cost attribution and/or sampled governance data.

---

## 1) 📊 Executive Summary & Cost Analysis

### 1a. Cost Overview Table (MTD vs Previous Month)

| Metric | Current Month (MTD) | Previous Month | Change |
|--------|--------------------:|---------------:|-------:|
| **Total Spend** | ₹5,741.70 | ₹9,237.79 | **-37.85%** ↓ |
| **Daily Average** | ₹337.75 | ₹297.99 | **+13.32%** ↑ |
| **Projected Month End** | ~₹10,132.42 | - | - |

**Trend Assessment:** 📈 Daily run-rate is up **+13.3%**, but total MTD is still **-37.9%** vs the full prior month. Net result: the month can still overshoot if the higher Cognitive Services usage continues.

### 1b. Cost Breakdown by Service

| Service | Cost (Currency) | % of Total | Status |
|---------|----------------:|-----------:|--------|
| Microsoft.CognitiveServices | ₹3,511.80 | 61.2% | 🔴 High |
| microsoft.network | ₹2,186.77 | 38.1% | 🔴 High |
| Microsoft.Compute | ₹43.13 | 0.8% | 🟢 Low |

### 1c. Cost by Location/Region

| Region | Cost (Currency) | % of Total |
|--------|------------------:|------------:|
| US East 2 | ₹4,606.64 | 80.2% |
| IN Central | ₹1,135.06 | 19.8% |

### 1d. Cost by Resource Group / Account / Project

| Resource Group | Cost (Currency) | Primary Resource |
|----------------|-----------------:|------------------|
| az-east-us-2-rocket-rg | ₹3,511.80 | az-east-us-2-rocket |
| mc_rg-kubernetes-idp_kubernetes-idp_centralindia | ₹1,091.93 | kubernetes |
| mc_rg-poc-sai-aks-001_aks-poc-sai-001_eastus2 | ₹938.44 | kubernetes |
| pd_test | ₹156.41 | test-pip-pd |
| MC_RG-KUBERNETES-IDP_KUBERNETES-IDP_CENTRALINDIA | ₹43.13 | pvc-9dbb9624-638b-4b8a-9511-dc1d760cc8fc |

### 1e. Key Risks & Concerns

#### 🔴 HIGH PRIORITY
- **Azure OpenAI / Cognitive Services spike (Microsoft.CognitiveServices):** **₹3,511.80 (61.2% of spend)** with **~+430.6%** vs baseline for the same MTD window. **Recommendation:** enforce per-deployment token caps/quotas, review prompt length & caching, and validate no unintended traffic burst.

#### 🟡 MEDIUM PRIORITY
- **AKS/network spend concentration:** **microsoft.network = ₹2,186.77 (38.1%)** across US East 2 and Kubernetes-related RGs. **Recommendation:** review public IP / LB usage paths, cross-zone traffic, and any always-on egress endpoints.

#### 🟢 OBSERVATIONS
- Compute cost is small (**Microsoft.Compute ₹43.13**), so current overspend pressure is not coming from VM capacity.

### 1f. Resource Inventory (Sample-based)

| Resource Type (Top) | Count (Sample) |
|----------------------|-----------------:|
| Microsoft.Network/networkWatchers | 6 |
| Microsoft.Network/networkSecurityGroups | 5 |
| Microsoft.Network/publicIPAddresses | 4 |
| Microsoft.OperationalInsights/workspaces | 3 |
| Microsoft.ContainerService/managedClusters | 2 |
| Microsoft.Compute/virtualMachineScaleSets | 2 |

> Sample size used for governance/inventory: **34 resources** (first 500 query window, with types summarized).

---

## 2) 🚨 Anomaly Radar (Summary View)

Top 5 anomalies by **Composite Score** (dual-axis: % change + ₹ impact + trend factor). Baseline is derived from **previous month daily average**.

| Anomaly | Severity | % Change | $ Impact | What’s Happening |
|---------|----------|----------:|----------|------------------|
| Microsoft.CognitiveServices | 🔴 CRITICAL | +430.65% | ₹2,850.00 (₹167.65/day) | **Spike anomaly**: MTD Cognitive Services running far above baseline. Likely prompt/token surge or new deployment traffic. |
| MICROSOFT.DATAFACTORY | 🟢 LOW | -100.00% | ₹-0.00 (₹-0.00/day) | **Cost dropped to ~zero** vs baseline. Validate expected decommissioning/suppression. |
| microsoft.compute | 🟢 LOW | -100.00% | ₹-0.04 (₹-0.00/day) | **Cost dropped**. Low impact. |
| MICROSOFT.LOGIC | 🟢 LOW | -100.00% | ₹-0.16 (₹-0.01/day) | **Cost dropped**. Low impact. |
| microsoft.operationalinsights | 🟢 LOW | -100.00% | ₹-30.45 (₹-1.79/day) | **Cost dropped**. Check if monitoring ingestion volume changed. |

### Anomaly details (dual-axis scoring)

| # | Resource/Service | Anomaly Type | % Change | $ Change/Day | Baseline | Current | Severity | Annualized Impact |
|---:|------------------|--------------|----------:|--------------:|---------:|--------:|----------|-------------------:|
| 1 | Microsoft.CognitiveServices | Spike Anomaly | +430.65% | ₹167.65/day | ₹661.80 | ₹3,511.80 | 🔴 CRITICAL | ₹34,675.06 |
| 2 | MICROSOFT.DATAFACTORY | Observation | -100.00% | ₹-0.00/day | ₹0.00 | ₹0.00 | 🟢 LOW | ₹-0.02 |
| 3 | microsoft.compute | Observation | -100.00% | ₹-0.00/day | ₹0.04 | ₹0.00 | 🟢 LOW | ₹-0.49 |
| 4 | MICROSOFT.LOGIC | Observation | -100.00% | ₹-0.01/day | ₹0.16 | ₹0.00 | 🟢 LOW | ₹-1.91 |
| 5 | microsoft.operationalinsights | Observation | -100.00% | ₹-1.79/day | ₹30.45 | ₹0.00 | 🟢 LOW | ₹-370.45 |

#### Investigation hypotheses & what to check

**1) Microsoft.CognitiveServices (🔴 Critical, Spike)**
- Hypothesis A: **Prompt/token throughput increased** (more requests or longer prompts). Check daily pretaxCost trend by `consumedService` + `product`.
- Hypothesis B: **A new/updated deployment** started during the month. Validate by checking `tags.deployment`/`product` over time.
- Hypothesis C: **Meter mix / background replays** (batch jobs) caused the spike. Compare specific meters/products vs baseline.

Commands to run (example):
- `az consumption usage list --subscription "7d4012c9-35b1-4dfb-8a40-1afb255e010b" --start-date 2026-03-01 --end-date 2026-04-17 --output json --top 1000 --query "[?consumedService=='Microsoft.CognitiveServices'].{usageStart:usageStart,instanceName:instanceName,product:product,tags:tags,pretaxCost:pretaxCost}"`

**2) MICROSOFT.DATAFACTORY (🟢 Low, dropped)**
- Hypothesis A: Pipelines/jobs were **disabled or reduced**.
- Hypothesis B: Costs shifted to different services/resource IDs.
- Hypothesis C: Baseline included **one-off runs** that no longer repeat.

Quick check:
- Filter usage by `consumedService=='MICROSOFT.DATAFACTORY'` and review `instanceId/instanceName` presence across baseline vs MTD.

**3) microsoft.compute (🟢 Low, dropped)**
- Hypothesis A: Compute meters scaled down or workloads were deallocated.
- Hypothesis B: Costs shifted to AKS/network/control-plane rather than compute.

Quick check:
- Compare MTD vs baseline by `consumedService` and region.

**4) MICROSOFT.LOGIC (🟢 Low, dropped)**
- Hypothesis A: Workflows were **paused** (trigger/connectors).
- Hypothesis B: Trigger volume changed.

**5) microsoft.operationalinsights (🟢 Low, dropped)**
- Hypothesis A: Log ingestion/retention changed (workspace/diagnostic updates).
- Hypothesis B: Diagnostic settings reduced ingestion volume.

→ Deep dive available: ask me to investigate any specific anomaly (e.g., **#1 Cognitive Services**) with targeted resource-level hypotheses and commands.

---

## 3) 💤 Idle & Unused Resources (Summary View)

Detected idle candidates and attributed **30-day cost** as **monthly waste estimate**.

| Resource | Type | Status | Monthly Waste | Action |
|----------|------|--------|---------------:|--------|
| pvc-9dbb9624-638b-4b8a-9511-dc1d760cc8fc | Managed Disk (unattached) | 🟡 Idle | ₹80.32 | Delete disk or re-attach to a VM/PV if still required |
| test-pip-pd | Public IP (unattached) | 🟡 Idle | ₹296.17 | Remove public IP or associate it with a NIC/Load Balancer |

**Total monthly waste:** **₹376.50**

→ Deep dive available: ask me for cleanup commands + full idle resource analysis.

---

## 4) 📐 Over-Provisioned & Rightsizing Opportunities (Summary View)

> Rightsizing requires utilization signals; in this report, we prioritized **cost-impacting idle conditions** and **Advisor-backed optimization**.

| Resource | Current Config | Utilization Signal | Recommendation | Est. Savings |
|----------|-----------------|---------------------|----------------|--------------:|
| test-pip-pd | Standard Static Public IP | Unattached public IP | Delete/disassociate IP | ₹296.17 / mo |
| pvc-9dbb9624-638b-4b8a-9511-dc1d760cc8fc | Managed Disk (unattached) | managedBy==null | Delete disk (or recreate only if required) | ₹80.32 / mo |
| aks-poc-sai-001 (AKS insights) | Container Insights (current mode) | Advisor: switch to Prometheus-based | Implement Prometheus-based Container Insights | ~₹200 / mo (estimate; confirm via Advisor/price sheet) |

→ Deep dive available: ask me for detailed rightsizing analysis with target SKUs.

---

## 5) 💡 Top Optimization Quick Wins

| # | Action | Priority | Est. Monthly Savings | Effort | Affected Resources |
|---:|--------|----------|---------------------:|--------|----------------------|
| 1 | Add quotas/caps & review token usage for Azure OpenAI to stop Cognitive Services spike | 🔴 HIGH | ~₹2,890 / mo | Medium | `az-east-us-2-rocket` (CognitiveServices) |
| 2 | Delete unattached public IP (`test-pip-pd`) | 🟢 LOW | ₹296.17 / mo | Low | `PD_TEST` |
| 3 | Delete unattached managed disk | 🟢 LOW | ₹80.32 / mo | Low | `MC_RG-KUBERNETES-IDP...` / PVC disk |
| 4 | Switch to Prometheus-based Container Insights (Advisor) | 🟡 MEDIUM | ~₹200 / mo | Medium | `aks-poc-sai-001` |
| 5 | Reduce AKS/network spend by reviewing load balancer + egress endpoints (e.g., 5% reduction) | 🟢 LOW | ~₹109 / mo | Low-Med | AKS-related RGs in US East 2 |

**Total addressable savings (estimate): ~₹3,575 / month**

---

## 6) 🏛️ Governance Scorecard (Summary View)

| Dimension | Score | Status | Key Finding |
|----------|-------:|--------|-------------|
| Tag Compliance | 50% | 🟡 | Sample indicates **17 untagged / 34 resources** |
| Budget Adherence | 0% | 🔴 | **No budgets found** for the subscription |
| Policy Compliance | N/A | 🟡 | Not evaluated (requires Policy assignments/state extraction) |
| Naming Convention | N/A | 🟡 | Not evaluated in this run |

→ Deep dive available: ask me for a full governance and compliance audit.

---

## 7) 🔮 Forecast & Risk Assessment

- **End-of-Month Projection:** **~₹10,132.42** (confidence: **medium**) 
- **Key Risk Factors:**
  - Sustained **Cognitive Services token/traffic** causing continued high daily run-rate.
  - **Network/LB/public IP patterns** within AKS RGs.
- **If Optimized (apply recommended controls):** projected spend could drop by ~**₹3,575**, to **~₹6,557 / month** (directional estimate).

---

## 8) 🧭 What's Next? (Deep Dive Menu)

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📌 Which area would you like to explore further?

  1. 🚨 Anomaly Deep Dive — investigate specific cost spikes and suspicious growth patterns
  2. 💤 Idle Resources — full breakdown with ready-to-run cleanup commands
  3. 📐 Rightsizing Analysis — per-resource sizing recommendations with target SKUs
  4. 💡 Optimization Roadmap — full implementation plan with timeline
  5. 🏛️ Governance Audit — detailed tagging, policy, and compliance analysis
  6. 📊 Service Drill Down — pick a specific service for detailed cost analysis
  7. 📈 Trend Analysis — historical cost trends and growth pattern analysis

Just tell me the number or describe what you'd like to explore.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```
