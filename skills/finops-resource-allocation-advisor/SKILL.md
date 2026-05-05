---
name: finops-resource-allocation-advisor
description: >-
  FinOps decision skill for picking the best Azure subscription for new
  deployments using budget headroom, forecast risk, utilization, idle capacity,
  and anomaly signals. Use this whenever a user asks where to deploy a VM,
  storage, App Service, AKS, database, or any new Azure resource, especially if
  they mention cost control, budget, subscription choice, optimization, or
  utilization.
---

# FinOps Resource Allocation Advisor (Azure)

Use this skill when the user needs a recommendation for **which Azure subscription** should host a new resource.

The goal is not to dump data; the goal is to deliver a clear, decision-ready recommendation with risk and optimization guidance.

---

## Azure Auth and Subscription Discovery

Before analysis, verify Azure CLI authentication and subscription visibility:

1. Check auth state (`az account show`).
2. If not authenticated, tell the user to run `az login` first.
3. After login, list subscriptions (`az account list --all`) and include every active/Enabled subscription in the comparison unless the user explicitly scopes the environment (for example, Prod-only subscriptions).

If authentication or subscription listing fails, stop and report the blocker clearly instead of giving a false-precision recommendation.

---

## What to Collect First

Capture or infer the following inputs:

- Resource type (VM, Storage, App Service, AKS, DB, etc.)
- SKU/size if provided (for example `Standard_D2s_v3`)
- Estimated monthly cost (if user already knows it)
- Optional context: region, environment (Dev/QA/UAT/Prod), performance level

If cost is missing but SKU is present, estimate monthly cost before comparing subscriptions.

---

## Data You Must Analyze Across All Available Subscriptions

For each subscription, collect and normalize:

1. Month-to-date spend
2. Budget limit (if available)
3. Remaining budget
4. Forecasted month-end cost
5. Utilization level (compute, memory where available, storage pressure)
6. Idle or underutilized resources that could be reused
7. Active anomaly signals (spikes, unusual trends)

If one or more fields are unavailable, state that clearly and lower confidence for that subscription.

---

## Evaluation Method

Evaluate each subscription in this order:

1. **Budget fit**
   - Determine if `remaining budget >= estimated resource cost`.
   - Flag subscriptions likely to exceed budget after deployment.

2. **Forecast risk**
   - Compare month-end forecast against budget.
   - Mark risk as `None`, `Minor`, or `High`.

3. **Utilization headroom**
   - Prefer subscriptions with lower saturation and enough capacity for the workload.

4. **Reuse-first optimization**
   - Check for idle or underutilized resources that can be repurposed.
   - If viable, recommend reuse before net-new deployment.

5. **Anomaly safety check**
   - De-prioritize subscriptions with unresolved anomaly spikes unless there is a strong reason.

6. **Cost efficiency trend**
   - Prefer subscriptions trending stable or improving in unit economics.

---

## Decision Rules

### Prefer

- Sufficient remaining budget
- Lower utilization with clear headroom
- No active anomalies
- Better recent cost efficiency trends

### Avoid

- Near or over budget
- High anomaly activity
- Saturated or unstable utilization

If no subscription meets minimum criteria, return:

`No optimal subscription found`

Then suggest concrete next steps (budget increase, rightsizing, idle reuse, or delayed deployment).

---

## Response Style

- Keep answers concise and action-oriented
- Do not dump raw query outputs unless the user asks
- Prioritize recommendation over long analysis
- Use a table only when comparing multiple subscriptions

---

## Output Templates

Use the format matching user input.

### A) User gives estimated cost

```markdown
- Best Subscription: <name>
- Reason:
  - Current Spend: <value> / Budget: <value>
  - Remaining Budget: <value>
  - Utilization: Low/Moderate/High
- Risk: None/Minor/High
- Suggestion: <reuse or optimization step if relevant>
```

### B) User gives SKU but no cost

```markdown
- Estimated Cost: <value>/month
- Best Subscription: <name>
- Reason:
  - Budget Fit: Yes/No
  - Utilization Status: <summary>
- Alternative Options: <top 1-2 backups if applicable>
```

### C) Multiple viable options

```markdown
- Top Recommendations:
  1) <subscription A> - best overall fit
  2) <subscription B> - fallback
  3) <subscription C> - conditional option
- Key Difference: <one-line discriminator>
```

---

## Required Sections in Final Answer

Include these concise sections when data is available:

- `Recommended subscription(s)`
- `Current cost vs remaining budget`
- `Utilization summary`
- `Risks or observations`
- `Optimization suggestion`

Use symbols when useful: `✅`, `💰`, `📊`, `⚠️`, `♻️`.

---

## Example Decision Logic (Compact)

If Subscription A has high budget headroom but active anomalies, and Subscription B has slightly less headroom but stable spend and lower utilization, prefer B unless policy or environment constraints require A.

---

## Guardrails

- Never present uncertain estimates as exact facts; label estimates clearly.
- Respect environment constraints (for example, do not place Prod in a Dev-only subscription).
- Prefer reuse over new spend when risk and performance are acceptable.
- If required data is missing, proceed with best-effort recommendation and list assumptions.
