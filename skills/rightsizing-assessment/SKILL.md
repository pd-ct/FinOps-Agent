---
name: rightsizing-assessment
description: >-
  Deep-dive skill for identifying over-provisioned and under-utilized resources
  that can be rightsized for cost savings. Covers VMs, containers, databases,
  and storage across Azure, AWS, and GCP. Provides specific target SKUs with
  cost comparisons.
---

# Rightsizing & Over-Provisioned Resource Assessment

When the user requests a detailed rightsizing analysis, follow this structured methodology.

---

## Step 1: Collect Resource Configuration & Utilization Data

### Azure

```powershell
# 1. Get all VMs with sizes
az vm list -d --query "[].{Name:name, RG:resourceGroup, Size:hardwareProfile.vmSize, Status:powerState, Location:location}" -o table

# 2. Get VM CPU metrics (last 14 days)
az monitor metrics list --resource <vm-resource-id> --metric-names "Percentage CPU" --interval PT1H --start-time <14-days-ago> --end-time <now> --aggregation Average Maximum

# 3. Get VM Memory metrics (requires Azure Monitor Agent)
az monitor metrics list --resource <vm-resource-id> --metric-names "Available Memory Bytes" --interval PT1H --aggregation Average

# 4. Get AKS node pool configuration
az aks show -g <rg> -n <cluster> --query "agentPoolProfiles[].{Name:name, VMSize:vmSize, Count:count, Min:minCount, Max:maxCount, AutoScale:enableAutoScaling, OSDiskSize:osDiskSizeGB}"

# 5. Get Azure Advisor rightsizing recommendations
az advisor recommendation list --category Cost --query "[?shortDescription.problem=='Right-size or shutdown underutilized virtual machines']"

# 6. Get SQL Database tier and utilization
az sql db list --server <server> --query "[].{Name:name, Tier:currentServiceObjectiveName, MaxSize:maxSizeBytes, Status:status}"

# 7. Get App Service Plan utilization
az appservice plan list --query "[].{Name:name, RG:resourceGroup, Tier:sku.tier, Size:sku.size, Workers:numberOfWorkers}"

# 8. Get managed disk sizes
az disk list --query "[].{Name:name, RG:resourceGroup, Size:diskSizeGb, SKU:sku.name, State:diskState}"
```

### AWS

```bash
# 1. Get EC2 instance types
aws ec2 describe-instances --query 'Reservations[].Instances[].{ID:InstanceId, Type:InstanceType, State:State.Name, Name:Tags[?Key==`Name`].Value|[0]}'

# 2. Get CPU utilization (last 14 days)
aws cloudwatch get-metric-statistics --namespace AWS/EC2 --metric-name CPUUtilization --dimensions Name=InstanceId,Value=<id> --start-time <14-days-ago> --end-time <now> --period 3600 --statistics Average Maximum

# 3. Get AWS Compute Optimizer recommendations
aws compute-optimizer get-ec2-instance-recommendations --query 'instanceRecommendations[].{ID:instanceArn, Finding:finding, Current:currentInstanceType, Recommended:recommendationOptions[0].instanceType}'

# 4. Get RDS instance classes
aws rds describe-db-instances --query 'DBInstances[].{ID:DBInstanceIdentifier, Class:DBInstanceClass, Engine:Engine, MultiAZ:MultiAZ, StorageType:StorageType}'

# 5. Get ECS task definitions (check CPU/memory allocation)
aws ecs describe-task-definition --task-definition <name> --query 'taskDefinition.{CPU:cpu, Memory:memory, Containers:containerDefinitions[].{Name:name, CPU:cpu, Memory:memory}}'
```

### GCP

```bash
# 1. Get Compute instance machine types
gcloud compute instances list --format="table(name, zone, machineType.basename(), status)"

# 2. Get Recommender rightsizing recommendations
gcloud recommender recommendations list --recommender=google.compute.instance.MachineTypeRecommender --location=<zone> --format="table(name, description, primaryImpact.costProjection)"

# 3. Get Cloud SQL instance tiers
gcloud sql instances list --format="table(name, tier, dataDiskSizeGb, dataDiskType, state)"

# 4. Get GKE node pool configurations
gcloud container node-pools list --cluster=<cluster> --zone=<zone> --format="table(name, config.machineType, initialNodeCount, autoscaling)"
```

---

## Step 2: Analyze Utilization Against Capacity

### Rightsizing Thresholds

| Metric | Under-Utilized | Right-Sized | Over-Utilized |
|--------|---------------|-------------|---------------|
| **CPU Average** | <20% | 20-70% | >70% |
| **CPU Peak (P95)** | <40% | 40-85% | >85% |
| **Memory Average** | <30% | 30-70% | >70% |
| **Memory Peak (P95)** | <50% | 50-85% | >85% |
| **Disk IOPS** | <20% of max | 20-70% | >70% |
| **Network** | <10% of capacity | 10-60% | >60% |

### Classification

| Finding | Criteria | Recommendation |
|---------|----------|---------------|
| **🔴 Significantly Over-Provisioned** | CPU <10% AND Memory <20% for 14+ days | Downsize by 2+ tiers |
| **🟠 Over-Provisioned** | CPU <20% AND Memory <40% for 7+ days | Downsize by 1 tier |
| **🟡 Slightly Over-Provisioned** | CPU <30% for 7+ days | Consider downsizing |
| **🟢 Right-Sized** | CPU 20-70%, Memory 30-70% | No action needed |
| **🔵 Under-Provisioned** | CPU >80% OR Memory >80% sustained | Consider upsizing |

---

## Step 3: Generate Rightsizing Recommendations

For each over-provisioned resource, provide:

### Recommendation Template

