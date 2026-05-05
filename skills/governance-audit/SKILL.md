---
name: governance-audit
description: >-
  Deep-dive skill for assessing cloud governance, compliance, tagging policies,
  budget adherence, naming conventions, and access controls across Azure, AWS,
  and GCP. Produces a governance scorecard with specific remediation steps.
---

# Governance & Compliance Audit — Deep-Dive Analysis

When the user requests a detailed governance or compliance audit, follow this structured methodology.

---

## Step 1: Tag Compliance Audit

### Required Tags (Industry Standard)
These tags should exist on every chargeable resource:

| Tag Key | Purpose | Example Values |
|---------|---------|---------------|
| `Environment` | Deployment stage | Production, Staging, Development, POC, Sandbox |
| `Owner` | Responsible person/team | email address or team name |
| `Project` | Business project | ProjectName |
| `CostCenter` | Financial allocation | CC-12345 |
| `Application` | Application name | AppName |
| `ManagedBy` | How resource is managed | Terraform, Manual, ARM, CloudFormation |
| `CreatedDate` | When resource was created | ISO date |
| `ExpirationDate` | When resource should be reviewed/deleted | ISO date (for temp resources) |

### Data Collection

**Azure:**
```powershell
# Get all resources with their tags
az resource list --query "[].{Name:name, Type:type, RG:resourceGroup, Tags:tags}" -o json

# Get resources WITHOUT required tags
az resource list --query "[?tags.Environment==null || tags.Owner==null].{Name:name, Type:type, RG:resourceGroup, Tags:tags}" -o table

# Get tag summary across subscription
az tag list -o table

# Check Azure Policy compliance for tagging
az policy state list --filter "policyDefinitionName eq 'require-tag'" --query "[].{Resource:resourceId, Compliance:complianceState}"
```

**AWS:**
```bash
# Get all resources with tags
aws resourcegroupstaggingapi get-resources --query 'ResourceTagMappingList[].{ARN:ResourceARN, Tags:Tags}'

# Find resources missing required tags
aws resourcegroupstaggingapi get-resources --query 'ResourceTagMappingList[?!contains(Tags[].Key, `Environment`)].ResourceARN'

# Check AWS Config tag compliance rules
aws configservice get-compliance-details-by-config-rule --config-rule-name required-tags --compliance-types NON_COMPLIANT
```

**GCP:**
```bash
# Get all resources with labels
gcloud asset search-all-resources --query="NOT labels:environment" --format="table(name, assetType, labels)"

# Check Organization Policy for labels
gcloud resource-manager org-policies describe constraints/compute.requireLabels --organization=<org-id>
```

### Tag Compliance Scoring
```
Tag Score = (Resources with ALL required tags / Total chargeable resources) × 100%

Rating:
  🟢 >90% = Excellent
  🟡 70-90% = Needs Improvement
  🔴 <70% = Critical Gaps
```

---

## Step 2: Budget Compliance Audit

### Data Collection

**Azure:**
```powershell
# List all budgets
az consumption budget list --query "[].{Name:name, Amount:amount, TimeGrain:timeGrain, CurrentSpend:currentSpend.amount, ForecastSpend:forecastSpend.amount}"

# Check budget alerts
az monitor action-group list --query "[].{Name:name, Enabled:enabled}"

# Get current spend vs budget
az consumption usage list --start-date <month-start> --end-date <today> --query "[].{Date:usageStart, Cost:pretaxCost}"
```

**AWS:**
```bash
# List budgets
aws budgets describe-budgets --account-id <account-id> --query 'Budgets[].{Name:BudgetName, Limit:BudgetLimit, Actual:CalculatedSpend.ActualSpend, Forecast:CalculatedSpend.ForecastedSpend}'

# Check budget alerts
aws budgets describe-notifications-for-budget --account-id <account-id> --budget-name <name>
```

**GCP:**
```bash
# List budget alerts
gcloud billing budgets list --billing-account=<account-id> --format="table(displayName, amount, budgetFilter)"
```

### Budget Compliance Scoring
```
Budget Health:
  🟢 Spend < 70% of budget (with >40% of period remaining) = On Track
  🟡 Spend 70-90% of budget = Monitor Closely
  🔴 Spend > 90% of budget OR Forecast exceeds budget = Over Budget Risk

No Budget Set:
  🔴 = Critical governance gap
```

---

## Step 3: Policy Compliance Audit

### Data Collection

**Azure:**
```powershell
# Check all policy assignments
az policy assignment list --query "[].{Name:displayName, Scope:scope, Enforcement:enforcementMode}"

# Get compliance summary
az policy state summarize --query "policyAssignments[].{Policy:policyAssignmentId, Compliant:results.nonCompliantResources, Total:results.totalResources}"

# Check specific compliance states
az policy state list --filter "complianceState eq 'NonCompliant'" --query "[].{Resource:resourceId, Policy:policyDefinitionName, State:complianceState}" -o table
```

**AWS:**
```bash
# Check AWS Config compliance
aws configservice describe-compliance-by-config-rule --query 'ComplianceByConfigRules[?Compliance.ComplianceType==`NON_COMPLIANT`].{Rule:ConfigRuleName, Status:Compliance.ComplianceType}'

# Check SCPs
aws organizations list-policies --filter SERVICE_CONTROL_POLICY --query 'Policies[].{Name:Name, Type:Type}'

# Check GuardDuty findings
aws guardduty list-findings --detector-id <id> --query 'FindingIds'
```

**GCP:**
```bash
# Check Organization Policies
gcloud resource-manager org-policies list --organization=<org-id> --format="table(constraint, listPolicy, booleanPolicy)"

# Check Security Command Center findings
gcloud scc findings list --source=<source-id> --organization=<org-id> --format="table(category, severity, state)"
```

