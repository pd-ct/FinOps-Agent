# Cloud FinOps Advisor Agent

The **Cloud FinOps Advisor** is a Senior FinOps Engineer AI Agent built for OpenCode. It specializes in multi-cloud cost management and optimization across Azure, AWS, and GCP. The agent is designed to produce powerful, executive-ready reports that give stakeholders complete financial visibility in a single unified view, while enabling deep, specialized investigative dives into any area of concern.

---

## 📂 Folder Structure

The agent is structured following OpenCode conventions, with a primary agent file and specialized skill sets that it can invoke for deep dives.

```text
.opencode/
├── README.md                           ← This documentation file
├── agents/
│   └── cloud-finops-advisor.md         ← Main agent prompt and configuration
└── skills/                             ← Deep-dive specialized capabilities
    ├── cost-anomaly-analysis/
    │   └── SKILL.md                    ← Intelligent anomaly detection logic
    ├── governance-audit/
    │   └── SKILL.md                    ← Tagging, budget, and policy compliance
    ├── idle-resource-detection/
    │   └── SKILL.md                    ← Zombie resource detection and cleanup
    └── rightsizing-assessment/
        └── SKILL.md                    ← SKU optimization and capacity analysis
```

---

## 🌟 Core Capabilities

### 1. The Comprehensive Report Protocol

When you ask for a "cost report," the agent doesn't just return raw spend numbers. It generates a **unified 8-section executive report** that covers:

1.  **Executive Summary & Cost Analysis:** Month-over-Month comparisons, service breakdowns, location splits, and resource group analysis.
2.  **Anomaly Radar:** Top anomalies detected via composite scoring.
3.  **Idle & Unused Resources:** Summary of resources wasting money.
4.  **Over-Provisioned Resources:** Opportunities for rightsizing.
5.  **Optimization Quick Wins:** Top 5 actionable savings opportunities prioritized by impact.
6.  **Governance Scorecard:** Tag compliance, budget adherence, and policy checks.
7.  **Forecast & Risk Assessment:** End-of-month projections.
8.  **Deep Dive Menu:** An interactive prompt to trigger specific skill-based investigations.

### 2. Intelligent Anomaly Detection (Dual-Axis Scoring)

Unlike basic tools that only flag large dollar amounts, this agent uses a **Dual-Axis Composite Scoring System**:

- **Axis 1 (% Change / Growth Rate):** Catches low-cost resources with suspicious proportional growth (e.g., a Storage account jumping 400% from ₹5 to ₹25).
- **Axis 2 ($ Impact):** Catches high-value resources with meaningful absolute cost increases.
- **Axis 3 (Trend Factor):** Identifies "silent growers" (resources steadily increasing over weeks without any single anomalous day).

### 3. Specialized Deep-Dive Skills

The agent utilizes four dedicated OpenCode skills for thorough investigations:

- **`cost-anomaly-analysis`**: Computes baselines, identifies the type of anomaly (Spike, Trend, Pattern), provides root-cause hypotheses, and generates investigation commands.
- **`idle-resource-detection`**: Scans all resource categories (Compute, Storage, Networking, DBs), cross-references with actual usage metrics (CPU, IOPS), calculates the **full cost chain** (e.g., a stopped VM still charges for its disk and IP), and generates cleanup commands.
- **`rightsizing-assessment`**: Compares current configurations against utilization thresholds, provides specific target SKUs (e.g., `Standard_D4as_v5` → `Standard_D2as_v5`), and estimates risk and savings.
- **`governance-audit`**: Checks adherence to required tagging standards, naming conventions, budget thresholds, and evaluates access controls.

---

## ⚙️ How It Works

1.  **Authentication & Discovery**: The agent first detects the target cloud (Azure, AWS, GCP) based on the context and verifies your local authentication (e.g., `az login`).
2.  **Data Collection**: It uses native CLI commands and REST APIs (like Azure Cost Management API, Azure Resource Graph, or AWS Cost Explorer) to collect real-time data from your environment.
3.  **Intelligent Processing**: It applies FinOps logic (like standard deviation for anomalies, utilization thresholds for rightsizing) to raw data.
4.  **Reporting**: Generates the high-level report or desired analysis.
5.  **Conversational Flow**: After every output, the agent offers a "What's Next?" menu to guide the user from high-level overviews to actionable deep dives.

---

## 🚀 How to Use

Simply start a conversation with the OpenCode agent and use prompts like:

**Generate completely unified reports:**

> _"I want the costing report for the Rocket Azure subscription"_
> _"Give me a multi-cloud financial report for last month"_

**Investigate specific areas (Triggers Skills):**

> _"Are there any idle resources in the dev environment right now?"_
> _"Deep dive into anomalies for the last 7 days."_
> _"Can you run a rightsizing assessment on our AKS clusters?"_
> _"How is our tagging and governance compliance looking?"_

The agent will take care of querying the cloud APIs, analyzing the data, formatting tables, providing context, and guiding you securely toward cost remediation.