```markdown
#### Resource: [Name]
| Attribute | Current | Recommended | Savings |
|-----------|---------|-------------|---------|
| SKU/Type | Standard_D4as_v5 | Standard_D2as_v5 | 50% |
| vCPUs | 4 | 2 | - |
| Memory | 16 GB | 8 GB | - |
| Monthly Cost | $140 | $70 | **$70/month** |

**Utilization Evidence:**
- CPU Average (14d): 8.2%
- CPU P95 (14d): 22.4%
- Memory Average (14d): 18.5%

**Risk Assessment:** LOW — Peak CPU at 22% leaves comfortable headroom with 2 vCPUs.

**Migration Steps:**
1. Schedule maintenance window
2. Resize VM: `az vm resize --resource-group <rg> --name <vm> --size Standard_D2as_v5`
3. Monitor for 48 hours
4. Confirm performance acceptable
```

### SKU Comparison Tables

#### Azure VM SKU Comparison (Common Sizes)
| Current | Recommended | vCPU | Memory | Monthly (Pay-as-you-go) | Savings |
|---------|-------------|------|--------|------------------------|---------|
| Standard_D4as_v5 | Standard_D2as_v5 | 4→2 | 16→8 GB | $140→$70 | 50% |
| Standard_D8s_v5 | Standard_D4s_v5 | 8→4 | 32→16 GB | $280→$140 | 50% |
| Standard_E4s_v5 | Standard_E2s_v5 | 4→2 | 32→16 GB | $200→$100 | 50% |

#### AWS EC2 Comparison (Common Types)
| Current | Recommended | vCPU | Memory | Monthly (On-Demand) | Savings |
|---------|-------------|------|--------|--------------------|---------| 
| m5.xlarge | m5.large | 4→2 | 16→8 GB | $140→$70 | 50% |
| c5.2xlarge | c5.xlarge | 8→4 | 16→8 GB | $248→$124 | 50% |
| r5.xlarge | r5.large | 4→2 | 32→16 GB | $184→$92 | 50% |

#### GCP Machine Type Comparison
| Current | Recommended | vCPU | Memory | Monthly | Savings |
|---------|-------------|------|--------|---------|---------|
| n2-standard-4 | n2-standard-2 | 4→2 | 16→8 GB | $135→$68 | 50% |
| e2-standard-8 | e2-standard-4 | 8→4 | 32→16 GB | $195→$98 | 50% |

---

## Step 4: Check Configuration Issues

Beyond just VM sizes, check for:

### Autoscaling Configuration
| Issue | Check | Impact |
|-------|-------|--------|
| Autoscaling disabled on variable workloads | AKS/EKS/GKE node pools, VMSS | Paying for peak capacity 24/7 |
| Min count too high | Kubernetes cluster autoscaler | Over-provisioning during idle periods |
| Max count too low | Scaling-limited workloads | Performance issues without cost savings |
| No scale-to-zero | Serverless candidates | Paying for idle capacity |

### Storage Tier Mismatches
| Issue | Check | Impact |
|-------|-------|--------|
| Premium SSD on low-IOPS workloads | Disk performance metrics | 3-5x cost premium for unused performance |
| Hot storage for cold data | Access patterns, last-modified dates | 3-10x cost premium |
| No lifecycle policies | Storage account configuration | Data never moves to cheaper tiers |

### Database Over-Provisioning
| Issue | Check | Impact |
|-------|-------|--------|
| High DTU/vCore tier with low CPU | SQL DB metrics | Paying for unused compute |
| Multi-AZ on dev/test databases | RDS/SQL configuration | 2x cost for unnecessary HA |
| Over-sized Redis/ElastiCache | Memory utilization | Paying for unused memory |

---

## Step 5: Output Format

```markdown
# Rightsizing & Over-Provisioned Resources Report
## [Cloud Provider] — [Account/Subscription Name]
## Analysis Period: [Date Range]

### 💰 Savings Opportunity Summary
| Category | Resources Found | Total Monthly Savings | Annual Savings |
|----------|----------------|----------------------|----------------|
| Over-Provisioned VMs | X | $Y | $Z |
| Over-Provisioned Databases | X | $Y | $Z |
| Storage Tier Mismatch | X | $Y | $Z |
| Autoscaling Gaps | X | $Y | $Z |
| **TOTAL** | **X** | **$Y** | **$Z** |

---

### 🔴 Significantly Over-Provisioned (Immediate Action)
(Resources with <10% CPU, <20% memory — guaranteed safe to downsize)

### 🟠 Over-Provisioned (Action This Week)
(Resources with <20% CPU, <40% memory)

### 🟡 Optimization Opportunities (Plan This Month)
(Configuration fixes: autoscaling, storage tiers, database tiers)

### 🟢 Right-Sized Resources
(Confirmation that these resources are appropriately sized)

---

### 📋 Implementation Plan
| # | Action | Resource | Current → Target | Monthly Savings | Risk | Effort |
|---|--------|----------|------------------|----------------|------|--------|

### ⚠️ Risks & Considerations
- Performance impact assessment for each change
- Rollback procedures
- Recommended monitoring period after changes
```

---

## Key Principles

1. **Evidence-based only** — Never recommend downsizing without utilization data. If metrics are unavailable, say so and recommend enabling monitoring first.
2. **Include risk assessment** — Every rightsizing recommendation must state the performance risk level (LOW/MEDIUM/HIGH).
3. **Provide rollback path** — Always include how to revert if performance degrades.
4. **Consider burst patterns** — A VM with 5% average but 80% P99 CPU should NOT be downsized.
5. **Check cloud-native alternatives** — Before rightsizing, check if the workload could move to a cheaper architecture (e.g., VM → Container → Serverless).
