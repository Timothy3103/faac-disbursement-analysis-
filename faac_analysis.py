"""
FAAC Revenue Disbursement Analysis — February 2024
Data Source: Office of the Accountant-General of the Federation (OAGF)
Author: Ojo Timothy
"""

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import warnings
warnings.filterwarnings("ignore")

# ── 0. STYLE ──────────────────────────────────────────────────────────────────
plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.alpha": 0.3,
    "grid.linestyle": "--",
    "figure.dpi": 150,
})
NAVY   = "#1F4E79"
BLUE   = "#2E75B6"
ORANGE = "#E8700A"
GREEN  = "#1A7A4A"
RED    = "#C0392B"
GRAY   = "#95A5A6"

def billions(x, _):
    return f"₦{x/1e9:.1f}B"

# ── 1. LOAD & CLEAN ───────────────────────────────────────────────────────────
raw = pd.read_csv("data/Disbursement_February__2024_State_Details_.csv", skiprows=5, header=0)

# Rename columns clearly
raw.columns = [
    "sn", "state", "num_lgc",
    "statutory_alloc", "derivation_13pct", "gross_total",
    "deduction_ext_debt", "deduction_ispo", "deduction_other",
    "net_statutory", "exchange_gain", "emtl",
    "ecology_total", "ecology_nddc_transfer", "net_ecology",
    "gross_vat", "vat_deduction", "net_vat",
    "total_gross", "total_net",
    *[f"extra_{i}" for i in range(14)]
]

# Keep only the 36 state rows (rows 3–38 after skiprows, drop totals/nulls/SOKU)
df = raw[raw["sn"].apply(lambda x: str(x).strip().isdigit())].copy()
df = df[df["state"].notna() & (df["state"].str.strip() != "SOKU")].copy()
df = df[["state", "num_lgc", "statutory_alloc", "derivation_13pct",
         "gross_total", "net_statutory", "exchange_gain", "emtl",
         "net_ecology", "gross_vat", "net_vat", "total_gross", "total_net"]].copy()

# Clean numeric columns
def to_num(col):
    return pd.to_numeric(
        col.astype(str)
           .str.replace(",", "")
           .str.replace("(", "-")
           .str.replace(")", "")
           .str.strip()
           .replace("-", "0")
           .replace("", "0"),
        errors="coerce"
    ).fillna(0)

num_cols = [c for c in df.columns if c not in ("state", "num_lgc")]
for c in num_cols:
    df[c] = to_num(df[c])

df["num_lgc"] = pd.to_numeric(df["num_lgc"], errors="coerce").fillna(0).astype(int)
df["state"] = df["state"].str.strip().str.title()

# Derived columns
df["has_derivation"]   = df["derivation_13pct"] > 0
df["net_per_lgc"]      = df["total_net"] / df["num_lgc"].replace(0, 1)
df["deductions_total"] = df["gross_total"] - df["net_statutory"]
df["vat_share_pct"]    = (df["net_vat"] / df["total_net"].replace(0, 1)) * 100

# Geo groups
southwest = ["Lagos", "Ogun", "Oyo", "Osun", "Ondo", "Ekiti"]
southeast = ["Anambra", "Enugu", "Ebonyi", "Imo", "Abia"]
southsouth = ["Rivers", "Delta", "Bayelsa", "Akwa Ibom", "Edo", "Cross River"]
northwest  = ["Kano", "Kaduna", "Katsina", "Kebbi", "Sokoto", "Zamfara", "Jigawa"]
northeast  = ["Borno", "Yobe", "Adamawa", "Gombe", "Taraba", "Bauchi"]
northcentral = ["Niger", "Benue", "Plateau", "Nassarawa", "Kogi", "Kwara", "Fct"]

def get_zone(state):
    if state in southwest:    return "South-West"
    if state in southeast:    return "South-East"
    if state in southsouth:   return "South-South"
    if state in northwest:    return "North-West"
    if state in northeast:    return "North-East"
    return "North-Central"

df["zone"] = df["state"].apply(get_zone)

print("✅ Data cleaned. Shape:", df.shape)
print(df[["state", "total_gross", "total_net", "has_derivation"]].head(5).to_string())

# ── 2. CHART 1 — Top 10 & Bottom 10 States by Total Net Allocation ────────────
fig, axes = plt.subplots(1, 2, figsize=(16, 6))
fig.suptitle("FAAC February 2024 — Top & Bottom States by Net Allocation",
             fontsize=14, fontweight="bold", color=NAVY, y=1.02)

top10 = df.nlargest(10, "total_net")[["state", "total_net"]].sort_values("total_net")
bot10 = df.nsmallest(10, "total_net")[["state", "total_net"]].sort_values("total_net", ascending=False)

