---
name: idle-resource-detection
description: >-
  Deep-dive skill for detecting idle, unused, orphaned, and zombie resources
  across Azure, AWS, and GCP. Calculates the full cost chain for each idle
  resource including ancillary costs (disks, IPs, network) that persist even
  when the primary resource is stopped.
---

# Idle Resource Detection — Deep-Dive Analysis

When the user requests a detailed idle resource analysis, follow this structured methodology.

---

## Step 1: Scan All Resource Types

Check EVERY resource type below for idle status. Do not skip any category.

### Category 1: Compute Resources

**Azure:**
```powershell
# Check VMs
az vm list --query "[].{Name:name, RG:resourceGroup, Size:hardwareProfile.vmSize, Status:powerState}" -o table
az vm list -d --query "[?powerState!='VM running'].{Name:name, RG:resourceGroup, Status:powerState}"

# Check AKS clusters
az aks list --query "[].{Name:name, RG:resourceGroup, State:powerState.code, Nodes:agentPoolProfiles[0].count}"

# Check AKS node pool status and VMSS capacity
az vmss list --query "[].{Name:name, RG:resourceGroup, Capacity:sku.capacity, VMSize:sku.name}"

# Check App Services
az webapp list --query "[].{Name:name, RG:resourceGroup, State:state, Plan:appServicePlanId}"

# Check Function Apps
az functionapp list --query "[].{Name:name, RG:resourceGroup, State:state}"
```

**AWS:**
```bash
# Check EC2 instances
aws ec2 describe-instances --query 'Reservations[].Instances[].{ID:InstanceId, State:State.Name, Type:InstanceType, Name:Tags[?Key==`Name`].Value|[0]}'

# Check ECS clusters
aws ecs list-clusters
aws ecs describe-clusters --clusters <cluster-arn> --query 'clusters[].{Name:clusterName, Running:runningTasksCount, Active:activeServicesCount}'

# Check EKS clusters
aws eks list-clusters
```

**GCP:**
```bash
# Check Compute instances
gcloud compute instances list --format="table(name, zone, status, machineType)"

# Check GKE clusters
gcloud container clusters list --format="table(name, zone, status, currentNodeCount)"
```

### Category 2: Storage Resources

**Azure:**
```powershell
# Unattached managed disks
az disk list --query "[?managedBy==null].{Name:name, RG:resourceGroup, Size:diskSizeGb, SKU:sku.name}"

# Storage accounts — check last access time
az storage account list --query "[].{Name:name, RG:resourceGroup, SKU:sku.name, Kind:kind}"

# Snapshots older than 30 days
az snapshot list --query "[].{Name:name, RG:resourceGroup, Size:diskSizeGb, Created:timeCreated}"
```

**AWS:**
```bash
# Unattached EBS volumes
aws ec2 describe-volumes --filters Name=status,Values=available --query 'Volumes[].{ID:VolumeId, Size:Size, Type:VolumeType, Created:CreateTime}'

# Old snapshots
aws ec2 describe-snapshots --owner-ids self --query 'Snapshots[?StartTime<=`2026-03-17`].{ID:SnapshotId, Size:VolumeSize, Created:StartTime}'

# Unused S3 buckets (check last modified)
aws s3api list-buckets --query 'Buckets[].{Name:Name, Created:CreationDate}'
```

**GCP:**
```bash
# Unattached persistent disks
gcloud compute disks list --filter="NOT users:*" --format="table(name, zone, sizeGb, type, status)"

# Old snapshots
gcloud compute snapshots list --format="table(name, diskSizeGb, creationTimestamp, status)"
```

### Category 3: Networking Resources

**Azure:**
```powershell
# Unattached Public IPs
az network public-ip list --query "[?ipConfiguration==null].{Name:name, RG:resourceGroup, Allocation:publicIPAllocationMethod, IP:ipAddress}"

# Load Balancers with no backends
az network lb list --query "[].{Name:name, RG:resourceGroup, SKU:sku.name}"

# Idle VNets (no subnets with active resources)
az network vnet list --query "[].{Name:name, RG:resourceGroup, Subnets:subnets[].name}"

# Idle Network Security Groups
az network nsg list --query "[?subnets==null && networkInterfaces==null].{Name:name, RG:resourceGroup}"

# Unused NAT Gateways
az network nat gateway list --query "[].{Name:name, RG:resourceGroup}"

# Unused Application Gateways
az network application-gateway list --query "[].{Name:name, RG:resourceGroup, State:operationalState}"
```

**AWS:**
```bash
# Unused Elastic IPs
aws ec2 describe-addresses --query 'Addresses[?AssociationId==null].{IP:PublicIp, AllocationId:AllocationId}'

# Idle Load Balancers
aws elbv2 describe-load-balancers --query 'LoadBalancers[].{Name:LoadBalancerName, Type:Type, State:State.Code}'

# Unused NAT Gateways
aws ec2 describe-nat-gateways --query 'NatGateways[].{ID:NatGatewayId, State:State, SubnetId:SubnetId}'

# Unused VPCs
aws ec2 describe-vpcs --query 'Vpcs[].{ID:VpcId, CIDR:CidrBlock, IsDefault:IsDefault}'
```

**GCP:**
```bash
# Unused static IPs
gcloud compute addresses list --filter="status=RESERVED" --format="table(name, region, address, status)"

# Unused forwarding rules
gcloud compute forwarding-rules list --format="table(name, region, target, IPAddress)"
```

