# FAAC Revenue Disbursement Analysis — February 2024

**Author:** Ojo Timothy  
**Data Source:** Office of the Accountant-General of the Federation (OAGF) — Table III  
**Dataset:** Federation Account Allocation Committee (FAAC) disbursement to 36 state governments for January 2024 revenue, shared in February 2024  

---

## Project Overview

This project analyses the monthly FAAC revenue allocation shared among Nigeria's 36 state governments. The FAAC is the constitutional mechanism through which federally collected revenues — including oil receipts, VAT, import duties, and other taxes — are distributed to federal, state, and local governments.

The goal of this analysis is to uncover patterns in how revenue is distributed across states and geopolitical zones, highlight the revenue gap between oil-producing and non-oil states, and examine allocation efficiency relative to the number of Local Government Councils (LGCs) in each state.

---

## Key Findings

| Metric | Value |
|--------|-------|
| Total Net Disbursed (36 states) | ₦406.92 Billion |
| Total Gross Disbursed | ₦464.47 Billion |
| Total Deductions (debt, ISPO, other) | ₦57.55 Billion |
| Highest allocation | Delta State — ₦38.11B |
| Lowest allocation | Cross River State — ₦6.61B |
| Average allocation per state | ₦11.30B |
| Number of oil-producing states (13% derivation) | 9 states |

### Inequality between oil and non-oil states
Oil-producing states received an average of **₦18.24B** compared to **₦8.99B** for non-oil states — a **2x gap** driven primarily by the 13% derivation fund. Delta, Rivers, Akwa Ibom, and Bayelsa are the largest beneficiaries of this mechanism.

### Geopolitical zone breakdown
The **South-South** zone dominates total receipts (₦132.7B across 6 states) due to oil derivation. On a per-state average basis, South-South states receive roughly **2x** what North-East or North-Central states receive.

### Deductions impact
States like Kaduna, Lagos, Cross River, and Kogi had significant deductions (external debt servicing and ISPO obligations) that substantially reduced their net allocations below their gross entitlements. Kaduna and Lagos both recorded **negative net statutory allocations** before other revenue streams compensated.

### LGC-adjusted efficiency
Bayelsa State, despite having only 8 LGCs, received one of the highest net-per-LGC figures — a reflection of derivation income rather than population weight. States with large LGC counts (Kano: 44, Katsina: 34) receive more in total but less per LGC.

---

## Charts

| Chart | Description |
|-------|-------------|
| `01_top_bottom_states.png` | Top 10 and Bottom 10 states by total net allocation |
| `02_revenue_composition.png` | Stacked bar showing statutory, VAT, derivation, and exchange gain per state |
| `03_zone_comparison.png` | Total and average allocation by geopolitical zone |
| `04_oil_vs_nonoil.png` | Gross vs net allocation for oil states vs selected non-oil states |
| `05_net_per_lgc.png` | Net allocation per Local Government Council — efficiency view |

---

## Project Structure

```
faac-analysis/
├── data/
│   └── Disbursement_February__2024_State_Details_.csv
├── charts/
│   ├── 01_top_bottom_states.png
│   ├── 02_revenue_composition.png
│   ├── 03_zone_comparison.png
│   ├── 04_oil_vs_nonoil.png
│   └── 05_net_per_lgc.png
├── faac_analysis.py
├── faac_analysis.ipynb
└── README.md
```

---

## Tools & Libraries

- **Python 3** — core language
- **Pandas** — data loading, cleaning, and transformation
- **Matplotlib** — data visualisation
- **Seaborn** — styling

---

## How to Run

```bash
# Clone the repo
git clone https://github.com/Timothy3103/faac-disbursement-analysis
cd faac-analysis

# Install dependencies
pip install pandas matplotlib seaborn

# Run the analysis
python faac_analysis.py

# Or open the notebook
jupyter notebook faac_analysis.ipynb
```

---

## Data Glossary

| Column | Meaning |
|--------|---------|
| Statutory Allocation | Each state's share of the Federation Account based on the revenue-sharing formula |
| 13% Derivation | Extra allocation for oil-producing states (13% of oil revenue from their territory) |
| Gross Total | Statutory + Derivation before deductions |
| Net Statutory | Gross Total minus external debt, ISPO, and other deductions |
| Exchange Gain Allocation | Bonus from forex revaluation of federation reserves |
| EMTL | Electronic Money Transfer Levy — a share of transfer taxes |
| Net VAT Allocation | State's share of national VAT revenue after deductions |
| Total Net Amount | Final amount received by each state government |