colors_top = [ORANGE if s == "Lagos" else BLUE for s in top10["state"]]
axes[0].barh(top10["state"], top10["total_net"], color=colors_top, edgecolor="white")
axes[0].set_title("Top 10 States", fontsize=12, color=NAVY, fontweight="bold")
axes[0].xaxis.set_major_formatter(mticker.FuncFormatter(billions))
axes[0].set_xlabel("Total Net Allocation (₦)")
for i, (val, state) in enumerate(zip(top10["total_net"], top10["state"])):
    axes[0].text(val * 1.01, i, f"₦{val/1e9:.1f}B", va="center", fontsize=8, color=NAVY)

colors_bot = [RED for _ in bot10["state"]]
axes[1].barh(bot10["state"], bot10["total_net"], color=colors_bot, edgecolor="white")
axes[1].set_title("Bottom 10 States", fontsize=12, color=NAVY, fontweight="bold")
axes[1].xaxis.set_major_formatter(mticker.FuncFormatter(billions))
axes[1].set_xlabel("Total Net Allocation (₦)")
for i, (val, state) in enumerate(zip(bot10["total_net"], bot10["state"])):
    axes[1].text(val * 1.01, i, f"₦{val/1e9:.1f}B", va="center", fontsize=8, color=NAVY)

plt.tight_layout()
plt.savefig("charts/01_top_bottom_states.png", bbox_inches="tight")
plt.close()
print("✅ Chart 1 saved.")

# ── 3. CHART 2 — Revenue Composition (Statutory vs VAT vs Derivation) ─────────
fig, ax = plt.subplots(figsize=(14, 7))

# Show all 36 states sorted by total_net
plot_df = df.sort_values("total_net", ascending=False)
x = range(len(plot_df))

ax.bar(x, plot_df["net_statutory"],  label="Net Statutory Allocation", color=BLUE,   width=0.6)
ax.bar(x, plot_df["net_vat"],        label="Net VAT Allocation",        color=GREEN,  width=0.6,
       bottom=plot_df["net_statutory"])
ax.bar(x, plot_df["derivation_13pct"], label="13% Derivation (Oil States)", color=ORANGE, width=0.6,
       bottom=plot_df["net_statutory"] + plot_df["net_vat"])
ax.bar(x, plot_df["exchange_gain"],  label="Exchange Gain",              color=GRAY,  width=0.6,
       bottom=plot_df["net_statutory"] + plot_df["net_vat"] + plot_df["derivation_13pct"])

ax.set_xticks(list(x))
ax.set_xticklabels(plot_df["state"], rotation=70, ha="right", fontsize=7.5)
ax.yaxis.set_major_formatter(mticker.FuncFormatter(billions))
ax.set_title("Revenue Composition by State — FAAC February 2024",
             fontsize=13, fontweight="bold", color=NAVY)
ax.set_ylabel("Allocation Amount (₦)")
ax.legend(loc="upper right", fontsize=9)
plt.tight_layout()
plt.savefig("charts/02_revenue_composition.png", bbox_inches="tight")
plt.close()
print("✅ Chart 2 saved.")

# ── 4. CHART 3 — Geopolitical Zone Comparison ─────────────────────────────────
zone_df = df.groupby("zone").agg(
    total_net=("total_net", "sum"),
    avg_net=("total_net", "mean"),
    num_states=("state", "count")
).reset_index().sort_values("total_net", ascending=False)

fig, axes = plt.subplots(1, 2, figsize=(14, 6))
fig.suptitle("FAAC February 2024 — Allocation by Geopolitical Zone",
             fontsize=13, fontweight="bold", color=NAVY)

zone_colors = [BLUE, ORANGE, GREEN, RED, NAVY, GRAY]
axes[0].bar(zone_df["zone"], zone_df["total_net"], color=zone_colors, edgecolor="white")
axes[0].set_title("Total Net Allocation per Zone", fontsize=11, color=NAVY)
axes[0].yaxis.set_major_formatter(mticker.FuncFormatter(billions))
axes[0].set_xticklabels(zone_df["zone"], rotation=20, ha="right", fontsize=9)
for i, val in enumerate(zone_df["total_net"]):
    axes[0].text(i, val * 1.01, f"₦{val/1e9:.0f}B", ha="center", fontsize=8, color=NAVY)

axes[1].bar(zone_df["zone"], zone_df["avg_net"], color=zone_colors, edgecolor="white")
axes[1].set_title("Average Net Allocation per State in Zone", fontsize=11, color=NAVY)
axes[1].yaxis.set_major_formatter(mticker.FuncFormatter(billions))
axes[1].set_xticklabels(zone_df["zone"], rotation=20, ha="right", fontsize=9)
for i, val in enumerate(zone_df["avg_net"]):
    axes[1].text(i, val * 1.01, f"₦{val/1e9:.1f}B", ha="center", fontsize=8, color=NAVY)