### Policy Compliance Scoring
```
Policy Score = (Compliant Resources / Total Assessed Resources) × 100%

Rating:
  🟢 >95% = Excellent
  🟡 80-95% = Needs Remediation
  🔴 <80% = Critical — Policy violations present
```

---

## Step 4: Naming Convention Audit

### Standard Naming Patterns

**Azure:**
```
Pattern: {resource-type}-{workload}-{environment}-{region}-{instance}
Example: vm-webapp-prod-eastus2-001
         aks-api-dev-centralindia-001
         rg-finops-prod-eastus2
```

**AWS:**
```
Pattern: {environment}-{workload}-{resource-type}-{instance}
Example: prod-webapp-ec2-001
         dev-api-rds-001
```

**GCP:**
```
Pattern: {workload}-{environment}-{resource-type}-{instance}
Example: webapp-prod-vm-001
         api-dev-sql-001
```

### Naming Audit Checks
- All resources follow consistent naming pattern
- Environment indicator present in name
- Region/location encoded in name
- No default/auto-generated names left unchanged
- No PII in resource names

### Naming Compliance Scoring
```
Naming Score = (Resources following convention / Total resources) × 100%

Rating:
  🟢 >85% = Good
  🟡 60-85% = Inconsistent
  🔴 <60% = No convention followed
```

---

## Step 5: Access & Security Review (Cost-Relevant)

Check for access patterns that could lead to cost issues:

**Azure:**
```powershell
# Check who has Contributor/Owner at subscription level
az role assignment list --scope /subscriptions/<sub-id> --query "[?roleDefinitionName=='Contributor' || roleDefinitionName=='Owner'].{Principal:principalName, Role:roleDefinitionName, Scope:scope}"

# Check for overly broad RBAC
az role assignment list --query "[?scope=='/subscriptions/<sub-id>'].{Principal:principalName, Role:roleDefinitionName}"
```

**AWS:**
```bash
# Check IAM users with admin access
aws iam list-users --query 'Users[].UserName'
aws iam list-attached-user-policies --user-name <user> --query 'AttachedPolicies[].PolicyName'

# Check for unused access keys
aws iam generate-credential-report
aws iam get-credential-report --query 'Content' --output text | base64 --decode
```

**GCP:**
```bash
# Check IAM bindings at project level
gcloud projects get-iam-policy <project-id> --format="table(bindings.role, bindings.members)"

# Check for overly permissive roles
gcloud projects get-iam-policy <project-id> --flatten="bindings[].members" --filter="bindings.role:roles/owner OR bindings.role:roles/editor"
```

---

## Step 6: Output Format

```markdown
# Governance & Compliance Audit Report
## [Cloud Provider] — [Account/Subscription Name]
## Audit Date: [Date]

### 🏛️ Overall Governance Score

| Dimension | Score | Grade | Status |
|-----------|-------|-------|--------|
| 🏷️ Tag Compliance | X% | A/B/C/D/F | 🟢/🟡/🔴 |
| 💰 Budget Compliance | X% | A/B/C/D/F | 🟢/🟡/🔴 |
| 📜 Policy Compliance | X% | A/B/C/D/F | 🟢/🟡/🔴 |
| 📝 Naming Convention | X% | A/B/C/D/F | 🟢/🟡/🔴 |
| 🔐 Access Controls | X% | A/B/C/D/F | 🟢/🟡/🔴 |
| **Overall** | **X%** | **Grade** | **Status** |

---

### 🏷️ Tag Compliance Details
**Score: X% (Y of Z resources properly tagged)**

| Resource | Required Tags Missing | Resource Group | Action |
|----------|----------------------|----------------|--------|

**Remediation:**
(Bulk tagging commands for each cloud provider)

---

### 💰 Budget Compliance Details
**Status: [On Track / At Risk / Over Budget]**

| Budget | Limit | Current Spend | % Used | Forecast | Status |
|--------|-------|--------------|--------|----------|--------|

**Remediation:**
(Budget creation commands, alert setup)

---

### 📜 Policy Compliance Details
**Score: X% (Y of Z assessments compliant)**

| Policy | Non-Compliant Resources | Severity | Remediation |
|--------|------------------------|----------|-------------|

---

### 📝 Naming Convention Details
**Score: X%**

| Resource | Current Name | Issue | Suggested Name |
|----------|-------------|-------|----------------|

---

### 🔐 Access Control Findings
| Finding | Risk | Users/Roles Affected | Recommendation |
|---------|------|---------------------|---------------|

---

### 📋 Remediation Roadmap

#### Immediate (This Week)
- [ ] Fix critical tagging gaps
- [ ] Set up missing budget alerts
- [ ] Remediate policy violations

#### Short-term (This Month)
- [ ] Implement tagging policy enforcement
- [ ] Standardize naming conventions
- [ ] Review and tighten RBAC/IAM

#### Long-term (This Quarter)
- [ ] Automate governance checks
- [ ] Implement policy-as-code
- [ ] Set up continuous compliance monitoring
```

---

## Key Principles

1. **Score everything** — Governance is measurable. Every dimension gets a percentage score and a grade.
2. **Quantify the cost of non-compliance** — "12 untagged resources" is less impactful than "12 untagged resources representing ₹3,500/month of unattributable spend."
3. **Provide fix commands** — Don't just report issues; provide the exact commands to fix them.
4. **Prioritize by cost impact** — Tag compliance on high-cost resources matters more than on free resources.
5. **Multi-cloud consistency** — Apply the same standards across all providers for a unified governance view.