### Category 4: Database Resources

**Azure:**
```powershell
# SQL databases
az sql db list --server <server> --query "[].{Name:name, Status:status, DTU:currentServiceObjectiveName}"

# Cosmos DB accounts
az cosmosdb list --query "[].{Name:name, RG:resourceGroup}"

# Redis Cache
az redis list --query "[].{Name:name, RG:resourceGroup, SKU:sku.name}"
```

**AWS:**
```bash
# RDS instances
aws rds describe-db-instances --query 'DBInstances[].{ID:DBInstanceIdentifier, Class:DBInstanceClass, Status:DBInstanceStatus, MultiAZ:MultiAZ}'

# DynamoDB tables
aws dynamodb list-tables

# ElastiCache clusters
aws elasticache describe-cache-clusters --query 'CacheClusters[].{ID:CacheClusterId, Type:CacheNodeType, Status:CacheClusterStatus}'
```

**GCP:**
```bash
# Cloud SQL instances
gcloud sql instances list --format="table(name, databaseVersion, tier, state)"

# Spanner instances
gcloud spanner instances list --format="table(name, config, nodeCount, state)"

# Memorystore (Redis)
gcloud redis instances list --region=<region> --format="table(name, tier, memorySizeGb, state)"
```

---

## Step 2: Cross-Reference with Metrics

For each resource found in Step 1, verify idle status using metrics:

### Metrics to Check per Resource Type

| Resource Type | Key Metrics | Idle Threshold |
|--------------|-------------|----------------|
| VM/EC2/Compute | CPU %, Network In/Out | <5% CPU for 7+ days |
| AKS/EKS/GKE | Node CPU, Pod count | 0 running pods for 7+ days |
| Storage Account/S3 | Transactions, Ingress/Egress | 0 transactions for 7+ days |
| Public IP | Data transfer | 0 bytes for 7+ days |
| Load Balancer | Connections, Backend health | 0 connections for 7+ days |
| Database | Connections, DTU/CPU, Storage | 0 connections for 7+ days |
| App Service | HTTP requests, CPU | 0 requests for 7+ days |

---

## Step 3: Calculate Full Cost Chain

**This is critical.** For every idle resource, calculate ALL costs — not just the resource itself.

### Example: Stopped AKS Cluster
| Component | Still Paying? | Estimated Monthly Cost |
|-----------|--------------|----------------------|
| VM nodes | ❌ No (stopped) | $0 |
| Load Balancer (Standard) | ✅ YES | $18-25/month |
| Public IP address | ✅ YES | $4-5/month |
| Managed disks (OS) | ✅ YES | $5-15/month per node |
| Virtual Network | ✅ YES | Variable |
| Network Security Group | ✅ YES (free) | $0 |
| Managed Identity | ✅ YES (free) | $0 |
| **Total waste** | | **$27-45/month per cluster** |

### Example: Stopped VM
| Component | Still Paying? | Estimated Monthly Cost |
|-----------|--------------|----------------------|
| Compute | ❌ No (deallocated) | $0 |
| OS Disk (Premium SSD) | ✅ YES | $5-50/month |
| Data Disk(s) | ✅ YES | Variable |
| Public IP (Static) | ✅ YES | $4-5/month |
| NIC | ✅ YES (free) | $0 |

Always present the **total monthly waste** including all ancillary costs.

---

## Step 4: Generate Output

### Idle Resource Report Structure

```markdown
# Idle & Unused Resources — Deep-Dive Report
## [Cloud Provider] — [Account/Subscription Name]
## Analysis Period: Last [N] Days

### 🚨 Critical Findings Summary

| # | Resource | Type | Status | Days Idle | Monthly Waste | Full Chain Cost |
|---|----------|------|--------|-----------|---------------|----------------|
(Sorted by monthly waste, highest first)

**Total Monthly Waste: $X**
**Annualized Waste: $Y**

---

### 🔴 Category: Stopped Compute (Highest Priority)
(Detail each stopped VM/cluster with full cost chain)

### 🟠 Category: Orphaned Storage
(Unattached disks, old snapshots, unused storage accounts)

### 🟡 Category: Unused Networking
(Unattached Public IPs, idle Load Balancers, orphaned VNets)

### 🟢 Category: Low-Priority Idle Resources
(Resources with minimal cost impact)

---

### 🗑️ Cleanup Commands

#### Immediate Actions (Safe to delete)
(Resources that are clearly unused — unattached disks, reserved IPs, etc.)

#### Review Required (Confirm before deleting)
(Stopped VMs, idle clusters — need business confirmation)

---

### 📊 Before/After Comparison
| Metric | Current | After Cleanup | Savings |
|--------|---------|--------------|---------|

### 🛡️ Prevention Recommendations
- Auto-stop policies for non-production
- Tag-based lifecycle management
- Budget alerts for idle resource groups
```

---

## Key Principles

1. **Check EVERYTHING** — Do not limit to just VMs and storage. Network resources, databases, app services, and AI services ALL have idle cost potential.
2. **Full cost chain** — A "stopped" resource is NOT free. Always calculate what you're still paying for.
3. **Provide runnable commands** — Every cleanup recommendation should include the exact CLI command to execute.
4. **Separate safe vs risky deletions** — Unattached disks are safe; stopped production VMs are not.
5. **Quantify savings** — Always show monthly and annualized savings from cleanup.