plt.tight_layout()
plt.savefig("charts/03_zone_comparison.png", bbox_inches="tight")
plt.close()
print("✅ Chart 3 saved.")

# ── 5. CHART 4 — Oil vs Non-Oil States: Gross vs Net ─────────────────────────
fig, ax = plt.subplots(figsize=(12, 6))

oil    = df[df["has_derivation"]].sort_values("total_gross", ascending=False)
nonoil = df[~df["has_derivation"]].sort_values("total_gross", ascending=False).head(8)
compare = pd.concat([oil, nonoil])

bar_w = 0.35
x2 = range(len(compare))
bars1 = ax.bar([i - bar_w/2 for i in x2], compare["total_gross"], bar_w,
               label="Total Gross", color=ORANGE, edgecolor="white")
bars2 = ax.bar([i + bar_w/2 for i in x2], compare["total_net"],   bar_w,
               label="Total Net",   color=BLUE,   edgecolor="white")

ax.set_xticks(list(x2))
ax.set_xticklabels(compare["state"], rotation=45, ha="right", fontsize=9)
ax.yaxis.set_major_formatter(mticker.FuncFormatter(billions))
ax.set_title("Gross vs Net Allocation: Oil-Producing States vs Selected Others",
             fontsize=12, fontweight="bold", color=NAVY)
ax.set_ylabel("Allocation (₦)")
ax.legend(fontsize=10)

# Mark oil states with asterisk
for i, (_, row) in enumerate(compare.iterrows()):
    if row["has_derivation"]:
        ax.text(i, row["total_gross"] * 1.02, "🛢", ha="center", fontsize=9)

plt.tight_layout()
plt.savefig("charts/04_oil_vs_nonoil.png", bbox_inches="tight")
plt.close()
print("✅ Chart 4 saved.")

# ── 6. CHART 5 — Net Allocation per LGC (Efficiency View) ────────────────────
fig, ax = plt.subplots(figsize=(14, 6))
eff = df.sort_values("net_per_lgc", ascending=False)
colors_eff = [ORANGE if row["has_derivation"] else BLUE for _, row in eff.iterrows()]
ax.bar(eff["state"], eff["net_per_lgc"], color=colors_eff, edgecolor="white")
ax.set_xticklabels(eff["state"], rotation=70, ha="right", fontsize=8)
ax.yaxis.set_major_formatter(mticker.FuncFormatter(billions))
ax.set_title("Net Allocation per Local Government Council (LGC) — February 2024",
             fontsize=12, fontweight="bold", color=NAVY)
ax.set_ylabel("Net Allocation per LGC (₦)")

from matplotlib.patches import Patch
legend_els = [Patch(facecolor=ORANGE, label="Oil-producing state"),
              Patch(facecolor=BLUE,   label="Non-oil state")]
ax.legend(handles=legend_els, fontsize=9)
plt.tight_layout()
plt.savefig("charts/05_net_per_lgc.png", bbox_inches="tight")
plt.close()
print("✅ Chart 5 saved.")

# ── 7. SUMMARY STATS ──────────────────────────────────────────────────────────
print("\n" + "="*60)
print("KEY FINDINGS SUMMARY")
print("="*60)
print(f"Total Net Disbursed (36 states):  ₦{df['total_net'].sum()/1e9:.2f}B")
print(f"Total Gross Disbursed:            ₦{df['total_gross'].sum()/1e9:.2f}B")
print(f"Highest allocation:  {df.loc[df['total_net'].idxmax(), 'state']} — ₦{df['total_net'].max()/1e9:.2f}B")
print(f"Lowest allocation:   {df.loc[df['total_net'].idxmin(), 'state']} — ₦{df['total_net'].min()/1e9:.2f}B")
print(f"Average per state:   ₦{df['total_net'].mean()/1e9:.2f}B")
print(f"Oil-producing states: {df['has_derivation'].sum()} states")
print(f"Avg allocation — oil states:     ₦{df[df['has_derivation']]['total_net'].mean()/1e9:.2f}B")
print(f"Avg allocation — non-oil states: ₦{df[~df['has_derivation']]['total_net'].mean()/1e9:.2f}B")
print(f"\nZone breakdown (total net):")
for _, row in zone_df.iterrows():
    print(f"  {row['zone']:15s}: ₦{row['total_net']/1e9:.1f}B  ({row['num_states']} states)")

print("\n✅ All charts saved to charts/")
