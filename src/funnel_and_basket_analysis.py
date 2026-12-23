from collections import Counter
from itertools import combinations
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

# 1. Load datasets
df_sess = pd.read_csv("data/fact_funnel_sessions.csv")
df_items = pd.read_csv("data/fact_order_items.csv")
df_prod = pd.read_csv("data/dim_products.csv")
df_cust = pd.read_csv("data/dim_customers.csv")
df_chan = pd.read_csv("data/dim_channels.csv")

# 2. Market Basket Affinity (Frequently Bought Together Pairs)
items_named = df_items.merge(df_prod[["product_id", "product_name"]], on="product_id")
order_baskets = items_named.groupby("order_id")["product_name"].apply(list)
multi_item_baskets = order_baskets[order_baskets.apply(len) > 1]

pair_counts = Counter()
for basket in multi_item_baskets:
    for pair in combinations(sorted(set(basket)), 2):
        pair_counts[pair] += 1

df_pairs = pd.DataFrame(
    [(p[0], p[1], count) for p, count in pair_counts.most_common(10)],
    columns=["Product_A", "Product_B", "Co_Occurrence_Orders"],
)
df_pairs.to_csv("data/market_basket_affinity.csv", index=False)
print("=== Top 5 Product Bundle Affinities ===")
print(df_pairs.head(5).to_string(index=False))

# 3. Build Multi-Panel Executive Dashboard
plt.style.use("seaborn-v0_8-whitegrid" if "seaborn-v0_8-whitegrid" in plt.style.available else "default")
fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(17, 11))

# Panel 1: Overall E-Commerce Conversion Funnel
funnel_stages = ["Total Sessions", "Product Viewed", "Added to Cart", "Reached Checkout", "Completed Order"]
funnel_counts = [
    len(df_sess),
    int(df_sess["viewed_product"].sum()),
    int(df_sess["added_to_cart"].sum()),
    int(df_sess["reached_checkout"].sum()),
    int(df_sess["completed_order"].sum()),
]
funnel_df = pd.DataFrame({"stage": funnel_stages, "sessions": funnel_counts})
sns.barplot(
    data=funnel_df, x="sessions", y="stage", hue="stage", palette="Blues_r", legend=False, ax=ax1
)
ax1.set_title("Pakistani E-Commerce Conversion Funnel (60,000 Sessions)", fontsize=12, fontweight="bold")
ax1.set_xlabel("Session Count", fontsize=10, fontweight="bold")
ax1.set_ylabel("")
for idx, val in enumerate(funnel_counts):
    pct = (val / funnel_counts[0]) * 100
    ax1.text(val + 600, idx, f"{val:,} ({pct:.1f}%)", va="center", fontsize=9, fontweight="bold")
ax1.set_xlim(0, max(funnel_counts) * 1.18)

# Panel 2: COD vs. Digital Prepaid RTO Leakage Rate (%)
completed_sess = df_sess[df_sess["completed_order"] == 1].copy()
completed_sess["is_rto"] = (completed_sess["delivery_status"] == "Returned_RTO").astype(float) * 100
rto_by_pay = (
    completed_sess.groupby("payment_method", as_index=False)["is_rto"]
    .mean()
    .rename(columns={"is_rto": "rto_rate_pct"})
    .sort_values("rto_rate_pct", ascending=False)
)

sns.barplot(
    data=rto_by_pay,
    x="payment_method",
    y="rto_rate_pct",
    hue="payment_method",
    palette="Reds_r",
    legend=False,
    ax=ax2,
)
ax2.set_title("Return-to-Origin (RTO) Rate by Payment Method (%)", fontsize=12, fontweight="bold")
ax2.set_xlabel("Payment Method", fontsize=10, fontweight="bold")
ax2.set_ylabel("RTO Rate (%)", fontsize=10, fontweight="bold")
for p in ax2.patches:
    ax2.annotate(
        f"{p.get_height():.1f}%",
        (p.get_x() + p.get_width() / 2.0, p.get_height()),
        ha="center",
        va="bottom",
        fontsize=9,
        fontweight="bold",
    )

# Panel 3: Net Profit Realization by City (PKR Millions)
delivered_orders = completed_sess[completed_sess["delivery_status"] == "Delivered"]["order_id"]
city_rev = (
    df_items[df_items["order_id"].isin(delivered_orders)]
    .merge(df_cust[["customer_id", "city"]], on="customer_id")
    .groupby("city")["net_margin_pkr"]
    .sum()
    .reset_index()
)
city_rev["net_margin_m_pkr"] = city_rev["net_margin_pkr"] / 1e6
city_rev = city_rev.sort_values("net_margin_m_pkr", ascending=False)

sns.barplot(
    data=city_rev, x="city", y="net_margin_m_pkr", hue="city", palette="viridis", legend=False, ax=ax3
)
ax3.set_title("Delivered Net Margin Contribution by City (PKR Millions)", fontsize=12, fontweight="bold")
ax3.set_xlabel("City", fontsize=10, fontweight="bold")
ax3.set_ylabel("Net Margin (PKR Millions)", fontsize=10, fontweight="bold")

# Panel 4: Channel LTV:CAC Ratio
cust_ltv = (
    df_items[df_items["order_id"].isin(delivered_orders)]
    .groupby("customer_id")["net_margin_pkr"]
    .sum()
    .reset_index()
)
cust_full = df_cust.merge(cust_ltv, on="customer_id", how="left").fillna({"net_margin_pkr": 0})
chan_perf = (
    cust_full.groupby("acquisition_channel_id")["net_margin_pkr"]
    .mean()
    .reset_index()
    .merge(df_chan, left_on="acquisition_channel_id", right_on="channel_id")
)
chan_perf["ltv_cac_ratio"] = chan_perf["net_margin_pkr"] / chan_perf["avg_cac_pkr"]
chan_perf = chan_perf.sort_values("ltv_cac_ratio", ascending=True)

sns.barplot(
    data=chan_perf,
    x="ltv_cac_ratio",
    y="channel_name",
    hue="channel_name",
    palette="crest",
    legend=False,
    ax=ax4,
)
ax4.axvline(3.0, color="crimson", linestyle="--", linewidth=1.5, label="3.0x Benchmark Target")
ax4.set_title("Acquisition Channel LTV:CAC Unit Economics", fontsize=12, fontweight="bold")
ax4.set_xlabel("LTV : CAC Ratio (x)", fontsize=10, fontweight="bold")
ax4.set_ylabel("")
ax4.legend(loc="lower right")

plt.tight_layout()
plt.savefig("pk_ecommerce_funnel_intelligence.png", dpi=300)
print("Dashboard saved to 'pk_ecommerce_funnel_intelligence.png'")
